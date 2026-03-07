import sys
import os
from PyQt5.QtWidgets import QApplication, QVBoxLayout, QPushButton, QWidget, QComboBox, QLabel, QHBoxLayout
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import QUrl
from navigation import load_campus_map, find_route, create_route_map, campus_buildings

class CampusNavigationApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Campus Navigation System")
        self.setGeometry(100, 100, 1200, 700)  # wide window for map

        # Load campus map graph
        self.graph = load_campus_map()

        # Web view for map
        self.webview = QWebEngineView()

        # Start & End building dropdowns
        self.start_combo = QComboBox()
        self.start_combo.addItems(campus_buildings.keys())
        self.end_combo = QComboBox()
        self.end_combo.addItems(campus_buildings.keys())

        # Generate Route Button
        self.button = QPushButton("Generate Route")
        self.button.clicked.connect(self.generate_route)

        # Sidebar layout
        control_layout = QVBoxLayout()
        control_layout.addWidget(QLabel("Select Start:"))
        control_layout.addWidget(self.start_combo)
        control_layout.addWidget(QLabel("Select Destination:"))
        control_layout.addWidget(self.end_combo)
        control_layout.addWidget(self.button)
        control_layout.addStretch()  # push controls to top

        # Main layout (sidebar + map)
        main_layout = QHBoxLayout()
        main_layout.addLayout(control_layout, 1)  # sidebar narrow
        main_layout.addWidget(self.webview, 4)    # map bigger on right and responsive
        self.setLayout(main_layout)

        # Load default map
        default_map = create_route_map(self.graph, [])
        self.webview.load(QUrl.fromLocalFile(os.path.abspath(default_map)))

    def generate_route(self):
        start_name = self.start_combo.currentText()
        end_name = self.end_combo.currentText()

        start_lat, start_lon = campus_buildings[start_name]
        end_lat, end_lon = campus_buildings[end_name]

        route = find_route(self.graph, start_lat, start_lon, end_lat, end_lon)
        map_file = create_route_map(self.graph, route, start_name, end_name)
        self.webview.load(QUrl.fromLocalFile(os.path.abspath(map_file)))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CampusNavigationApp()
    window.show()
    sys.exit(app.exec_())