users = {}

def sign_up_user(username, password):
    username = username.strip()
    password = password.strip()

    if not username or not password:
        return False, "Please enter both username and password."
    elif username in users:
        return False, "Username already exists!"
    else:
        users[username] = password
        return True, "Sign-Up Successful! You can now log in."
