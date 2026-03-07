# dashboard.py
from flet import Column, Stack, Container, Text, Divider, Image, CrossAxisAlignment

def get_dashboard_panel(page_width, page_height):
    info_title = Text("Select a building", size=22, weight="bold", color="black")
    info_desc = Text("Click on a building to see details.", color="black")
    click_message = Text("", size=20, weight="bold", color="black")

    info_panel = Container(
        content=Column([
            info_title,
            info_desc,
            Divider(color="#cccccc"),
            click_message,
        ]),
        padding=20,
        bgcolor="#f9f9f9",
        width=0.95 * page_width
    )

    def show_info(name, desc):
        info_title.value = name
        info_desc.value = desc
        click_message.value = "You have clicked it!"
        info_panel.update()

    # Building data (relative coordinates)
    buildings = [
        {"name": "Library", "left": 0.15, "top": 0.25, "width": 0.12, "height": 0.1, "desc": "Open 8:00 AM - 5:00 PM"},
        {"name": "CCS Building", "left": 0.4, "top": 0.35, "width": 0.14, "height": 0.12, "desc": "College of Computer Studies Department"},
        {"name": "Registrar", "left": 0.65, "top": 0.4, "width": 0.12, "height": 0.1, "desc": "Handles enrollment and records"}
    ]

    map_width = 0.9 * page_width
    map_height = 0.5 * page_height
    campus_map = Image(src="campus_map.png", width=map_width, height=map_height, fit="contain")

    stack_controls = [campus_map]
    for b in buildings:
        area = Container(
            width=b["width"] * map_width,
            height=b["height"] * map_height,
            left=b["left"] * map_width,
            top=b["top"] * map_height,
            bgcolor="transparent",
            on_click=lambda e, b=b: show_info(b["name"], b["desc"])
        )
        stack_controls.append(area)

    campus_map_panel = Column([
        Text("Campus Navigation Map", size=28, weight="bold", color="black"),
        Stack(controls=stack_controls, width=map_width, height=map_height),
        info_panel
    ],
        horizontal_alignment=CrossAxisAlignment.CENTER
    )

    return campus_map_panel