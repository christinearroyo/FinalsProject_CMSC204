from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QHBoxLayout, QFrame, QCheckBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QIcon

from app.database import database

current_user = None


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()

        # ================= WINDOW =================
        self.setWindowTitle("PiYuGo | Login")
        self.setWindowIcon(QIcon("app/assets/logo.png"))

        self.init_ui()
        self.apply_theme()

        self.showMaximized()

    def init_ui(self):
        # ================= ROOT =================
        root_layout = QHBoxLayout()
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ================= LEFT PANEL =================
        self.left_panel = QFrame()
        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(0, 0, 0, 0)

        self.featured_image = QLabel()
        self.featured_image.setAlignment(Qt.AlignCenter)

        pixmap = QPixmap("app/assets/feature.png")

        if not pixmap.isNull():
            self.featured_image.setPixmap(pixmap)
            self.featured_image.setScaledContents(True)
        else:
            self.featured_image.setText("Featured Image")
            self.featured_image.setStyleSheet(
                "color:white; font-size:18px;"
            )

        left_layout.addWidget(self.featured_image)
        self.left_panel.setLayout(left_layout)

        # ================= RIGHT PANEL =================
        self.right_panel = QFrame()
        right_layout = QVBoxLayout()
        right_layout.setAlignment(Qt.AlignCenter)
        right_layout.setSpacing(10)

        # ================= BRANDING =================
        branding_layout = QVBoxLayout()
        branding_layout.setAlignment(Qt.AlignCenter)
        branding_layout.setSpacing(6)

        # LOGO
        logo = QLabel()
        logo.setAlignment(Qt.AlignCenter)

        logo_pix = QPixmap("app/assets/logo.png")

        if not logo_pix.isNull():
            size = 110
            logo.setPixmap(
                logo_pix.scaled(
                    size,
                    size,
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
            )
        else:
            logo.setText("LOGO")
            logo.setStyleSheet(
                "color:white; font-size:18px;"
            )

        # TITLE
        title = QLabel("PiYuGo")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("""
            font-size: 32px;
            font-weight: bold;
            color: white;
        """)

        # QUOTE
        quote = QLabel('"Navigate smarter, travel faster."')
        quote.setAlignment(Qt.AlignCenter)
        quote.setStyleSheet("""
            color: #b9bbbe;
            font-size: 12px;
        """)

        branding_layout.addWidget(logo)
        branding_layout.addWidget(title)
        branding_layout.addWidget(quote)

        # ================= LOGIN CARD =================
        self.card = QFrame()
        self.card.setFixedWidth(360)

        card_layout = QVBoxLayout()
        card_layout.setSpacing(12)

        section = QLabel("Login Account")
        section.setStyleSheet("""
            color:white;
            font-size:14px;
            font-weight:bold;
        """)

        # INPUTS
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText(
            "Email or Username"
        )

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText(
            "Password"
        )
        self.password_input.setEchoMode(
            QLineEdit.Password
        )

        # SHOW PASSWORD
        self.show_pass = QCheckBox("Show Password")
        self.show_pass.stateChanged.connect(
            self.toggle_password
        )

        # BUTTONS
        btn_layout = QHBoxLayout()

        self.login_button = QPushButton("Login")
        self.login_button.clicked.connect(
            self.login
        )

        self.signup_button = QPushButton("Sign Up")
        self.signup_button.clicked.connect(
            self.open_signup
        )

        btn_layout.addWidget(self.login_button)
        btn_layout.addWidget(self.signup_button)

        # BUILD CARD
        card_layout.addWidget(section)
        card_layout.addWidget(self.username_input)
        card_layout.addWidget(self.password_input)
        card_layout.addWidget(self.show_pass)
        card_layout.addLayout(btn_layout)

        self.card.setLayout(card_layout)

        # ================= BUILD RIGHT SIDE =================
        right_layout.addLayout(branding_layout)
        right_layout.addSpacing(15)
        right_layout.addWidget(self.card)

        self.right_panel.setLayout(right_layout)

        # ================= SPLIT SCREEN =================
        root_layout.addWidget(self.left_panel, 3)
        root_layout.addWidget(self.right_panel, 2)

        self.setLayout(root_layout)

    # ================= PASSWORD TOGGLE =================
    def toggle_password(self):
        if self.show_pass.isChecked():
            self.password_input.setEchoMode(
                QLineEdit.Normal
            )
        else:
            self.password_input.setEchoMode(
                QLineEdit.Password
            )

    # ================= THEME =================
    def apply_theme(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #2f3136;
                font-family: Arial;
            }

            QFrame {
                border-radius: 10px;
            }

            QLineEdit {
                background-color: #202225;
                color: white;
                border: 1px solid #202225;
                border-radius: 6px;
                padding: 10px;
                height: 30px;
            }

            QLineEdit:focus {
                border: 1px solid #5865F2;
            }

            QPushButton {
                background-color: #5865F2;
                color: white;
                border-radius: 6px;
                padding: 8px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #4752c4;
            }

            QPushButton:pressed {
                background-color: #3c45a5;
            }

            QCheckBox {
                color: #b9bbbe;
            }

            QMessageBox {
                background-color: #2f3136;
            }

            QMessageBox QLabel {
                color: white;
                font-size: 13px;
            }

            QMessageBox QPushButton {
                background-color: #5865F2;
                color: white;
                border-radius: 6px;
                padding: 6px 12px;
                min-width: 70px;
            }

            QMessageBox QPushButton:hover {
                background-color: #4752c4;
            }
        """)

    # ================= LOGIN =================
    def login(self):
        global current_user

        username = self.username_input.text()
        password = self.password_input.text()

        if database.check_user(username, password):
            current_user = username

            QMessageBox.information(
                self,
                "Success",
                f"Welcome {username}!"
            )

            self.open_dashboard()

        else:
            QMessageBox.warning(
                self,
                "Error",
                "Invalid username or password!"
            )

    # ================= OPEN SIGNUP =================
    def open_signup(self):
        from .signup import SignupWindow

        self.signup_window = SignupWindow()
        self.signup_window.show()
        self.close()

    # ================= OPEN DASHBOARD =================
    def open_dashboard(self):
        from app.gui.dashboard import DashboardWindow

        self.dashboard = DashboardWindow(
            current_user
        )

        self.dashboard.show()
        self.close()