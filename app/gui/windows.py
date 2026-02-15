from flet import Page, Text, TextField, ElevatedButton, Column, MainAxisAlignment, CrossAxisAlignment
from .signup import sign_up_user
from .login import login_user

def main_window(page: Page):
    page.title = "Campus Navigation App"

    message_text = Text("", size=16)

    su_username = TextField(label="Username", width=300, value="")
    su_password = TextField(label="Password", password=True, can_reveal_password=True, width=300, value="")

    def handle_sign_up(e):
        success, msg = sign_up_user(su_username.value, su_password.value)
        message_text.value = msg
        page.update()

    sign_up_panel = Column([
        Text("Sign-Up", size=22),
        su_username,
        su_password,
        ElevatedButton("Sign Up", on_click=handle_sign_up, width=150),
    ],
    spacing=10,
    horizontal_alignment=CrossAxisAlignment.CENTER)

    li_username = TextField(label="Username", width=300, value="")
    li_password = TextField(label="Password", password=True, can_reveal_password=True, width=300, value="")

    def handle_login(e):
        message_text.value = ""
        page.update()

        success, msg = login_user(li_username.value, li_password.value)
        message_text.value = msg
        page.update()

    login_panel = Column([
        Text("Login", size=22),
        li_username,
        li_password,
        ElevatedButton("Login", on_click=handle_login, width=150),
    ],
    spacing=10,
    horizontal_alignment=CrossAxisAlignment.CENTER)

    panel_container = Column([sign_up_panel], horizontal_alignment=CrossAxisAlignment.CENTER)

    def show_sign_up(e):
        panel_container.controls.clear()
        su_username.value = ""
        su_password.value = ""
        message_text.value = ""
        panel_container.controls.append(sign_up_panel)
        page.update()

    def show_login(e):
        panel_container.controls.clear()
        li_username.value = ""
        li_password.value = ""
        message_text.value = ""
        panel_container.controls.append(login_panel)
        page.update()

    switch_buttons = Column([
        ElevatedButton("Switch to Sign-Up", on_click=show_sign_up, width=150),
        ElevatedButton("Switch to Login", on_click=show_login, width=150),
    ],
    spacing=10,
    horizontal_alignment=CrossAxisAlignment.CENTER)

    page.add(
        Column([
            Text("Campus Navigation App", size=32, weight="bold"),
            panel_container,
            switch_buttons,
            message_text
        ],
        alignment=MainAxisAlignment.CENTER,
        horizontal_alignment=CrossAxisAlignment.CENTER,
        spacing=20)
    )
