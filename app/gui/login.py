from .signup import users

def login_user(username, password):
    username = username.strip()
    password = password.strip()

    if users.get(username) == password:
        return True, f"Welcome, {username}!"
    else:
        return False, "Login Failed: Invalid credentials."
