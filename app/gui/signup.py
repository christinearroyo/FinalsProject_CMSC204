from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from .login import users_db

class SignupWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sign Up - PiYuGo ni Mel")
        self.setGeometry(200, 200, 400, 250)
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

        self.signup_button = QPushButton("Sign Up")
        self.signup_button.clicked.connect(self.signup)
        layout.addWidget(self.signup_button)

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

        users_db[username] = password
        QMessageBox.information(self, "Success", "Account created successfully!")
        self.open_login()

    def open_login(self):
        # Import here to avoid circular import
        from .login import LoginWindow
        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()