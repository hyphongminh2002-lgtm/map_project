import folium
from folium import Element
from collections import defaultdict
import re
import math

def js_try_inject_font_controls():
    return f"""
    let retries = 0;
    function tryInjectFontControls() {{
        const layerList = document.querySelector(".leaflet-control-layers-list");
        if (!layerList) {{
            if (retries < 20) {{
                retries++;
                setTimeout(tryInjectFontControls, 200);
            }} else {{
                console.warn("Không tìm thấy LayerControl.");
            }}
            return;
        }}

        const siteLabel = Array.from(layerList.querySelectorAll("label"))
            .find(el => el.textContent.includes("Site"));
        const txLabel = Array.from(layerList.querySelectorAll("label"))
            .find(el => el.textContent.includes("Transmitter"));

        if (!siteLabel || !txLabel) return;

        // Xóa label gốc
        siteLabel.remove();
        txLabel.remove();

        // ================= SITE =================
        const siteInput = siteLabel.querySelector("input[type='checkbox']");
        const siteWrapper = document.createElement("div");
        siteWrapper.style.display = "flex";
        siteWrapper.style.alignItems = "center";
        siteWrapper.style.justifyContent = "space-between";

        const siteNewLabel = document.createElement("label");
        siteNewLabel.style.flex = "1";
        siteNewLabel.style.display = "flex";
        siteNewLabel.style.alignItems = "center";
        siteNewLabel.appendChild(siteInput);
        siteNewLabel.append(" Site");

        const siteArrow = document.createElement("span");
        siteArrow.textContent = " ▶";
        siteArrow.style.cursor = "pointer";
        siteArrow.style.marginLeft = "6px";
        siteArrow.style.fontWeight = "bold";
        siteArrow.style.userSelect = "none";

        siteWrapper.appendChild(siteNewLabel);
        siteWrapper.appendChild(siteArrow);

        const siteControl = document.createElement("div");
        siteControl.className = "font-controls";
        siteControl.style.marginLeft = "20px";
        siteControl.style.marginTop = "5px";
        siteControl.style.display = "none";
        siteControl.innerHTML = `{html_font_controls()}`;

        // ================= TRANSMITTER =================
        const txInput = txLabel.querySelector("input[type='checkbox']");
        const txWrapper = document.createElement("div");
        txWrapper.style.display = "flex";
        txWrapper.style.alignItems = "center";
        txWrapper.style.justifyContent = "space-between";

        const txNewLabel = document.createElement("label");
        txNewLabel.style.flex = "1";
        txNewLabel.style.display = "flex";
        txNewLabel.style.alignItems = "center";
        txNewLabel.appendChild(txInput);
        txNewLabel.append(" Transmitter");

        const txArrow = document.createElement("span");
        txArrow.textContent = " ▶";
        txArrow.style.cursor = "pointer";
        txArrow.style.marginLeft = "6px";
        txArrow.style.fontWeight = "bold";
        txArrow.style.userSelect = "none";

        txWrapper.appendChild(txNewLabel);
        txWrapper.appendChild(txArrow);

        // thanh trượt đậm nhạt và kích thước
        const txControl = document.createElement("div");
        txControl.className = "opacity-controls";
        txControl.style.marginLeft = "20px";
        txControl.style.marginTop = "5px";
        txControl.style.display = "none";
        txControl.innerHTML = `
            <div style="display: flex; align-items: center; gap: 5px; margin-bottom: 1px;">
                <div style="display: flex; flex-direction: column;">
                    <label style="font-size:12px; white-space: nowrap;">
                        🌫 Opacity: <span id="opacity-value">1</span>
                    </label>
                    <input type="range" id="opacity-slider" min="0.5" max="1" step="0.05" value="1" style="width: 100px;">
                </div>
                <button id="refreshColorsBtn" style="
                    padding: 5px 10px; 
                    font-size: 12px; 
                    color: black; 
                    border-radius: 3px;
                    cursor: pointer;">
                    🔄 Refresh color
                </button>
            </div>

            <br>

            <label style="font-size:12px;">🔍 Size sector: <span id="size-value">10</span></label>
            <input type="range" id="size-slider" min="10" max="100" step="1" value="10" style="width: 100px;">
        `;
        document.addEventListener("DOMContentLoaded", function() {{
            const btn = document.getElementById("refreshColorsBtn");
            if (btn) {{
                btn.addEventListener("click", refreshSectorColors);
            }}
        }});



        // ================= Thêm đúng thứ tự =================
        const controlGroup = document.createElement("div");
        controlGroup.appendChild(siteWrapper);
        controlGroup.appendChild(siteControl);
        controlGroup.appendChild(txWrapper);
        controlGroup.appendChild(txControl);

        layerList.appendChild(controlGroup);

        // ================= EVENT =================

        siteArrow.addEventListener("click", () => {{
            if (!siteInput.checked) return;
            const isVisible = siteControl.style.display === "block";
            siteControl.style.display = isVisible ? "none" : "block";
            siteArrow.textContent = isVisible ? " ▶" : " ▼";
        }});
        siteInput.addEventListener("change", () => {{
            if (!siteInput.checked) {{
                siteControl.style.display = "none";
                siteArrow.textContent = " ▶";
            }}
        }});

        txArrow.addEventListener("click", () => {{
            if (!txInput.checked) return;
            const isVisible = txControl.style.display === "block";
            txControl.style.display = isVisible ? "none" : "block";
            txArrow.textContent = isVisible ? " ▶" : " ▼";
        }});
        txInput.addEventListener("change", () => {{
            if (!txInput.checked) {{
                txControl.style.display = "none";
                txArrow.textContent = " ▶";
            }}
        }});

        // ================= FONT EVENTS =================
        const updateLabels = () => {{
            const size = document.getElementById("font-size-input").value;
            const color = window.currentFontColor || "#000000";
            const isBold = document.getElementById("bold-checkbox")?.checked;
            const symbol = document.getElementById("symbol-type-select")?.value || "◉";
            const symbolColor = window.currentSymbolColor || "#000000";
            const symbolSize = document.getElementById("symbol-size-input")?.value || "16";

            document.querySelectorAll(".label-tram").forEach(el => {{
                el.style.fontSize = size + "px";
                el.style.color = color;
                el.style.fontWeight = isBold ? "bold" : "normal";
            }});
            document.querySelectorAll(".tram-symbol").forEach(el => {{
                el.textContent = symbol;
                el.style.color = symbolColor;
                el.style.fontSize = symbolSize + "px";
            }});
        }};

        document.getElementById("font-size-input").addEventListener("input", updateLabels);
        document.getElementById("symbol-size-input").addEventListener("change", updateLabels);
        document.getElementById("bold-checkbox").addEventListener("change", updateLabels);
        document.getElementById("symbol-type-select").addEventListener("change", updateLabels);

        document.querySelectorAll(".color-swatch").forEach(swatch => {{
            swatch.addEventListener("click", () => {{
                const selectedColor = swatch.getAttribute("data-color");
                window.currentFontColor = selectedColor;
                updateLabels();
                document.querySelectorAll(".color-swatch").forEach(s => s.style.outline = "none");
                swatch.style.outline = "2px solid black";
            }});
        }});
        document.querySelectorAll(".symbol-color-swatch").forEach(swatch => {{
            swatch.addEventListener("click", () => {{
                const selectedColor = swatch.getAttribute("data-color");
                window.currentSymbolColor = selectedColor;
                updateLabels();
                document.querySelectorAll(".symbol-color-swatch").forEach(s => s.style.outline = "none");
                swatch.style.outline = "2px solid black";
            }});
        }});

        // ================= OPACITY =================
        document.getElementById("opacity-slider").addEventListener("input", function(e)  {{
            const value = e.target.value; // 0.5 - 1.0
            document.getElementById("opacity-value").textContent = value;  // cập nhật giá trị hiển thị
            document.querySelectorAll(".sector-cell").forEach(el => {{
                el.setAttribute("fill-opacity", value);
            }});
        }});

        document.getElementById("size-slider").addEventListener("input", function(e) {{
            const sliderValue = e.target.value; // 10 ... 100
            document.getElementById("size-value").textContent = sliderValue;
            const sizePx = 40 + (sliderValue - 10) * (150 - 40) / (100 - 10);
            const scale = sizePx / 40;

        document.querySelectorAll(".sector-wrapper").forEach(wrapper => {{
            wrapper.style.transform = `scale(${{scale}})`;
            }});
        }});

        updateLabels();
    }}
    """

