from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from PyQt5.QtCore import Qt
from .login import users_db

class SignupWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sign Up - PiYuGo ni Mel")
        self.setGeometry(200, 200, 400, 380)
        self.setStyleSheet("background-color: #B0E4CC;")  # light background
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)

        # Title
        title = QLabel("Create Account")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #091413;")
        layout.addWidget(title)

        # Username
        layout.addWidget(QLabel("Username", styleSheet="color: #091413;"))
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter username")
        self.username_input.setStyleSheet(
            "padding: 5px; font-size: 14px; border: 1px solid #408A71; border-radius: 5px; background-color: white; color: #091413;"
        )
        layout.addWidget(self.username_input)

        # Password
        layout.addWidget(QLabel("Password", styleSheet="color: #091413;"))
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Enter password")
        self.password_input.setStyleSheet(
            "padding: 5px; font-size: 14px; border: 1px solid #408A71; border-radius: 5px; background-color: white; color: #091413;"
        )
        layout.addWidget(self.password_input)

        # Confirm Password
        layout.addWidget(QLabel("Confirm Password", styleSheet="color: #091413;"))
        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.Password)
        self.confirm_input.setPlaceholderText("Confirm password")
        self.confirm_input.setStyleSheet(
            "padding: 5px; font-size: 14px; border: 1px solid #408A71; border-radius: 5px; background-color: white; color: #091413;"
        )
        layout.addWidget(self.confirm_input)

        # Buttons side by side
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(20)

        self.back_button = QPushButton("Back")
        self.back_button.setStyleSheet(
            "background-color: #408A71; color: white; padding: 8px; border-radius: 5px;"
        )
        self.back_button.clicked.connect(self.go_back)
        btn_layout.addWidget(self.back_button)

        self.signup_button = QPushButton("Sign Up")
        self.signup_button.setStyleSheet(
            "background-color: #285A48; color: white; padding: 8px; border-radius: 5px;"
        )
        self.signup_button.clicked.connect(self.signup)
        btn_layout.addWidget(self.signup_button)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def signup(self):
        username = self.username_input.text()
        password = self.password_input.text()
        confirm = self.confirm_input.text()

        if not username or not password:
            QMessageBox.warning(self, "Error", "Please fill all fields!")
            return

        if password != confirm:
            QMessageBox.warning(self, "Error", "Passwords do not match!")
            return

        if username in users_db:
            QMessageBox.warning(self, "Error", "Username already exists!")
            return

        users_db[username] = {'password': password, 'theme': 'light'}
        QMessageBox.information(self, "Success", "Account created successfully!")
        self.open_login()

    def go_back(self):
        from .login import LoginWindow
        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()

    def open_login(self):
        from .login import LoginWindow
        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()