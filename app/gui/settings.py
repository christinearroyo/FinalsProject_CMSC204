from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QComboBox, QFileDialog, QMessageBox
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtGui import QPixmap
import sqlite3
import os

class SettingsWindow(QWidget):
    theme_changed = pyqtSignal(str)

    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.setWindowTitle("Settings")
        self.setGeometry(250, 250, 400, 450)
        self.theme = "light"  # default
        self.db_path = os.path.join(os.path.dirname(__file__), "../database/piyugo.db")
        self.init_ui()
        self.apply_theme()  # Apply current theme

    def init_ui(self):
        self.layout = QVBoxLayout()

        # Ensure profile_pic column exists
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(users)")
        columns = [col[1] for col in cursor.fetchall()]
        if "profile_pic" not in columns:
            cursor.execute("ALTER TABLE users ADD COLUMN profile_pic TEXT")
            conn.commit()

        cursor.execute("SELECT username, password, theme, profile_pic FROM users WHERE username=?", (self.current_user,))
        result = cursor.fetchone()
        conn.close()
        if result:
            username, password, theme, profile_pic = result
        else:
            username, password, theme, profile_pic = self.current_user, "", "light", None

        self.theme = theme

        # Profile pic
        self.pic_label = QLabel()
        self.pic_label.setFixedSize(100, 100)
        self.pic_label.setStyleSheet("border: 1px solid black;")
        if profile_pic:
            self.pic_label.setPixmap(QPixmap(profile_pic).scaled(100, 100))
        self.layout.addWidget(self.pic_label)

        self.change_pic_btn = QPushButton("Change Profile Picture")
        self.change_pic_btn.clicked.connect(self.change_picture)
        self.layout.addWidget(self.change_pic_btn)

        # Username & password
        self.layout.addWidget(QLabel("Username:"))
        self.username_edit = QLineEdit(username)
        self.layout.addWidget(self.username_edit)

        self.layout.addWidget(QLabel("Password:"))
        self.password_edit = QLineEdit(password)
        self.password_edit.setEchoMode(QLineEdit.Password)
        self.layout.addWidget(self.password_edit)

        # Theme selection
        self.layout.addWidget(QLabel("Select Theme:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Light", "Dark"])
        self.theme_combo.setCurrentText(theme.capitalize())
        self.theme_combo.currentTextChanged.connect(self.on_theme_change)
        self.layout.addWidget(self.theme_combo)

        # Save button
        self.save_btn = QPushButton("Save Changes")
        self.save_btn.clicked.connect(self.save_changes)
        self.layout.addWidget(self.save_btn)

        self.setLayout(self.layout)

    # =================== Profile Picture ===================
    def change_picture(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Profile Picture", "", "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if file_path:
            self.pic_label.setPixmap(QPixmap(file_path).scaled(100, 100))
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET profile_pic=? WHERE username=?", (file_path, self.current_user))
            conn.commit()
            conn.close()

    # =================== Theme Handling ===================
    def on_theme_change(self, text):
        self.theme = text.lower()
        self.apply_theme()

    def apply_theme(self):
        if self.theme == "dark":
            self.setStyleSheet("""
                QWidget { background-color: #36393f; color: #ffffff; }
                QLineEdit { background-color: #2f3136; color: #ffffff; border: 1px solid #202225; padding: 5px; border-radius: 5px; }
                QLabel { color: #ffffff; }
                QPushButton { background-color: #5865F2; color: white; border-radius: 5px; padding: 6px; }
                QPushButton:hover { background-color: #4752c4; }
                QComboBox { background-color: #2f3136; color: #ffffff; border: 1px solid #202225; padding: 3px; border-radius: 5px; }
            """)
        else:
            self.setStyleSheet("""
                QWidget { background-color: #f6f6f6; color: #2c2f33; }
                QLineEdit { background-color: #ffffff; color: #2c2f33; border: 1px solid #dcdcdc; padding: 5px; border-radius: 5px; }
                QLabel { color: #2c2f33; }
                QPushButton { background-color: #5865F2; color: white; border-radius: 5px; padding: 6px; }
                QPushButton:hover { background-color: #4752c4; }
                QComboBox { background-color: #ffffff; color: #2c2f33; border: 1px solid #dcdcdc; padding: 3px; border-radius: 5px; }
            """)

    # =================== Save Settings ===================
    def save_changes(self):
        new_username = self.username_edit.text().strip()
        new_password = self.password_edit.text().strip()
        new_theme = self.theme

        if not new_username or not new_password:
            QMessageBox.warning(self, "Error", "Username and password cannot be empty!")
            return

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        if new_username != self.current_user:
            cursor.execute("SELECT username FROM users WHERE username=?", (new_username,))
            if cursor.fetchone():
                QMessageBox.warning(self, "Error", "Username already exists!")
                conn.close()
                return
            cursor.execute("UPDATE users SET username=? WHERE username=?", (new_username, self.current_user))
            self.current_user = new_username

        cursor.execute("UPDATE users SET password=?, theme=? WHERE username=?", (new_password, new_theme, self.current_user))
        conn.commit()
        conn.close()

        self.theme_changed.emit(new_theme)
        QMessageBox.information(self, "Success", "Settings updated successfully!")