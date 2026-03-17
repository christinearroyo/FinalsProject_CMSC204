from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox, QHBoxLayout
from PyQt5.QtCore import Qt
from app.database import database

current_user = None  # Track logged-in user

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login - PiYuGo ni Mel")
        self.setGeometry(200, 200, 400, 300)
        self.theme = "light"  # default theme
        self.init_ui()
        self.apply_theme()

    def init_ui(self):
        self.layout = QVBoxLayout()
        self.layout.setAlignment(Qt.AlignCenter)

        title = QLabel("PiYuGo ni Mel")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 24px; font-weight: bold;")
        self.layout.addWidget(title)

        # Username
        self.layout.addWidget(QLabel("Username"))
        self.username_input = QLineEdit()
        self.layout.addWidget(self.username_input)

        # Password
        self.layout.addWidget(QLabel("Password"))
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.layout.addWidget(self.password_input)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(20)

        self.login_button = QPushButton("Login")
        self.login_button.clicked.connect(self.login)
        btn_layout.addWidget(self.login_button)

        self.signup_button = QPushButton("Sign Up")
        self.signup_button.clicked.connect(self.open_signup)
        btn_layout.addWidget(self.signup_button)

        self.layout.addLayout(btn_layout)
        self.setLayout(self.layout)

    def apply_theme(self):
        if self.theme == "dark":
            self.setStyleSheet("""
                QWidget { background-color: #36393f; color: #ffffff; }
                QLineEdit { background-color: #2f3136; color: #ffffff; border: 1px solid #202225; padding: 5px; border-radius: 5px; }
                QLabel { color: #ffffff; }
                QPushButton { background-color: #5865F2; color: white; border-radius: 5px; padding: 8px; }
                QPushButton:hover { background-color: #4752c4; }
            """)
        else:
            self.setStyleSheet("""
                QWidget { background-color: #f6f6f6; color: #2c2f33; }
                QLineEdit { background-color: #ffffff; color: #2c2f33; border: 1px solid #dcdcdc; padding: 5px; border-radius: 5px; }
                QLabel { color: #2c2f33; }
                QPushButton { background-color: #5865F2; color: white; border-radius: 5px; padding: 8px; }
                QPushButton:hover { background-color: #4752c4; }
            """)

    def login(self):
        global current_user
        username = self.username_input.text()
        password = self.password_input.text()

        if database.check_user(username, password):
            current_user = username
            QMessageBox.information(self, "Success", f"Welcome {username}!")
            self.open_dashboard()
        else:
            QMessageBox.warning(self, "Error", "Invalid username or password!")

    def open_signup(self):
        from .signup import SignupWindow
        self.signup_window = SignupWindow()
        self.signup_window.show()
        self.close()

    def open_dashboard(self):
        from .dashboard import DashboardWindow
        self.dashboard = DashboardWindow(current_user)
        self.dashboard.show()
        self.close()