def create_style_control():
    return Element(f"""
    <script>
        window.addEventListener("load", function () {{
            {js_try_inject_font_controls()}
            tryInjectFontControls();
        }});
    </script>
    """)

def html_font_controls():
    colors = [
        "#000000", "#ff0000", "#28a745",
        "#ffc107", "#800080", "#8b4513"
    ]
    color_swatches = "".join([
        f"""
        <div class="color-swatch" data-color="{c}" style="
            width: 18px;
            height: 18px;
            background-color: {c};
            border: 1px solid #999;
            cursor: pointer;
            border-radius: 3px;
        "></div>
        """ for c in colors
    ])

    symbol_color_swatches = "".join([
        f"""
        <div class="symbol-color-swatch" data-color="{c}" style="
            width: 18px;
            height: 18px;
            background-color: {c};
            border: 1px solid #999;
            cursor: pointer;
            border-radius: 3px;
        "></div>
        """ for c in colors
    ])

    return f"""
        <div style="display: flex; align-items: center; gap: 10px;">
            <div style="display: flex; align-items: center; gap: 4px;">
                <label for="font-size-input" style="font-size: 12px; white-space: nowrap;">📏 Size name</label>
                <select id="font-size-input" style="width: 50px; font-size: 12px; padding: 2px;">
                    {''.join(f'<option value="{s}" {"selected" if s=="16" else ""}>{s}</option>' for s in [10,12,14,16,18,20,24,28,32])}
                </select>
            </div>

            <div style="display: flex; align-items: center; gap: 4px;">
                <input type="checkbox" id="bold-checkbox" checked>
                <label for="bold-checkbox" style="font-size: 12px;">🅱️ Bold</label>
            </div>
            
        </div>
        <div style="display: flex; align-items: center; gap: 8px; margin-top: 4px;">
            <label style="font-size: 12px; white-space: nowrap;">🎨 Color</label>
            <div id="color-options" style="display: flex; flex-wrap: wrap; gap: 4px;">
                {color_swatches}
            </div>
        </div>

        <hr style="margin: 4px 0;">

        <div style="display: flex; align-items: center; gap: 10px;">
            <div style="display: flex; align-items: center; gap: 4px;">
                <label for="symbol-type-select" style="font-size: 12px; white-space: nowrap;">🔘 Symbol </label>
                <select id="symbol-type-select" style="width: 40px; font-size: 12px; padding: 2px;">
                    <option value="⦿">⦿ </option>
                    <option value="⌔">⌔ </option>
                    <option value="★">★ </option>
                    <option value="➤">➤ </option>
                    <option value="✪">✪ </option>
                    <option value="💣">💣 </option>
                </select>
            </div>
            <div style="display: flex; align-items: center; gap: 4px;">
                <label for="symbol-size-input" style="font-size: 12px; white-space: nowrap;">📐 Size symbol</label>
                <select id="symbol-size-input" style="width: 40px; font-size: 12px; padding: 2px;">
                    {''.join(f'<option value="{s}" {"selected" if s=="16" else ""}>{s}</option>' for s in [16, 18, 20, 24, 28, 32, 36, 40, 48])}
                </select>
            </div>
        </div>
        
        <div style="display: flex; align-items: center; gap: 8px; margin-top: 4px;">
            <label style="font-size: 12px;">🎯 Color symbol </label>
            <div id="symbol-color-options" style="display: flex; flex-wrap: wrap; gap: 4px; margin-top: 4px;">
                {symbol_color_swatches}
            </div>
        </div>
    """

