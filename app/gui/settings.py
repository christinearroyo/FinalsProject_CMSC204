from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QComboBox,
    QFileDialog, QMessageBox
)
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtGui import QPixmap
import sys

class SettingsWindow(QWidget):
    theme_changed = pyqtSignal(str)

    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.setWindowTitle("Settings")
        self.setGeometry(250, 250, 400, 450)
        self.init_ui()

    def init_ui(self):
        from .login import users_db  # runtime import
        self.layout = QVBoxLayout()

        # Profile picture
        self.pic_label = QLabel()
        self.pic_label.setFixedSize(100, 100)
        self.pic_label.setStyleSheet("border: 1px solid black;")
        pic_path = users_db.get(self.current_user, {}).get('profile_pic', None)
        if pic_path:
            self.pic_label.setPixmap(QPixmap(pic_path).scaled(100, 100))
        self.layout.addWidget(self.pic_label)

        self.change_pic_btn = QPushButton("Change Profile Picture")
        self.change_pic_btn.clicked.connect(self.change_picture)
        self.layout.addWidget(self.change_pic_btn)

        # Username
        self.layout.addWidget(QLabel("Username:"))
        self.username_edit = QLineEdit(self.current_user)
        self.layout.addWidget(self.username_edit)

        # Password
        self.layout.addWidget(QLabel("Password:"))
        self.password_edit = QLineEdit(users_db[self.current_user]['password'])
        self.password_edit.setEchoMode(QLineEdit.Password)
        self.layout.addWidget(self.password_edit)

        # Theme selection
        self.layout.addWidget(QLabel("Select Theme:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Light", "Dark"])
        current_theme = users_db[self.current_user]['theme']
        self.theme_combo.setCurrentText(current_theme.capitalize())
        self.layout.addWidget(self.theme_combo)

        # Save button
        self.save_btn = QPushButton("Save Changes")
        self.save_btn.clicked.connect(self.save_changes)
        self.layout.addWidget(self.save_btn)

        self.setLayout(self.layout)

    def change_picture(self):
        from .login import users_db
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Profile Picture", "", "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if file_path:
            self.pic_label.setPixmap(QPixmap(file_path).scaled(100, 100))
            users_db[self.current_user]['profile_pic'] = file_path

    def save_changes(self):
        from .login import users_db
        new_username = self.username_edit.text().strip()
        new_password = self.password_edit.text().strip()
        new_theme = self.theme_combo.currentText().lower()

        if not new_username or not new_password:
            QMessageBox.warning(self, "Error", "Username and password cannot be empty!")
            return

        # Update username safely
        if new_username != self.current_user:
            if new_username in users_db:
                QMessageBox.warning(self, "Error", "Username already exists!")
                return
            users_db[new_username] = users_db.pop(self.current_user)
            self.current_user = new_username
            # Update global current_user in login.py
            module = sys.modules['app.gui.login']
            module.current_user = new_username

        # Update password and theme
        users_db[self.current_user]['password'] = new_password
        users_db[self.current_user]['theme'] = new_theme

        # Emit theme change signal
        self.theme_changed.emit(new_theme)
        QMessageBox.information(self, "Success", "Settings updated successfully!")