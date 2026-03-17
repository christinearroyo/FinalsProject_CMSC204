from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox, QHBoxLayout
from app.database import database

class SignupWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sign Up - PiYuGo ni Mel")
        self.setGeometry(200, 200, 400, 300)
        self.setStyleSheet("background-color: #B0E4CC;")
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

        layout.addWidget(QLabel("Confirm Password"))
        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.confirm_input)

        btn_layout = QHBoxLayout()
        self.back_btn = QPushButton("Back")
        self.back_btn.setStyleSheet("background-color: #285A48; color:white; padding:6px; border-radius:5px;")
        self.back_btn.clicked.connect(self.open_login)
        btn_layout.addWidget(self.back_btn)

        self.signup_btn = QPushButton("Sign Up")
        self.signup_btn.setStyleSheet("background-color: #408A71; color:white; padding:6px; border-radius:5px;")
        self.signup_btn.clicked.connect(self.signup)
        btn_layout.addWidget(self.signup_btn)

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