from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from .dashboard import DashboardWindow

# In-memory user database
users_db = {}  # {'username': 'password'}

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login - PiYuGo ni Mel")
        self.setGeometry(200, 200, 400, 200)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        layout.addWidget(QLabel("Username"))
        self.username_input = QLineEdit()
        layout.addWidget(self.username_input)

        layout.addWidget(QLabel("Password"))
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password_input)

        self.login_button = QPushButton("Login")
        self.login_button.clicked.connect(self.login)
        layout.addWidget(self.login_button)

        self.signup_button = QPushButton("Sign Up")
        self.signup_button.clicked.connect(self.open_signup)
        layout.addWidget(self.signup_button)

        self.setLayout(layout)

    def login(self):
        username = self.username_input.text()
        password = self.password_input.text()

        if username in users_db and users_db[username] == password:
            QMessageBox.information(self, "Success", f"Welcome {username}!")
            self.open_dashboard()
        else:
            QMessageBox.warning(self, "Error", "Invalid username or password!")

    def open_signup(self):
        # Import here to avoid circular import
        from .signup import SignupWindow
        self.signup_window = SignupWindow()
        self.signup_window.show()
        self.close()

    def open_dashboard(self):
        self.dashboard = DashboardWindow()
        self.dashboard.show()
        self.close()