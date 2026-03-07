# login.py
from .signup import users
import flet as ft
from flet import (
    Column, Text, TextField, ElevatedButton, 
    CrossAxisAlignment, Container, alignment,
    Icon, ListTile, Page
)

def get_login_panel(message_text, page: Page = None):  # Add type hint for page
    li_username = TextField(label="Username or Email", width=300, text_style={"color": "black"})
    li_password = TextField(label="Password", password=True, can_reveal_password=True, width=300, text_style={"color": "black"})

    def handle_login(e):
        username_or_email = li_username.value.strip()
        password = li_password.value.strip()
        
        user_found = None
        
        # Check if input matches a username directly
        if username_or_email in users:
            user_data = users[username_or_email]
            if isinstance(user_data, dict):
                if user_data.get('password') == password:
                    user_found = username_or_email
            else:
                if user_data == password:
                    user_found = username_or_email
        else:
            # If not a username, try to find by email
            for username, user_data in users.items():
                if isinstance(user_data, dict):
                    if user_data.get('email') == username_or_email and user_data.get('password') == password:
                        user_found = username
                        break
        
        if user_found:
            # Show success message
            message_text.value = f"Welcome, {user_found}! Redirecting to Campus Map..."
            message_text.update()
            
            # If page is available, navigate to campus map
            if page:
                # Clear the page and show campus map
                page.controls.clear()
                page.add(get_campus_map_page(page, user_found))
                page.update()
        else:
            message_text.value = "Login Failed: Invalid credentials."
            li_username.value = ""
            li_password.value = ""
            message_text.update()

    login_panel = Column([
        Text("Login", size=22, color="black"),
        li_username,
        li_password,
        ElevatedButton("Login", on_click=handle_login, width=150),
    ],
        spacing=10,
        horizontal_alignment=CrossAxisAlignment.CENTER
    )

    return login_panel

def get_campus_map_page(page, username):
    """Create the campus map page"""
    def logout(e):
        # Return to login page
        page.controls.clear()
        from app.gui.windows import main_window
        main_window(page)
    
    return Column([
        Text(f"Welcome, {username}!", size=24, weight=ft.FontWeight.BOLD, color="black"),
        Text("Campus Map", size=20, color="black"),
        
        # Campus Map placeholder
        Container(
            content=Text("🗺️ Campus Map View", size=16, color="gray"),
            width=350,
            height=300,
            bgcolor="#f0f0f0",
            border_radius=10,
            alignment=alignment.center,
            margin=20,
        ),
        
        # Building list
        Column([
            ListTile(
                leading=Icon(ft.icons.LOCATION_ON, color="red"),
                title=Text("Main Building", color="black"),
                subtitle=Text("Building A - Administration", color="gray"),
            ),
            ListTile(
                leading=Icon(ft.icons.LOCATION_ON, color="blue"),
                title=Text("Library", color="black"),
                subtitle=Text("Building B - Resource Center", color="gray"),
            ),
            ListTile(
                leading=Icon(ft.icons.LOCATION_ON, color="green"),
                title=Text("Student Center", color="black"),
                subtitle=Text("Building C - Cafeteria & Lounge", color="gray"),
            ),
            ListTile(
                leading=Icon(ft.icons.LOCATION_ON, color="orange"),
                title=Text("Science Complex", color="black"),
                subtitle=Text("Building D - Labs & Classrooms", color="gray"),
            ),
        ], spacing=5),
        
        # Logout button
        ElevatedButton(
            "Logout",
            on_click=logout,
            width=150,
        ),
    ],
        horizontal_alignment=CrossAxisAlignment.CENTER,
        spacing=20,
    )