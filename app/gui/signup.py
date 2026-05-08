from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QHBoxLayout,
    QFrame, QCheckBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QIcon

from app.database import database


class SignupWindow(QWidget):
    def __init__(self):
        super().__init__()

        # ================= WINDOW =================
        self.setWindowTitle("PiYuGo | Sign Up")
        self.setWindowIcon(
            QIcon("app/assets/logo.png")
        )

        self.init_ui()
        self.apply_theme()

        self.showMaximized()

    def init_ui(self):
        # ================= ROOT =================
        root_layout = QHBoxLayout()
        root_layout.setContentsMargins(
            0, 0, 0, 0
        )
        root_layout.setSpacing(0)

        # ================= LEFT PANEL =================
        self.left_panel = QFrame()

        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(
            0, 0, 0, 0
        )

        self.featured_image = QLabel()
        self.featured_image.setAlignment(
            Qt.AlignCenter
        )

        pixmap = QPixmap(
            "app/assets/feature.png"
        )

        if not pixmap.isNull():
            self.featured_image.setPixmap(
                pixmap
            )
            self.featured_image.setScaledContents(
                True
            )
        else:
            self.featured_image.setText(
                "Featured Image"
            )
            self.featured_image.setStyleSheet("""
                color: white;
                font-size: 18px;
            """)

        left_layout.addWidget(
            self.featured_image
        )

        self.left_panel.setLayout(
            left_layout
        )

        # ================= RIGHT PANEL =================
        self.right_panel = QFrame()

        right_layout = QVBoxLayout()
        right_layout.setAlignment(
            Qt.AlignCenter
        )
        right_layout.setSpacing(10)

        # ================= BRANDING =================
        branding = QVBoxLayout()
        branding.setAlignment(
            Qt.AlignCenter
        )
        branding.setSpacing(6)

        logo = QLabel()
        logo.setAlignment(
            Qt.AlignCenter
        )

        logo_pix = QPixmap(
            "app/assets/logo.png"
        )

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
            logo.setStyleSheet("""
                color: white;
                font-size: 18px;
            """)

        title = QLabel("PiYuGo")
        title.setAlignment(
            Qt.AlignCenter
        )
        title.setStyleSheet("""
            font-size: 32px;
            font-weight: bold;
            color: white;
        """)

        quote = QLabel(
            '"Navigate smarter, travel faster."'
        )
        quote.setAlignment(
            Qt.AlignCenter
        )
        quote.setStyleSheet("""
            color: #b9bbbe;
            font-size: 12px;
        """)

        branding.addWidget(logo)
        branding.addWidget(title)
        branding.addWidget(quote)

        # ================= SIGNUP CARD =================
        self.card = QFrame()
        self.card.setFixedWidth(360)

        card_layout = QVBoxLayout()
        card_layout.setSpacing(12)

        section = QLabel(
            "Create Account"
        )
        section.setStyleSheet("""
            color: white;
            font-size: 14px;
            font-weight: bold;
        """)

        # ================= INPUTS =================
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText(
            "Username"
        )

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText(
            "Password"
        )
        self.password_input.setEchoMode(
            QLineEdit.Password
        )

        self.confirm_input = QLineEdit()
        self.confirm_input.setPlaceholderText(
            "Confirm Password"
        )
        self.confirm_input.setEchoMode(
            QLineEdit.Password
        )

        # ================= SHOW PASSWORD =================
        self.show_pass = QCheckBox(
            "Show Passwords"
        )

        self.show_pass.stateChanged.connect(
            self.toggle_passwords
        )

        # ================= BUTTONS =================
        btn_layout = QHBoxLayout()

        self.back_btn = QPushButton(
            "Back"
        )
        self.back_btn.clicked.connect(
            self.open_login
        )

        self.signup_btn = QPushButton(
            "Sign Up"
        )
        self.signup_btn.clicked.connect(
            self.signup
        )

        btn_layout.addWidget(
            self.back_btn
        )

        btn_layout.addWidget(
            self.signup_btn
        )

        # ================= BUILD CARD =================
        card_layout.addWidget(
            section
        )

        card_layout.addWidget(
            self.username_input
        )

        card_layout.addWidget(
            self.password_input
        )

        card_layout.addWidget(
            self.confirm_input
        )

        card_layout.addWidget(
            self.show_pass
        )

        card_layout.addLayout(
            btn_layout
        )

        self.card.setLayout(
            card_layout
        )

        # ================= BUILD RIGHT SIDE =================
        right_layout.addLayout(
            branding
        )

        right_layout.addSpacing(15)

        right_layout.addWidget(
            self.card
        )

        self.right_panel.setLayout(
            right_layout
        )

        # ================= SPLIT SCREEN =================
        root_layout.addWidget(
            self.left_panel, 3
        )

        root_layout.addWidget(
            self.right_panel, 2
        )

        self.setLayout(
            root_layout
        )

    # ================= PASSWORD TOGGLE =================
    def toggle_passwords(self):
        mode = (
            QLineEdit.Normal
            if self.show_pass.isChecked()
            else QLineEdit.Password
        )

        self.password_input.setEchoMode(
            mode
        )

        self.confirm_input.setEchoMode(
            mode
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

    # ================= SIGNUP =================
    def signup(self):
        username = self.username_input.text()
        password = self.password_input.text()
        confirm = self.confirm_input.text()

        if not username or not password:
            QMessageBox.warning(
                self,
                "Error",
                "Please fill all fields!"
            )
            return

        if password != confirm:
            QMessageBox.warning(
                self,
                "Error",
                "Passwords do not match!"
            )
            return

        if not database.create_user(
            username,
            password
        ):
            QMessageBox.warning(
                self,
                "Error",
                "Username already exists!"
            )
            return

        QMessageBox.information(
            self,
            "Success",
            "Account created successfully!"
        )

        self.open_login()

    # ================= OPEN LOGIN =================
    def open_login(self):
        from .login import LoginWindow

        self.login_window = LoginWindow()
        self.login_window.show()

        self.close()