# window.py
from flet import Page, Column, Text, MainAxisAlignment, CrossAxisAlignment
from .signup import get_signup_panel
from .login import get_login_panel
from .dashboard import get_dashboard_panel

def main_window(page: Page):
    page.window_width = 1000
    page.window_height = 700
    page.bgcolor = "#ffffff"

    message_text = Text("", size=16, color="black")

    # Panels
    signup_panel = get_signup_panel(message_text)
    login_panel = get_login_panel(message_text)
    panel_container = Column([signup_panel], horizontal_alignment=CrossAxisAlignment.CENTER)

    # Functions to switch panels
    def show_signup(e):
        panel_container.controls.clear()
        panel_container.controls.append(get_signup_panel(message_text))
        message_text.value = ""
        page.update()

    def show_login(e):
        panel_container.controls.clear()
        panel_container.controls.append(get_login_panel(message_text))
        message_text.value = ""
        page.update()

    def launch_dashboard(e):
        panel_container.controls.clear()
        dashboard_panel = get_dashboard_panel(page.window_width, page.window_height)
        panel_container.controls.append(dashboard_panel)
        page.update()

    # Buttons
    from flet import ElevatedButton, Column as BtnColumn
    switch_buttons = BtnColumn([
        ElevatedButton("Switch to Sign-Up", on_click=show_signup, width=200),
        ElevatedButton("Switch to Login", on_click=show_login, width=200),
        ElevatedButton("Launch Campus Map", on_click=launch_dashboard, width=250),
    ],
        spacing=10,
        horizontal_alignment=CrossAxisAlignment.CENTER
    )

    page.add(
        Column([
            Text("Campus Navigation App", size=32, weight="bold", color="black"),
            panel_container,
            switch_buttons,
            message_text
        ],
            alignment=MainAxisAlignment.CENTER,
            horizontal_alignment=CrossAxisAlignment.CENTER,
            spacing=20
        )
    )