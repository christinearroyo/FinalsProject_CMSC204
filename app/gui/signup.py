from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox, QHBoxLayout
from app.database import database

class SignupWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sign Up - PiYuGo ni Mel")
        self.setGeometry(200, 200, 400, 300)
        self.theme = "light"  # default theme
        self.init_ui()
        self.apply_theme()

    def init_ui(self):
        self.layout = QVBoxLayout()

        self.layout.addWidget(QLabel("Username"))
        self.username_input = QLineEdit()
        self.layout.addWidget(self.username_input)

        self.layout.addWidget(QLabel("Password"))
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.layout.addWidget(self.password_input)

        self.layout.addWidget(QLabel("Confirm Password"))
        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.Password)
        self.layout.addWidget(self.confirm_input)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(20)

        self.back_btn = QPushButton("Back")
        self.back_btn.clicked.connect(self.open_login)
        btn_layout.addWidget(self.back_btn)

        self.signup_btn = QPushButton("Sign Up")
        self.signup_btn.clicked.connect(self.signup)
        btn_layout.addWidget(self.signup_btn)

        self.layout.addLayout(btn_layout)
        self.setLayout(self.layout)

    def apply_theme(self):
        if self.theme == "dark":
            self.setStyleSheet("""
                QWidget { background-color: #36393f; color: #ffffff; }
                QLineEdit { background-color: #2f3136; color: #ffffff; border: 1px solid #202225; padding: 5px; border-radius: 5px; }
                QLabel { color: #ffffff; }
                QPushButton { background-color: #5865F2; color: white; border-radius: 5px; padding: 6px; }
                QPushButton:hover { background-color: #4752c4; }
            """)
        else:
            self.setStyleSheet("""
                QWidget { background-color: #f6f6f6; color: #2c2f33; }
                QLineEdit { background-color: #ffffff; color: #2c2f33; border: 1px solid #dcdcdc; padding: 5px; border-radius: 5px; }
                QLabel { color: #2c2f33; }
                QPushButton { background-color: #5865F2; color: white; border-radius: 5px; padding: 6px; }
                QPushButton:hover { background-color: #4752c4; }
            """)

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
        if not database.create_user(username, password):
            QMessageBox.warning(self, "Error", "Username already exists!")
            return

        QMessageBox.information(self, "Success", "Account created successfully!")
        self.open_login()

    def open_login(self):
        from .login import LoginWindow
        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()