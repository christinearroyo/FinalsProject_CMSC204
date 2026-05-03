import os
import sqlite3

from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QComboBox, QPushButton,
    QTextEdit, QLineEdit, QListWidget, QListWidgetItem, QMessageBox,
    QSizePolicy
)
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import Qt, QUrl

from app.gui.navigation import load_campus_map, find_route, create_route_map, campus_buildings
from app.gui.campus_ai import CampusAI


class DashboardWindow(QWidget):
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user

        self.setWindowTitle(f"Campus Navigation - PiYuGo ni Mel [{self.current_user}]")
        self.graph = load_campus_map()
        self.ai = CampusAI()
        self.favorites = set()
        self.current_route = []
        self.map_center = None
        self.zoom_level = 17

        self.setWindowIcon(QIcon("app/assets/logo.png"))
        self.init_ui()

        # start maximized but still resizable
        self.setWindowState(self.windowState() | Qt.WindowMaximized)

        self.setMinimumSize(1100, 650)
        self.apply_theme()

    # =================== UI ===================
    def init_ui(self):

        self.webview = QWebEngineView()
        self.webview.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        # ================= CONTROLS =================
        self.start_combo = QComboBox()
        self.end_combo = QComboBox()
        self.start_combo.addItems(campus_buildings.keys())
        self.end_combo.addItems(campus_buildings.keys())

        self.route_btn = QPushButton("Generate Route")

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search building...")

        self.add_fav_btn = QPushButton("Add to Favorites")

        self.fav_list = QListWidget()

        self.zoom_in_btn = QPushButton("Zoom In")
        self.zoom_out_btn = QPushButton("Zoom Out")
        self.reset_btn = QPushButton("Reset View")

        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)

        # 🔥 compact chat input
        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText("Ask Manuel...")
        self.chat_input.setMinimumHeight(28)
        self.chat_input.setMaximumHeight(30)
        self.chat_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        self.settings_btn = QPushButton("Settings")
        self.logout_btn = QPushButton("Logout")

        # ================= SMALLER UI SCALE =================
        buttons = [
            self.route_btn, self.add_fav_btn,
            self.zoom_in_btn, self.zoom_out_btn,
            self.reset_btn, self.settings_btn, self.logout_btn
        ]

        inputs = [
            self.start_combo, self.end_combo,
            self.search_input
        ]

        for b in buttons:
            b.setMinimumHeight(36)
            b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        for i in inputs:
            i.setMinimumHeight(32)
            i.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        self.chat_display.setMinimumHeight(160)
        self.fav_list.setMinimumHeight(100)

        # ================= SIGNALS =================
        self.route_btn.clicked.connect(self.generate_route)
        self.search_input.returnPressed.connect(self.search_building)
        self.add_fav_btn.clicked.connect(self.add_favorite)

        self.zoom_in_btn.clicked.connect(lambda: self.change_zoom(1))
        self.zoom_out_btn.clicked.connect(lambda: self.change_zoom(-1))
        self.reset_btn.clicked.connect(self.reset_map)

        self.chat_input.returnPressed.connect(self.ask_ai)

        self.settings_btn.clicked.connect(self.open_settings)
        self.logout_btn.clicked.connect(self.logout)

        self.fav_list.itemClicked.connect(self.select_favorite)

        # ================= SIDEBAR =================
        sidebar = QVBoxLayout()
        sidebar.setSpacing(6)

        sidebar.addWidget(QLabel("Select Start"))
        sidebar.addWidget(self.start_combo)

        sidebar.addWidget(QLabel("Select Destination"))
        sidebar.addWidget(self.end_combo)

        sidebar.addWidget(self.route_btn)

        sidebar.addWidget(QLabel("Search"))
        sidebar.addWidget(self.search_input)

        sidebar.addWidget(self.add_fav_btn)

        sidebar.addWidget(QLabel("Favorites"))
        sidebar.addWidget(self.fav_list)

        sidebar.addWidget(QLabel("Controls"))
        sidebar.addWidget(self.zoom_in_btn)
        sidebar.addWidget(self.zoom_out_btn)
        sidebar.addWidget(self.reset_btn)

        sidebar.addWidget(QLabel("Ask Manuel"))
        sidebar.addWidget(self.chat_display)
        sidebar.addWidget(self.chat_input)

        sidebar.addStretch()

        sidebar.addWidget(self.settings_btn)
        sidebar.addWidget(self.logout_btn)

        # ================= MAIN =================
        main_layout = QHBoxLayout()
        main_layout.setSpacing(10)

        main_layout.addLayout(sidebar, 1)
        main_layout.addWidget(self.webview, 4)

        self.setLayout(main_layout)

        self.load_map()

    # ================= MAP =================
    def load_map(self, route=None, center=None, zoom=None, single_marker=None):
        self.current_route = route or []

        if center:
            self.map_center = center

        if zoom:
            self.zoom_level = zoom

        if not self.map_center:
            lat = sum(c[0] for c in campus_buildings.values()) / len(campus_buildings)
            lon = sum(c[1] for c in campus_buildings.values()) / len(campus_buildings)
            self.map_center = (lat, lon)

        map_file = create_route_map(
            self.graph,
            route=self.current_route,
            zoom_start=self.zoom_level,
            single_marker=single_marker
        )

        self.webview.load(QUrl.fromLocalFile(os.path.abspath(map_file)))

    # ================= ROUTING =================
    def generate_route(self):
        start = self.start_combo.currentText()
        end = self.end_combo.currentText()

        s_lat, s_lon = campus_buildings[start]
        e_lat, e_lon = campus_buildings[end]

        route = find_route(self.graph, s_lat, s_lon, e_lat, e_lon)

        self.load_map(route=route, center=(s_lat, s_lon))

        self.chat_display.append(f"Manuel: Route from {start} to {end}")

    def change_zoom(self, delta):
        self.zoom_level = max(10, min(22, self.zoom_level + delta))
        self.load_map(route=self.current_route, center=self.map_center, zoom=self.zoom_level)

    def reset_map(self):
        self.current_route = []
        self.map_center = None
        self.zoom_level = 17
        self.load_map()

    # ================= SEARCH =================
    def search_building(self):
        name = self.search_input.text()

        if name in campus_buildings:
            lat, lon = campus_buildings[name]
            self.load_map(center=(lat, lon), zoom=19, single_marker=(lat, lon, name))
        else:
            self.chat_display.append("Manuel: Building not found 😅")

    def add_favorite(self):
        name = self.search_input.text()

        if name in campus_buildings and name not in self.favorites:
            self.favorites.add(name)
            self.fav_list.addItem(QListWidgetItem(name))

    def select_favorite(self, item):
        name = item.text()
        lat, lon = campus_buildings[name]
        self.load_map(center=(lat, lon), zoom=19, single_marker=(lat, lon, name))

    # ================= AI =================
    def ask_ai(self):
        q = self.chat_input.text()
        self.chat_display.append("You: " + q)

        result = self.ai.process_question(q)

        if result["type"] == "route":
            s = result["start"]
            e = result["end"]

            s_lat, s_lon = campus_buildings[s]
            e_lat, e_lon = campus_buildings[e]

            route = find_route(self.graph, s_lat, s_lon, e_lat, e_lon)
            self.load_map(route=route)

        elif result["type"] == "location":
            p = result["place"]
            lat, lon = campus_buildings[p]
            self.load_map(center=(lat, lon), zoom=19, single_marker=(lat, lon, p))

        self.chat_input.clear()

    # ================= SETTINGS =================
    def open_settings(self):
        from .settings import SettingsWindow
        self.settings_window = SettingsWindow(self.current_user)
        self.settings_window.show()

    # ================= THEME =================
    def apply_theme(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #36393f;
                color: #ffffff;
                font-size: 12.5px;
            }

            QLabel {
                color: #b9bbbe;
            }

            QLineEdit, QTextEdit, QComboBox, QListWidget {
                background-color: #2f3136;
                color: white;
                border: 1px solid #202225;
                border-radius: 6px;
                padding: 5px;
            }

            QPushButton {
                background-color: #5865F2;
                color: white;
                border-radius: 6px;
                padding: 6px;
            }

            QPushButton:hover {
                background-color: #4752c4;
            }
        """)

    def logout(self):
        from .login import LoginWindow

        reply = QMessageBox.question(
            self, "Logout", "Are you sure you want to logout?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.login_window = LoginWindow()
            self.login_window.show()
            self.close()