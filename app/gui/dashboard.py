import os
import sqlite3

from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import (
    QTabWidget, QWidget, QHBoxLayout, QVBoxLayout, QLabel,
    QComboBox, QPushButton, QTextEdit,
    QLineEdit, QListWidget, QListWidgetItem,
    QMessageBox, QSizePolicy
)
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import Qt, QUrl

from app.gui.navigation import (
    load_campus_map,
    find_route,
    create_route_map,
    campus_buildings
)

from app.gui.campus_ai import CampusAI


class DashboardWindow(QWidget):

    def __init__(self, current_user):
        super().__init__()

        self.current_user = current_user
        self.theme_mode = "dark"

        self.db_path = os.path.join(
            os.path.dirname(__file__),
            "../database/piyugo.db"
        )

        self.setWindowTitle(f"Campus Navigation - PiYuGo [{self.current_user}]")
        self.setWindowIcon(QIcon("app/assets/logo.png"))

        self.graph = load_campus_map()
        self.ai = CampusAI()

        self.current_route = []
        self.map_center = None
        self.zoom_level = 17
        self.current_marker = None

        self.init_db()
        self.init_ui()

        self.load_favorites()
        self.load_archived()

        self.setWindowState(self.windowState() | Qt.WindowMaximized)
        self.setMinimumSize(1100, 650)

        self.apply_theme()

    # ================= DATABASE =================
    def init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS favorites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT,
                name TEXT,
                lat REAL,
                lon REAL,
                status TEXT DEFAULT 'active'
            )
        """)

        conn.commit()
        conn.close()

    # ================= UI =================
    def init_ui(self):

        self.webview = QWebEngineView()
        self.webview.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.start_combo = QComboBox()
        self.end_combo = QComboBox()
        self.start_combo.addItems(campus_buildings.keys())
        self.end_combo.addItems(campus_buildings.keys())

        self.route_btn = QPushButton("Generate Route")

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search building...")

        self.add_fav_btn = QPushButton("Add Favorite")
        self.delete_fav_btn = QPushButton("Delete")

        self.fav_list = QListWidget()
        self.archive_list = QListWidget()

        self.restore_btn = QPushButton("Restore")
        self.delete_archive_btn = QPushButton("Delete")

        self.zoom_in_btn = QPushButton("Zoom In")
        self.zoom_out_btn = QPushButton("Zoom Out")
        self.reset_btn = QPushButton("Reset View")

        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)

        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText("Ask Manuel...")

        self.settings_btn = QPushButton("Settings")
        self.logout_btn = QPushButton("Logout")

        # ================= TABS =================
        fav_tab = QWidget()
        fav_layout = QVBoxLayout()
        fav_layout.addWidget(QLabel("Favorites"))
        fav_layout.addWidget(self.fav_list)
        fav_layout.addWidget(self.add_fav_btn)
        fav_layout.addWidget(self.delete_fav_btn)
        fav_tab.setLayout(fav_layout)

        archive_tab = QWidget()
        archive_layout = QVBoxLayout()
        archive_layout.addWidget(QLabel("Archive"))
        archive_layout.addWidget(self.archive_list)
        archive_layout.addWidget(self.restore_btn)
        archive_layout.addWidget(self.delete_archive_btn)
        archive_tab.setLayout(archive_layout)

        self.tabs = QTabWidget()
        self.tabs.addTab(fav_tab, "Favorites")
        self.tabs.addTab(archive_tab, "Archive")

        # ================= SIGNALS =================
        self.route_btn.clicked.connect(self.generate_route)
        self.search_input.returnPressed.connect(self.search_building)

        self.add_fav_btn.clicked.connect(self.add_favorite)
        self.delete_fav_btn.clicked.connect(self.delete_favorite)

        self.restore_btn.clicked.connect(self.restore_favorite)
        self.delete_archive_btn.clicked.connect(self.delete_archive)

        self.fav_list.itemClicked.connect(self.select_favorite)
        self.archive_list.itemClicked.connect(self.select_archive)

        self.chat_input.returnPressed.connect(self.ask_ai)

        self.settings_btn.clicked.connect(self.open_settings)
        self.logout_btn.clicked.connect(self.logout)

        # ================= LAYOUT =================
        sidebar = QVBoxLayout()

        sidebar.addWidget(QLabel("Start"))
        sidebar.addWidget(self.start_combo)

        sidebar.addWidget(QLabel("Destination"))
        sidebar.addWidget(self.end_combo)

        sidebar.addWidget(self.route_btn)

        sidebar.addWidget(QLabel("Search"))
        sidebar.addWidget(self.search_input)

        sidebar.addWidget(self.tabs)

        sidebar.addWidget(QLabel("Controls"))
        sidebar.addWidget(self.zoom_in_btn)
        sidebar.addWidget(self.zoom_out_btn)
        sidebar.addWidget(self.reset_btn)

        sidebar.addWidget(QLabel("Chat"))
        sidebar.addWidget(self.chat_display)
        sidebar.addWidget(self.chat_input)

        sidebar.addStretch()
        sidebar.addWidget(self.settings_btn)
        sidebar.addWidget(self.logout_btn)

        main = QHBoxLayout()
        main.addLayout(sidebar, 1)
        main.addWidget(self.webview, 4)

        self.setLayout(main)

        self.load_map()

    # ================= AI (FIXED MANUEL) =================
    def ask_ai(self):
        q = self.chat_input.text().strip()
        if not q:
            return

        self.chat_display.append("You: " + q)

        result = self.ai.process_question(q)

        # ================= LOCATION =================
        if result["type"] == "location":
            place = result["place"]

            self.chat_display.append(
                f"Manuel: {place} is located on campus. "
                f"You can tap it on the map to view details."
            )

            lat, lon = campus_buildings[place]
            self.load_map(center=(lat, lon), zoom=19, single_marker=(lat, lon, place))

        # ================= ROUTE =================
        elif result["type"] == "route":
            start = result["start"]
            end = result["end"]

            self.chat_display.append(
                f"Manuel: I found a route from {start} to {end}. "
                f"Displaying it on the map now."
            )

            s_lat, s_lon = campus_buildings[start]
            e_lat, e_lon = campus_buildings[end]

            route = find_route(self.graph, s_lat, s_lon, e_lat, e_lon)
            self.load_map(route=route, center=(s_lat, s_lon))

        # ================= ENHANCED FALLBACK =================
        else:
            lower_q = q.lower()

            if "where is" in lower_q:
                self.chat_display.append(
                    "Manuel: Try typing the exact building name, like 'CCS' or 'Library'."
                )

            elif "help" in lower_q:
                self.chat_display.append(
                    "Manuel: You can ask me for routes like 'CCS to Library' or "
                    "ask where a building is located."
                )

            else:
                self.chat_display.append(
                    "Manuel: I’m not sure I understand. Try asking about a building or a route."
                )

        self.chat_input.clear()

    # ================= ROUTE (RESTORED FIX) =================
    def generate_route(self):
        start = self.start_combo.currentText()
        end = self.end_combo.currentText()

        s_lat, s_lon = campus_buildings[start]
        e_lat, e_lon = campus_buildings[end]

        route = find_route(self.graph, s_lat, s_lon, e_lat, e_lon)

        self.load_map(route=route, center=(s_lat, s_lon))

    # ================= SEARCH =================
    def search_building(self):
        name = self.search_input.text()

        if name in campus_buildings:
            lat, lon = campus_buildings[name]
            self.load_map(center=(lat, lon), zoom=19,
                          single_marker=(lat, lon, name))

    # ================= FAVORITES =================
    def load_favorites(self):
        self.fav_list.clear()

        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()

        cur.execute("""
            SELECT id, name FROM favorites
            WHERE username=? AND status='active'
        """, (self.current_user,))

        for fid, name in cur.fetchall():
            item = QListWidgetItem(name)
            item.setData(Qt.UserRole, fid)
            self.fav_list.addItem(item)

        conn.close()

    def load_archived(self):
        self.archive_list.clear()

        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()

        cur.execute("""
            SELECT id, name FROM favorites
            WHERE username=? AND status='archived'
        """, (self.current_user,))

        for fid, name in cur.fetchall():
            item = QListWidgetItem(name)
            item.setData(Qt.UserRole, fid)
            self.archive_list.addItem(item)

        conn.close()

    def add_favorite(self):
        name = self.search_input.text()
        if name not in campus_buildings:
            return

        lat, lon = campus_buildings[name]

        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO favorites (username, name, lat, lon)
            VALUES (?, ?, ?, ?)
        """, (self.current_user, name, lat, lon))

        conn.commit()
        conn.close()

        self.load_favorites()

    def delete_favorite(self):
        item = self.fav_list.currentItem()
        if not item:
            return

        fid = item.data(Qt.UserRole)

        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()

        cur.execute("UPDATE favorites SET status='archived' WHERE id=?", (fid,))

        conn.commit()
        conn.close()

        self.load_favorites()
        self.load_archived()

    def restore_favorite(self):
        item = self.archive_list.currentItem()
        if not item:
            return

        fid = item.data(Qt.UserRole)

        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()

        cur.execute("UPDATE favorites SET status='active' WHERE id=?", (fid,))

        conn.commit()
        conn.close()

        self.load_favorites()
        self.load_archived()

    def delete_archive(self):
        item = self.archive_list.currentItem()
        if not item:
            return

        fid = item.data(Qt.UserRole)

        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()

        cur.execute("DELETE FROM favorites WHERE id=?", (fid,))

        conn.commit()
        conn.close()

        self.load_archived()

    def select_favorite(self, item):
        name = item.text()
        lat, lon = campus_buildings[name]
        self.load_map(center=(lat, lon), zoom=19, single_marker=(lat, lon, name))

    def select_archive(self, item):
        self.chat_display.append("Archived: " + item.text())

    # ================= MAP =================
    def load_map(self, route=None, center=None, zoom=None, single_marker=None):

        if route is not None:
            self.current_route = route

        if center is not None:
            self.map_center = center

        if zoom is not None:
            self.zoom_level = zoom

        if single_marker is not None:
            self.current_marker = single_marker

        if self.map_center is None:
            lat = sum(v[0] for v in campus_buildings.values()) / len(campus_buildings)
            lon = sum(v[1] for v in campus_buildings.values()) / len(campus_buildings)
            self.map_center = (lat, lon)

        map_file = create_route_map(
            self.graph,
            route=self.current_route,
            center=self.map_center,
            zoom_start=self.zoom_level,
            single_marker=self.current_marker
        )

        self.webview.load(QUrl.fromLocalFile(os.path.abspath(map_file)))

    # ================= SETTINGS FIX =================
    def set_theme(self, mode):
        self.theme_mode = mode
        self.apply_theme()

    def open_settings(self):
        from .settings import SettingsWindow
        self.settings_window = SettingsWindow(self.current_user)
        self.settings_window.dashboard = self
        self.settings_window.show()

    # ================= THEME (DISCORD STYLE) =================
    def apply_theme(self):

        if self.theme_mode == "light":
            bg = "#f2f3f5"
            panel = "#ffffff"
            text = "#111"
        else:
            bg = "#36393f"
            panel = "#2f3136"
            text = "#fff"

        self.setStyleSheet(f"""
            QWidget {{
                background: {bg};
                color: {text};
            }}

            QLabel {{
                color: {text};
            }}

            QTabWidget::pane {{
                border: none;
                background: {panel};
            }}

            QTabBar::tab {{
                background: {panel};
                padding: 10px;
                border-radius: 10px;
                margin: 2px;
            }}

            QTabBar::tab:selected {{
                background: #5865F2;
                color: white;
            }}

            QLineEdit, QTextEdit, QListWidget, QComboBox {{
                background: {panel};
                color: {text};
                border: none;
                border-radius: 10px;
                padding: 10px;
            }}

            QPushButton {{
                background: #5865F2;
                color: white;
                border-radius: 12px;
                padding: 10px;
                font-size: 14px;
            }}

            QPushButton:hover {{
                background: #4752c4;
            }}
        """)

    # ================= LOGOUT =================
    def logout(self):
        reply = QMessageBox.question(self, "Logout", "Are you sure?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            from .login import LoginWindow
            self.login_window = LoginWindow()
            self.login_window.show()
            self.close()