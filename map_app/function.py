import folium
from folium import Element
from collections import defaultdict
import re
import math
from map_app import guide
from .custom_random import CyclicRandomNoRecentRepeat
import random
from folium import Marker, DivIcon

colors = [
    "#e6194b",  # Red
    "#3cb44b",  # Green
    "#4363d8",  # Blue
    "#f58231",  # Orange
    "#911eb4",  # Purple
    "#ffe119",  # Yellow
    "#42d4f4",  # Cyan (Light Blue)
    "#f032e6",  # Magenta (Pink)
    "#bfef45",  # Lime
    "#469990",  # Teal
    "#dcbeff",  # Lavender
    "#9a6324",  # Brown
    "#fffac8",  # Beige
    "#800000",  # Maroon
    "#808000",  # Olive
    "#fabebe",  # Coral
    "#000075"   # Navy
]

cyclic_random = CyclicRandomNoRecentRepeat(size=17, avoid_last=10)

def generate_map():
    m = folium.Map(location=[10.762622, 106.660172], zoom_start=13)
    folium.Marker([10.762622, 106.660172], popup="TP.HCM").add_to(m)
    return m._repr_html_()

def get_tab2_content():
    return  "<p>Đây là nội dung của Tab 2</p>"

def generate_map_from_txt(file):
    m = folium.Map(location=[10.762622, 106.660172], zoom_start=16, tiles=None)

    # Layer nền
    folium.TileLayer(
        tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
        attr='Esri Satellite',
        name='Esri Satellite'
    ).add_to(m)
    folium.TileLayer('OpenStreetMap', name='OpenStreetMap').add_to(m)

    group_site = folium.FeatureGroup(name="Site")
    group_transmitter = folium.FeatureGroup(name="Transmitter")
 

    try:
        content = file.read().decode('utf-8')   
        lines = content.strip().split('\n')

        print("📥 Tổng số dòng trong file:", len(lines))

        station_data = defaultdict(list)

        for i, line in enumerate(lines):
            if i == 0 and ('lat' in line.lower() or 'long' in line.lower()):
                print(f"⏭️ Bỏ qua dòng tiêu đề: {line}")
                continue

            parts = line.strip().split('\t')
            if len(parts) < 5:
                continue
            
            headers = [h.strip().lower() for h in lines[0].split()]
            idx = {h: i for i, h in enumerate(headers)}
            name = parts[idx['name']].strip()
            lon_str = parts[idx['long']].strip()
            lat_str = parts[idx['lat']].strip()
            transmitter = parts[idx['transmitter']].strip()
            azimuth_raw = parts[idx['azimuth']].strip()
            azimuth = extract_azimuth(azimuth_raw)

            try:
                lon = float(lon_str)
                lat = float(lat_str)
                key = (name, lat, lon)
                station_data[key].append((transmitter, azimuth))

            except ValueError:
                print(f"❌ Không thể chuyển tọa độ sang số: {parts}")
                continue
        
        cyclic_random = CyclicRandomNoRecentRepeat(size=17, avoid_last=10)
        site_count_map = {}

        for (name, lat, lon), sector_list in station_data.items():
            count = site_count_map.setdefault(name, len(site_count_map))

            for i, (tx, az) in enumerate(sector_list):
                if az is not None:
                    color = get_color_by_count_and_sector(count, i, cyclic_random)
                    create_sector(lat, lon, az, color=color).add_to(group_transmitter)

            # Biểu tượng chính
            guide.create_symbol_with_label_marker(lat, lon, name).add_to(group_site)

        group_site.add_to(m)
        group_transmitter.add_to(m)
        folium.LayerControl(collapsed=False).add_to(m) 

        # ⬇️ Thêm bảng chỉnh style (nếu chưa có)
        # ➕ Giao diện nhóm "Map >"
        m.get_root().html.add_child(guide.create_layer_control_grouped())
        m.get_root().html.add_child(guide.create_style_control())

        m.get_root().html.add_child(Element(guide.js_refresh_colors_script()))

    except Exception as e:
        print("❌ Lỗi khi xử lý file TXT:", e)

    return m._repr_html_()

def extract_azimuth(az_str):
    match = re.search(r"(\d+)$", az_str)
    return int(match.group(1)) if match else None

def create_sector(lat, lon, az, width_deg=60, size_px=40, color='red', opacity=1.0):
    r = size_px / 2
    start_angle = -width_deg/2
    end_angle = width_deg/2
    num_points = 40

    # Vẽ cung tròn
    path_data = f"M {r} {r} "
    for i in range(num_points+1):
        angle = math.radians(start_angle + (end_angle - start_angle) * i / num_points)
        x = r + r * math.cos(angle)
        y = r - r * math.sin(angle)
        path_data += f"L {x} {y} "
    path_data += "Z"

    # SVG với class và fill-opacity
    svg = f"""
    <div class="sector-wrapper" style="display: inline-block; transform-origin: center center;">
        <svg width="{size_px}" height="{size_px}" viewBox="0 0 {size_px} {size_px}" 
             xmlns="http://www.w3.org/2000/svg" style="transform: rotate({az}deg);">
            <path class="sector-cell" data-base-color="{color}" d="{path_data}" 
                  fill="{color}" fill-opacity="{opacity}" stroke="none" />
        </svg>
    </div>
    """

    icon = folium.DivIcon(html=svg, icon_size=(size_px, size_px), icon_anchor=(size_px/2, size_px/2))
    return folium.Marker(location=(lat, lon), icon=icon, z_index_offset=0)

def get_color_by_count_and_sector(count, sector_index, cyclic_random):
    r = cyclic_random.get_next()
    index = (count + r) % 17
    return colors[index]

def handle_tab1_logic(request):
    # ✅ Nếu có yêu cầu reset → xóa session
    if request.GET.get('reset') == '1':
        request.session.pop('saved_map_html', None)

    # ✅ Nếu người dùng upload file mới → tạo lại bản đồ và lưu vào session
    if request.method == 'POST' and request.FILES.get('datafile'):
        txt_file = request.FILES['datafile']
        html_map = generate_map_from_txt(txt_file)
        request.session['saved_map_html'] = html_map
        request.session.modified = True
        return html_map

    # ✅ Nếu không phải POST, không phải reset, nhưng đã có dữ liệu session → lấy lại
    if request.method == 'GET' and 'saved_map_html' in request.session and 'reset' not in request.GET:
        return request.session['saved_map_html']

    # ✅ Mặc định: lần đầu vào trang hoặc vừa reset xong
    return generate_map()
