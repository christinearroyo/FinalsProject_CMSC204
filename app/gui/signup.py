# signup.py
import flet as ft

# Initialize users with proper structure
# Format: username -> {"password": "pass", "email": "email@example.com"}
users = {
    "admin": {"password": "password123", "email": "admin@example.com"},
    "user": {"password": "pass123", "email": "user@example.com"}
}

def get_signup_panel(message_text):
    # Input fields
    su_username = ft.TextField(
        label="Username", 
        width=300, 
        text_style={"color": "black"}
    )
    su_email = ft.TextField(
        label="Email", 
        width=300, 
        text_style={"color": "black"},
        keyboard_type=ft.KeyboardType.EMAIL
    )
    su_password = ft.TextField(
        label="Password", 
        password=True, 
        can_reveal_password=True, 
        width=300, 
        text_style={"color": "black"}
    )
    su_confirm_password = ft.TextField(
        label="Confirm Password", 
        password=True, 
        can_reveal_password=True, 
        width=300, 
        text_style={"color": "black"}
    )

    def handle_signup(e):
        username = su_username.value.strip()
        email = su_email.value.strip()
        password = su_password.value.strip()
        confirm_password = su_confirm_password.value.strip()
        
        # Validation
        if not username:
            message_text.value = "Error: Username is required."
        elif not email:
            message_text.value = "Error: Email is required."
        elif "@" not in email:
            message_text.value = "Error: Invalid email format."
        elif not password:
            message_text.value = "Error: Password is required."
        elif len(password) < 6:
            message_text.value = "Error: Password must be at least 6 characters."
        elif password != confirm_password:
            message_text.value = "Error: Passwords do not match."
        elif username in users:
            message_text.value = "Error: Username already exists."
        else:
            # Check if email already exists
            email_exists = False
            for user_data in users.values():
                if isinstance(user_data, dict) and user_data.get('email') == email:
                    email_exists = True
                    break
            
            if email_exists:
                message_text.value = "Error: Email already registered."
            else:
                # Add user to database with proper structure
                users[username] = {
                    'password': password,
                    'email': email
                }
                message_text.value = f"Success: Account created for {username}!"
                
                # Clear fields
                su_username.value = ""
                su_email.value = ""
                su_password.value = ""
                su_confirm_password.value = ""
        
        message_text.update()

    signup_panel = ft.Column([
        ft.Text("Sign Up", size=22, color="black"),
        su_username,
        su_email,
        su_password,
        su_confirm_password,
        ft.ElevatedButton("Sign Up", on_click=handle_signup, width=150),
    ],
        spacing=10,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER
    )

    return signup_panel