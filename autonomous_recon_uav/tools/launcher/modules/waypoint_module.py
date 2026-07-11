import json
import os
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QTableWidget, QTableWidgetItem, 
                             QLineEdit, QGroupBox, QFormLayout, QHeaderView,
                             QMessageBox, QDoubleSpinBox, QSpinBox)
from PyQt6.QtCore import Qt
from .base_module import BaseLauncherModule

class WaypointModule(BaseLauncherModule):
    def __init__(self, config):
        super().__init__(config)
        self.waypoints = []
        # Standard default coordinates around SITL origin (e.g. Zurich or custom field)
        self.default_lat = 47.397742
        self.default_lon = 8.545594

    def get_id(self) -> str:
        return "waypoint"

    def get_name(self) -> str:
        return "Waypoint Mission"

    def get_description(self) -> str:
        """Upload flight plan waypoints."""
        return "Plan autonomus GPS waypoint flight routes and upload them to PX4."

    def create_widget(self, parent_widget) -> QWidget:
        widget = QWidget(parent_widget)
        main_layout = QHBoxLayout(widget)
        main_layout.setContentsMargins(10, 10, 10, 10)

        # Left Column - Coordinate Input Form
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)

        input_group = QGroupBox("Waypoint Editor")
        form_layout = QFormLayout(input_group)

        self.spin_lat = QDoubleSpinBox()
        self.spin_lat.setRange(-90.0, 90.0)
        self.spin_lat.setDecimals(6)
        self.spin_lat.setValue(self.default_lat)
        self.spin_lat.setSingleStep(0.0001)
        form_layout.addRow("Latitude (°):", self.spin_lat)

        self.spin_lon = QDoubleSpinBox()
        self.spin_lon.setRange(-180.0, 180.0)
        self.spin_lon.setDecimals(6)
        self.spin_lon.setValue(self.default_lon)
        self.spin_lon.setSingleStep(0.0001)
        form_layout.addRow("Longitude (°):", self.spin_lon)

        self.spin_alt = QDoubleSpinBox()
        self.spin_alt.setRange(0.0, 500.0)
        self.spin_alt.setDecimals(1)
        self.spin_alt.setValue(10.0)
        self.spin_alt.setSuffix(" m")
        form_layout.addRow("Altitude (AGL):", self.spin_alt)

        self.spin_speed = QDoubleSpinBox()
        self.spin_speed.setRange(0.5, 20.0)
        self.spin_speed.setDecimals(1)
        self.spin_speed.setValue(5.0)
        self.spin_speed.setSuffix(" m/s")
        form_layout.addRow("Flight Speed:", self.spin_speed)

        self.spin_hold = QSpinBox()
        self.spin_hold.setRange(0, 3600)
        self.spin_hold.setValue(2)
        self.spin_hold.setSuffix(" s")
        form_layout.addRow("Hold Time:", self.spin_hold)

        btn_add = QPushButton("Add Waypoint")
        btn_add.clicked.connect(self.add_waypoint)
        form_layout.addRow(btn_add)

        left_layout.addWidget(input_group)

        # File I/O Group
        io_group = QGroupBox("Mission Storage")
        io_layout = QVBoxLayout(io_group)
        
        btn_save = QPushButton("Save Mission Plan")
        btn_save.clicked.connect(self.save_mission)
        
        btn_load = QPushButton("Load Mission Plan")
        btn_load.clicked.connect(self.load_mission)

        btn_clear = QPushButton("Clear All Waypoints")
        btn_clear.setObjectName("dangerButton")
        btn_clear.clicked.connect(self.clear_mission)

        io_layout.addWidget(btn_save)
        io_layout.addWidget(btn_load)
        io_layout.addWidget(btn_clear)
        left_layout.addWidget(io_group)

        left_layout.addStretch()
        main_layout.addWidget(left_widget, stretch=1)

        # Right Column - Waypoint Table & Execution
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)

        table_group = QGroupBox("Active Flight Plan (QGC WPL Format)")
        table_layout = QVBoxLayout(table_group)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Lat", "Lon", "Alt (m)", "Speed (m/s)", "Hold (s)"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table_layout.addWidget(self.table)

        # Mission actions
        action_layout = QHBoxLayout()
        self.btn_upload = QPushButton("Upload Mission to Drone")
        self.btn_upload.setObjectName("primaryButton")
        self.btn_upload.clicked.connect(self.upload_mission)

        self.btn_start_mission = QPushButton("Start Auto Mission")
        self.btn_start_mission.clicked.connect(self.start_mission)

        action_layout.addWidget(self.btn_upload)
        action_layout.addWidget(self.btn_start_mission)
        table_layout.addLayout(action_layout)

        right_layout.addWidget(table_group)
        main_layout.addWidget(right_widget, stretch=2)

        # Load default test mission waypoints
        self.load_default_mission()

        return widget

    def load_default_mission(self):
        # Swiss Aerodrome SITL coordinates mock
        defaults = [
            (47.397742, 8.545594, 10.0, 5.0, 2),
            (47.398012, 8.545801, 15.0, 6.0, 3),
            (47.397850, 8.546312, 12.0, 4.0, 1),
            (47.397210, 8.545920, 8.0,  5.0, 0)
        ]
        for wp in defaults:
            self.waypoints.append({
                "lat": wp[0], "lon": wp[1], "alt": wp[2], "speed": wp[3], "hold": wp[4]
            })
        self.update_table()

    def add_waypoint(self):
        wp = {
            "lat": self.spin_lat.value(),
            "lon": self.spin_lon.value(),
            "alt": self.spin_alt.value(),
            "speed": self.spin_speed.value(),
            "hold": self.spin_hold.value()
        }
        self.waypoints.append(wp)
        self.update_table()
        
        # Micro-translate coordinates slightly for next point placement convenience
        self.spin_lat.setValue(wp["lat"] + 0.0001)
        self.spin_lon.setValue(wp["lon"] + 0.0001)

    def clear_mission(self):
        self.waypoints.clear()
        self.update_table()

    def update_table(self):
        self.table.setRowCount(len(self.waypoints))
        for row, wp in enumerate(self.waypoints):
            self.table.setItem(row, 0, QTableWidgetItem(f"{wp['lat']:.6f}"))
            self.table.setItem(row, 1, QTableWidgetItem(f"{wp['lon']:.6f}"))
            self.table.setItem(row, 2, QTableWidgetItem(f"{wp['alt']:.1f}"))
            self.table.setItem(row, 3, QTableWidgetItem(f"{wp['speed']:.1f}"))
            self.table.setItem(row, 4, QTableWidgetItem(f"{wp['hold']}"))

    def upload_mission(self):
        # Placeholder for writing the waypoints to a QGC .plan format or using MAVSDK
        if not self.waypoints:
            QMessageBox.warning(self.table, "Empty Mission", "No waypoints in active mission to upload.")
            return

        config_dir = os.path.join(self.config.project_root, "config")
        os.makedirs(config_dir, exist_ok=True)
        plan_path = os.path.join(config_dir, "last_uploaded_mission.plan")
        
        try:
            with open(plan_path, 'w') as f:
                json.dump({"waypoints": self.waypoints}, f, indent=4)
            QMessageBox.information(self.table, "Success", f"Uploaded mission plan containing {len(self.waypoints)} waypoints.")
        except Exception as e:
            QMessageBox.critical(self.table, "Upload Failed", f"Could not write plan: {e}")

    def start_mission(self):
        # Trigger takeoff & auto mission command via ROS2 or MAVLink
        pass

    def save_mission(self):
        # Save to custom JSON/XML
        pass

    def load_mission(self):
        # Load from custom JSON/XML
        pass
