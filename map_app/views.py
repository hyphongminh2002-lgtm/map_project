from django.shortcuts import render

# Create your views here.
# map_app/views.py
# map_app/views.py

from . import function  # import file function.py

def map_view(request):
    selected_tab = request.GET.get('tab', '1')
    

    content = ""
    if selected_tab == '1':
        content = function.handle_tab1_logic(request)
    elif selected_tab == '2':
        content = function.get_tab2_content()

    return render(request, 'map_app/map.html', {
        'selected_tab': selected_tab,
        'content': content
    })