def create_symbol_with_label_marker(lat, lon, name, symbol='◉', color='black'):
    return folium.Marker(
        location=[lat, lon],
        z_index_offset=1000,  # 👈 Đặt cao hơn transmitter
        icon=folium.DivIcon(
            icon_size=(0, 0),
            icon_anchor=(0, 0),
            html=f"""
                <div class="station-marker" data-name="{name}" style="
                    position: relative;
                    transform: translate(-50%, -50%);
                    width: 1px;
                    height: 1px;
                ">
                    <div class="label-tram" style="
                        position: absolute;
                        top: -30px; /* đẩy lên trên */
                        left: 50%;
                        transform: translateX(-50%);
                        color: black;
                        font-size: 14px;
                        white-space: nowrap;
                        margin-bottom: -8px;
                        text-shadow:
                            -1px -1px 0 #ffffff,
                            1px -1px 0 #ffffff,
                            -1px  1px 0 #ffffff,
                            1px  1px 0 #ffffff;
                    ">{name}</div>

                    <div class="tram-symbol" style="
                        position: absolute;
                        top: 0;
                        left: 50%;
                        transform: translate(-50%, -50%);
                        font-size: 18px;
                        color: {color};
                    ">{symbol}</div>
                </div>
            """
        )
    )

def create_layer_control_grouped():
    return Element("""
    <script>
    window.addEventListener("load", function () {
        const interval = setInterval(() => {
            const layerList = document.querySelector(".leaflet-control-layers-list");
            if (!layerList) return;
 
            clearInterval(interval);

            // ----- Nhóm các radio vào mục Map ▼ -----
            const mapWrapper = document.createElement("div");
            mapWrapper.style.marginBottom = "5px";

            const mapToggle = document.createElement("div");
            mapToggle.textContent = "Map ▶";
            mapToggle.style.cursor = "pointer";
            mapToggle.style.fontWeight = "bold";
            mapToggle.style.userSelect = "none";
            mapToggle.style.marginBottom = "3px";

            const mapGroup = document.createElement("div");
            mapGroup.style.display = "none";
            mapGroup.style.marginLeft = "10px";

            const baseItems = Array.from(layerList.querySelectorAll("label"))
                .filter(label => label.querySelector("input[type='radio']"));

            baseItems.forEach(label => mapGroup.appendChild(label));

            mapToggle.addEventListener("click", () => {
                const visible = mapGroup.style.display === "block";
                mapGroup.style.display = visible ? "none" : "block";
                mapToggle.textContent = visible ? "Map ▶" : "Map ▼";
            });

            mapWrapper.appendChild(mapToggle);
            mapWrapper.appendChild(mapGroup);

            // Đưa "Map >" vào đầu danh sách
            layerList.insertBefore(mapWrapper, layerList.firstChild);
        }, 300);
    });
    </script>
    """)

