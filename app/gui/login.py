from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox, QHBoxLayout
from PyQt5.QtCore import Qt

users_db = {}
current_user = None

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login - PiYuGo ni Mel")
        self.setGeometry(200, 200, 400, 300)
        self.setStyleSheet("background-color: #B0E4CC;")  # light background
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)

        # Title
        title = QLabel("PiYuGo ni Mel")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #091413;")
        layout.addWidget(title)

        # Username
        user_label = QLabel("Username")
        user_label.setStyleSheet("font-size: 14px; color: #091413;")
        layout.addWidget(user_label)
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter username")
        self.username_input.setStyleSheet(
            "padding: 5px; font-size: 14px; border: 1px solid #408A71; border-radius: 5px; background-color: white; color: #091413;"
        )
        layout.addWidget(self.username_input)

        # Password
        pass_label = QLabel("Password")
        pass_label.setStyleSheet("font-size: 14px; color: #091413;")
        layout.addWidget(pass_label)
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Enter password")
        self.password_input.setStyleSheet(
            "padding: 5px; font-size: 14px; border: 1px solid #408A71; border-radius: 5px; background-color: white; color: #091413;"
        )
        layout.addWidget(self.password_input)

        # Buttons side by side
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(20)

        self.login_button = QPushButton("Login")
        self.login_button.setStyleSheet(
            "background-color: #285A48; color: white; padding: 8px; border-radius: 5px;"
        )
        self.login_button.clicked.connect(self.login)
        btn_layout.addWidget(self.login_button)

        self.signup_button = QPushButton("Sign Up")
        self.signup_button.setStyleSheet(
            "background-color: #408A71; color: white; padding: 8px; border-radius: 5px;"
        )
        self.signup_button.clicked.connect(self.open_signup)
        btn_layout.addWidget(self.signup_button)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def login(self):
        global current_user
        username = self.username_input.text()
        password = self.password_input.text()

        if username in users_db and users_db[username]['password'] == password:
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
        self.dashboard = DashboardWindow()
        self.dashboard.show()
        self.close()