from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QFileDialog,
    QMessageBox
)
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtGui import QPixmap

import sqlite3
import os


class SettingsWindow(QWidget):

    theme_changed = pyqtSignal(str)

    def __init__(self, current_user):
        super().__init__()

        self.current_user = current_user

        # dashboard reference
        # set from dashboard.py
        self.dashboard = None

        self.setWindowTitle(
            "Settings"
        )

        self.setGeometry(
            250,
            250,
            400,
            450
        )

        self.theme = "light"

        self.db_path = os.path.join(
            os.path.dirname(__file__),
            "../database/piyugo.db"
        )

        self.init_ui()

        self.apply_theme()

    # ================= UI =================
    def init_ui(self):

        self.layout = QVBoxLayout()

        # database
        conn = sqlite3.connect(
            self.db_path
        )

        cursor = conn.cursor()

        cursor.execute(
            "PRAGMA table_info(users)"
        )

        columns = [
            col[1]
            for col in cursor.fetchall()
        ]

        if "profile_pic" not in columns:
            cursor.execute("""
                ALTER TABLE users
                ADD COLUMN profile_pic TEXT
            """)

            conn.commit()

        cursor.execute("""
            SELECT username,
                   password,
                   theme,
                   profile_pic
            FROM users
            WHERE username=?
        """, (self.current_user,))

        result = cursor.fetchone()

        conn.close()

        if result:
            username, password, theme, profile_pic = result
        else:
            username = self.current_user
            password = ""
            theme = "light"
            profile_pic = None

        self.theme = theme

        # picture
        self.pic_label = QLabel()

        self.pic_label.setFixedSize(
            100,
            100
        )

        if profile_pic:
            self.pic_label.setPixmap(
                QPixmap(profile_pic).scaled(
                    100,
                    100
                )
            )

        self.layout.addWidget(
            self.pic_label
        )

        self.change_pic_btn = QPushButton(
            "Change Profile Picture"
        )

        self.change_pic_btn.clicked.connect(
            self.change_picture
        )

        self.layout.addWidget(
            self.change_pic_btn
        )

        # username
        self.layout.addWidget(
            QLabel("Username:")
        )

        self.username_edit = QLineEdit(
            username
        )

        self.layout.addWidget(
            self.username_edit
        )

        # password
        self.layout.addWidget(
            QLabel("Password:")
        )

        self.password_edit = QLineEdit(
            password
        )

        self.password_edit.setEchoMode(
            QLineEdit.Password
        )

        self.layout.addWidget(
            self.password_edit
        )

        # theme
        self.layout.addWidget(
            QLabel("Select Theme:")
        )

        self.theme_combo = QComboBox()

        self.theme_combo.addItems(
            ["Light", "Dark"]
        )

        self.theme_combo.setCurrentText(
            self.theme.capitalize()
        )

        self.theme_combo.currentTextChanged.connect(
            self.on_theme_change
        )

        self.layout.addWidget(
            self.theme_combo
        )

        # save
        self.save_btn = QPushButton(
            "Save Changes"
        )

        self.save_btn.clicked.connect(
            self.save_changes
        )

        self.layout.addWidget(
            self.save_btn
        )

        self.setLayout(
            self.layout
        )

    # ================= PROFILE PIC =================
    def change_picture(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Profile Picture",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp)"
        )

        if file_path:

            self.pic_label.setPixmap(
                QPixmap(file_path).scaled(
                    100,
                    100
                )
            )

            conn = sqlite3.connect(
                self.db_path
            )

            cursor = conn.cursor()

            cursor.execute("""
                UPDATE users
                SET profile_pic=?
                WHERE username=?
            """, (
                file_path,
                self.current_user
            ))

            conn.commit()

            conn.close()

    # ================= THEME CHANGE =================
    def on_theme_change(self, text):

        self.theme = text.lower()

        self.apply_theme()

        # update dashboard instantly
        if self.dashboard:
            self.dashboard.set_theme(
                self.theme
            )

    # ================= APPLY THEME =================
    def apply_theme(self):

        if self.theme == "dark":

            self.setStyleSheet("""
                QWidget {
                    background-color: #36393f;
                    color: white;
                }

                QLabel {
                    color: white;
                }

                QLineEdit, QComboBox {
                    background-color: #2f3136;
                    color: white;
                    border: 1px solid #202225;
                    border-radius: 5px;
                    padding: 5px;
                }

                QPushButton {
                    background-color: #5865F2;
                    color: white;
                    border-radius: 5px;
                    padding: 6px;
                }

                QPushButton:hover {
                    background-color: #4752c4;
                }

                QMessageBox QLabel {
                    color: white;
                }
            """)

        else:

            self.setStyleSheet("""
                QWidget {
                    background-color: #f6f6f6;
                    color: black;
                }

                QLabel {
                    color: black;
                }

                QLineEdit, QComboBox {
                    background-color: white;
                    color: black;
                    border: 1px solid #dcdcdc;
                    border-radius: 5px;
                    padding: 5px;
                }

                QPushButton {
                    background-color: #5865F2;
                    color: white;
                    border-radius: 5px;
                    padding: 6px;
                }

                QPushButton:hover {
                    background-color: #4752c4;
                }

                QMessageBox QLabel {
                    color: black;
                }
            """)

    # ================= SAVE =================
    def save_changes(self):

        new_username = (
            self.username_edit.text().strip()
        )

        new_password = (
            self.password_edit.text().strip()
        )

        if not new_username or not new_password:

            QMessageBox.warning(
                self,
                "Error",
                "Username and password cannot be empty!"
            )

            return

        conn = sqlite3.connect(
            self.db_path
        )

        cursor = conn.cursor()

        if new_username != self.current_user:

            cursor.execute("""
                SELECT username
                FROM users
                WHERE username=?
            """, (new_username,))

            if cursor.fetchone():

                QMessageBox.warning(
                    self,
                    "Error",
                    "Username already exists!"
                )

                conn.close()

                return

            cursor.execute("""
                UPDATE users
                SET username=?
                WHERE username=?
            """, (
                new_username,
                self.current_user
            ))

            self.current_user = new_username

        cursor.execute("""
            UPDATE users
            SET password=?,
                theme=?
            WHERE username=?
        """, (
            new_password,
            self.theme,
            self.current_user
        ))

        conn.commit()

        conn.close()

        self.theme_changed.emit(
            self.theme
        )

        QMessageBox.information(
            self,
            "Success",
            "Settings updated successfully!"
        )