def js_refresh_colors_script():
    return """<script>
    class CyclicRandomNoRecentRepeat {
        constructor(size = 17, avoidLast = 10) {
            this.size = size;
            this.avoidLast = avoidLast;
            this.history = [];
            this.pool = [...Array(size).keys()];
            this.shuffle(this.pool);
            this.index = 0;
        }
        shuffle(array) {
            for (let i = array.length - 1; i > 0; i--) {
                const j = Math.floor(Math.random() * (i + 1));
                [array[i], array[j]] = [array[j], array[i]];
            }
        }
        getNext() {
            let attempts = 0;
            while (attempts < 100) {
                if (this.index >= this.pool.length) {
                    this.shuffle(this.pool);
                    this.index = 0;
                }
                const value = this.pool[this.index];
                this.index += 1;
                if (!this.history.slice(-this.avoidLast).includes(value)) {
                    this.history.push(value);
                    return value;
                }
                attempts++;
            }
            const value = Math.floor(Math.random() * this.size);
            this.history.push(value);
            return value;
        }
    }

    const colors = [
        "#e6194b","#3cb44b","#4363d8","#f58231","#911eb4","#ffe119",
        "#42d4f4","#f032e6","#bfef45","#469990","#dcbeff","#9a6324",
        "#fffac8","#800000","#808000","#fabebe","#000075"
    ];
    const cyclicRandom = new CyclicRandomNoRecentRepeat(colors.length, 10);

    function refreshSectorColors() {
        const sectors = document.querySelectorAll('.sector-cell');
        sectors.forEach(cell => {
            const idx = cyclicRandom.getNext();
            const newColor = colors[idx];
            cell.setAttribute('fill', newColor);
            cell.dataset.baseColor = newColor;
        });
    }

    // Event delegation => nút xuất hiện lúc nào cũng bấm được
    document.addEventListener("click", function(e) {
        if (e.target && e.target.id === "refreshColorsBtn") {
            refreshSectorColors();
        }
    });
</script>"""
