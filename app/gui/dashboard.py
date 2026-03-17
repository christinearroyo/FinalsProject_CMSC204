import os
from PyQt5.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QComboBox, QPushButton,
    QTextEdit, QLineEdit, QListWidget, QListWidgetItem, QMessageBox
)
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import QUrl
from .navigation import load_campus_map, find_route, create_route_map, campus_buildings
from .campus_ai import CampusAI
import sqlite3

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

        self.init_ui()
        self.setMinimumSize(1200, 700)
        self.apply_theme()  # Apply saved theme

    # =================== UI ===================
    def init_ui(self):
        # Map view
        self.webview = QWebEngineView()

        # Navigation controls
        self.start_combo = QComboBox()
        self.start_combo.addItems(campus_buildings.keys())
        self.end_combo = QComboBox()
        self.end_combo.addItems(campus_buildings.keys())
        self.route_btn = QPushButton("Generate Route")
        self.route_btn.clicked.connect(self.generate_route)

        # Search & favorites
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search building...")
        self.search_input.returnPressed.connect(self.search_building)

        self.fav_list = QListWidget()
        self.fav_list.itemClicked.connect(self.select_favorite)
        self.add_fav_btn = QPushButton("Add to Favorites")
        self.add_fav_btn.clicked.connect(self.add_favorite)

        # Map controls
        self.zoom_in_btn = QPushButton("Zoom In")
        self.zoom_in_btn.clicked.connect(lambda: self.change_zoom(1))
        self.zoom_out_btn = QPushButton("Zoom Out")
        self.zoom_out_btn.clicked.connect(lambda: self.change_zoom(-1))
        self.reset_btn = QPushButton("Reset View")
        self.reset_btn.clicked.connect(self.reset_map)

        # AI chat
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText("Ask Manuel...")
        self.chat_input.returnPressed.connect(self.ask_ai)

        # Settings & Logout
        self.settings_btn = QPushButton("Settings")
        self.settings_btn.clicked.connect(self.open_settings)
        self.logout_btn = QPushButton("Logout")
        self.logout_btn.clicked.connect(self.logout)

        # Sidebar layout
        sidebar = QVBoxLayout()
        sidebar.addWidget(QLabel("Select Start"))
        sidebar.addWidget(self.start_combo)
        sidebar.addWidget(QLabel("Select Destination"))
        sidebar.addWidget(self.end_combo)
        sidebar.addWidget(self.route_btn)
        sidebar.addWidget(QLabel("Search Building"))
        sidebar.addWidget(self.search_input)
        sidebar.addWidget(self.add_fav_btn)
        sidebar.addWidget(QLabel("Favorites"))
        sidebar.addWidget(self.fav_list)
        sidebar.addWidget(QLabel("Map Controls"))
        sidebar.addWidget(self.zoom_in_btn)
        sidebar.addWidget(self.zoom_out_btn)
        sidebar.addWidget(self.reset_btn)
        sidebar.addWidget(QLabel("Ask Manuel"))
        sidebar.addWidget(self.chat_display)
        sidebar.addWidget(self.chat_input)
        sidebar.addStretch()
        sidebar.addWidget(self.settings_btn)
        sidebar.addWidget(self.logout_btn)

        main_layout = QHBoxLayout()
        main_layout.addLayout(sidebar, 1)
        main_layout.addWidget(self.webview, 4)
        self.setLayout(main_layout)

        self.load_map()

    # =================== Map & Navigation ===================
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
            start_name=None,
            end_name=None,
            zoom_start=self.zoom_level,
            single_marker=single_marker
        )
        self.webview.load(QUrl.fromLocalFile(os.path.abspath(map_file)))

    def generate_route(self):
        start = self.start_combo.currentText()
        end = self.end_combo.currentText()
        start_lat, start_lon = campus_buildings[start]
        end_lat, end_lon = campus_buildings[end]
        route = find_route(self.graph, start_lat, start_lon, end_lat, end_lon)
        self.load_map(route=route, center=(start_lat, start_lon))
        self.chat_display.append(f"Manuel: Route from {start} to {end}")

    def change_zoom(self, delta):
        self.zoom_level = max(10, min(22, self.zoom_level + delta))
        self.load_map(route=self.current_route, center=self.map_center, zoom=self.zoom_level)
        self.chat_display.append("Manuel: Zoomed in" if delta > 0 else "Manuel: Zoomed out")

    def reset_map(self):
        self.current_route = []
        self.map_center = None
        self.zoom_level = 17
        self.load_map()
        self.chat_display.append("Manuel: Map reset")

    def search_building(self):
        name = self.search_input.text()
        if name in campus_buildings:
            lat, lon = campus_buildings[name]
            self.load_map(route=None, center=(lat, lon), zoom=19, single_marker=(lat, lon, name))
            self.chat_display.append(f"Manuel: Zoomed to {name}")
        else:
            self.chat_display.append("Manuel: Building not found 😅")

    def add_favorite(self):
        name = self.search_input.text()
        if name in campus_buildings and name not in self.favorites:
            self.favorites.add(name)
            self.fav_list.addItem(QListWidgetItem(name))
            self.chat_display.append(f"Manuel: Added {name} to favorites")
        elif name in self.favorites:
            self.chat_display.append("Manuel: Already in favorites")
        else:
            self.chat_display.append("Manuel: Building not found 😅")

    def select_favorite(self, item):
        name = item.text()
        if name in campus_buildings:
            lat, lon = campus_buildings[name]
            self.load_map(route=None, center=(lat, lon), zoom=19, single_marker=(lat, lon, name))
            self.chat_display.append(f"Manuel: Showing favorite {name}")

    # =================== AI Assistant ===================
    def ask_ai(self):
        question = self.chat_input.text()
        self.chat_display.append("You: " + question)
        result = self.ai.process_question(question)
        if result["type"] == "route":
            start = result["start"]
            end = result["end"]
            start_lat, start_lon = campus_buildings[start]
            end_lat, end_lon = campus_buildings[end]
            route = find_route(self.graph, start_lat, start_lon, end_lat, end_lon)
            self.load_map(route=route, center=(start_lat, start_lon))
            self.chat_display.append(f"Manuel: Showing route from {start} to {end}")
        elif result["type"] == "location":
            place = result["place"]
            lat, lon = campus_buildings[place]
            self.load_map(route=None, center=(lat, lon), zoom=19, single_marker=(lat, lon, place))
            self.chat_display.append(f"Manuel: Zoomed to {place}")
        else:
            self.chat_display.append("Manuel: Sorry, di ko maintindihan 😅")
        self.chat_input.clear()

    # =================== Settings & Logout ===================
    def open_settings(self):
        from .settings import SettingsWindow
        from app.database import database

        self.settings_window = SettingsWindow(current_user=self.current_user)
        self.settings_window.theme_changed.connect(self.apply_theme)
        self.settings_window.show()

    def apply_theme(self, theme=None):
        db_path = os.path.join(os.path.dirname(__file__), "../database/piyugo.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT theme FROM users WHERE username=?", (self.current_user,))
        result = cursor.fetchone()
        conn.close()

        current_theme = theme or (result[0] if result else "light")

        if current_theme == "dark":
            # Discord Dark
            self.setStyleSheet("""
                QWidget { background-color: #36393f; color: #ffffff; }
                QLineEdit, QTextEdit, QComboBox, QListWidget { background-color: #2f3136; color: #ffffff; border: 1px solid #202225; }
                QPushButton { background-color: #5865F2; color: white; border-radius: 5px; padding: 5px; }
                QPushButton:hover { background-color: #4752c4; }
            """)
        else:
            # Discord Light
            self.setStyleSheet("""
                QWidget { background-color: #f6f6f6; color: #2c2f33; }
                QLineEdit, QTextEdit, QComboBox, QListWidget { background-color: #ffffff; color: #2c2f33; border: 1px solid #dcdcdc; }
                QPushButton { background-color: #5865F2; color: white; border-radius: 5px; padding: 5px; }
                QPushButton:hover { background-color: #4752c4; }
            """)

    def logout(self):
        from .login import LoginWindow
        reply = QMessageBox.question(self, "Logout", "Are you sure you want to logout?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.login_window = LoginWindow()
            self.login_window.show()
            self.close()