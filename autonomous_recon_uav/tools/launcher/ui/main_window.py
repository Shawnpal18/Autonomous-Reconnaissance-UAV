import os
from PyQt6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, 
                             QPushButton, QLabel, QStackedWidget, QFrame, 
                             QFormLayout, QLineEdit, QFileDialog, QMessageBox, 
                             QButtonGroup, QGroupBox)
from PyQt6.QtCore import Qt, pyqtSlot
from PyQt6.QtGui import QIcon

from config import LauncherConfig
from core.process_manager import ProcessManager
from core.worker import PX4MonitorWorker, QGCMonitorWorker
from ui.widgets.status_panel import StatusPanel
from ui.widgets.terminal_console import TerminalConsole
from ui.widgets.control_buttons import ControlButtons
import modules

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PX4 Recon F450 Simulation Launcher")
        self.resize(1100, 700)

        # Initialize configurations & processes
        self.config = LauncherConfig()
        self.pm = ProcessManager(self.config)
        
        # Thread handles
        self.px4_worker = None
        self.qgc_worker = None

        # Load stylesheet
        self.load_stylesheet()

        # Load modules
        self.loaded_modules = modules.get_modules(self.config)

        # Build UI
        self.setup_ui()

    def load_stylesheet(self):
        qss_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "styles.qss")
        if os.path.exists(qss_path):
            with open(qss_path, "r") as f:
                self.setStyleSheet(f.read())

    def setup_ui(self):
        # Main central widget
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)
        
        layout = QHBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # 1. Left Sidebar
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(10, 20, 10, 20)
        sidebar_layout.setSpacing(8)

        # Sidebar Title / Brand
        brand_label = QLabel("PX4 RECON F450")
        brand_label.setStyleSheet("font-weight: 900; font-size: 16px; color: #00d2ff; padding: 10px;")
        sidebar_layout.addWidget(brand_label)
        
        sub_brand = QLabel("UAV Control Desk")
        sub_brand.setStyleSheet("font-size: 11px; color: #64748b; padding-left: 10px; margin-top: -12px; margin-bottom: 20px;")
        sidebar_layout.addWidget(sub_brand)

        # Button Group for Navigation
        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)

        # Dashboard Nav Button
        self.btn_dash = QPushButton("Dashboard")
        self.btn_dash.setCheckable(True)
        self.btn_dash.setChecked(True)
        self.nav_group.addButton(self.btn_dash, 0)
        sidebar_layout.addWidget(self.btn_dash)

        # Separator
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("background-color: #1e293b; margin: 10px 0px;")
        sidebar_layout.addWidget(line)

        # Extensions header
        ext_label = QLabel("LAUNCHER MODULES")
        ext_label.setStyleSheet("font-size: 10px; font-weight: bold; color: #64748b; padding-left: 10px; margin-bottom: 5px;")
        sidebar_layout.addWidget(ext_label)

        # Load Dynamic Modules Buttons
        self.module_buttons = []
        for idx, mod in enumerate(self.loaded_modules):
            btn = QPushButton(mod.get_name())
            btn.setCheckable(True)
            self.nav_group.addButton(btn, idx + 1)
            sidebar_layout.addWidget(btn)
            self.module_buttons.append(btn)

        # Separator
        line2 = QFrame()
        line2.setFrameShape(QFrame.Shape.HLine)
        line2.setStyleSheet("background-color: #1e293b; margin: 10px 0px;")
        sidebar_layout.addWidget(line2)

        # Settings Button
        self.btn_settings = QPushButton("Configuration")
        self.btn_settings.setCheckable(True)
        self.nav_group.addButton(self.btn_settings, len(self.loaded_modules) + 1)
        sidebar_layout.addWidget(self.btn_settings)

        sidebar_layout.addStretch()

        # Footer version label
        version_label = QLabel("System Suite v1.0.0")
        version_label.setStyleSheet("font-size: 10px; color: #475569; padding-left: 10px;")
        sidebar_layout.addWidget(version_label)

        layout.addWidget(sidebar)

        # 2. Main Stacked Widget Area
        self.stacked_widget = QStackedWidget()
        layout.addWidget(self.stacked_widget)

        # --- Stack Page 0: Dashboard ---
        dash_page = QWidget()
        dash_layout = QVBoxLayout(dash_page)
        dash_layout.setContentsMargins(20, 20, 20, 20)
        dash_layout.setSpacing(15)

        dash_title = QLabel("Dashboard Control Center")
        dash_title.setStyleSheet("font-size: 20px; font-weight: bold; color: #f8fafc;")
        dash_layout.addWidget(dash_title)

        # Status Cards Panel
        self.status_panel = StatusPanel()
        dash_layout.addWidget(self.status_panel)

        # Action Buttons
        self.control_buttons = ControlButtons()
        self.control_buttons.launch_requested.connect(self.on_launch_suite)
        self.control_buttons.stop_requested.connect(self.on_stop_suite)
        dash_layout.addWidget(self.control_buttons)

        # Live Console Output
        self.console = TerminalConsole()
        dash_layout.addWidget(self.console, stretch=1)

        self.stacked_widget.addWidget(dash_page)

        # --- Stack Pages for Modules ---
        for mod in self.loaded_modules:
            mod_widget = mod.create_widget(self.stacked_widget)
            self.stacked_widget.addWidget(mod_widget)

        # --- Stack Page Settings ---
        settings_page = QWidget()
        settings_layout = QVBoxLayout(settings_page)
        settings_layout.setContentsMargins(20, 20, 20, 20)
        settings_layout.setSpacing(15)

        settings_title = QLabel("Configuration Settings")
        settings_title.setStyleSheet("font-size: 20px; font-weight: bold; color: #f8fafc;")
        settings_layout.addWidget(settings_title)

        form_group = QGroupBox("Directory & Path Mappings")
        form_layout = QFormLayout(form_group)

        # Project Root Config
        self.txt_proj_root = QLineEdit(self.config.project_root)
        btn_browse_proj = QPushButton("Browse...")
        btn_browse_proj.clicked.connect(self.browse_project_root)
        proj_h_layout = QHBoxLayout()
        proj_h_layout.addWidget(self.txt_proj_root)
        proj_h_layout.addWidget(btn_browse_proj)
        form_layout.addRow("Project Root:", proj_h_layout)

        # PX4 Autopilot Config
        self.txt_px4_dir = QLineEdit(self.config.px4_dir)
        btn_browse_px4 = QPushButton("Browse...")
        btn_browse_px4.clicked.connect(self.browse_px4_dir)
        px4_h_layout = QHBoxLayout()
        px4_h_layout.addWidget(self.txt_px4_dir)
        px4_h_layout.addWidget(btn_browse_px4)
        form_layout.addRow("PX4 Autopilot Dir:", px4_h_layout)

        # QGroundControl Config
        self.txt_qgc_path = QLineEdit(self.config.qgc_path)
        btn_browse_qgc = QPushButton("Browse...")
        btn_browse_qgc.clicked.connect(self.browse_qgc_path)
        qgc_h_layout = QHBoxLayout()
        qgc_h_layout.addWidget(self.txt_qgc_path)
        qgc_h_layout.addWidget(btn_browse_qgc)
        form_layout.addRow("QGroundControl AppImage:", qgc_h_layout)

        settings_layout.addWidget(form_group)

        btn_save_config = QPushButton("Save & Reload Settings")
        btn_save_config.setObjectName("primaryButton")
        btn_save_config.clicked.connect(self.save_settings)
        settings_layout.addWidget(btn_save_config)

        settings_layout.addStretch()
        self.stacked_widget.addWidget(settings_page)

        # Connect Sidebar button switching
        self.nav_group.idClicked.connect(self.switch_page)

    def switch_page(self, button_id):
        self.stacked_widget.setCurrentIndex(button_id)

    # --- Configuration browse helper methods ---
    def browse_project_root(self):
        dir_path = QFileDialog.getExistingDirectory(self, "Select Project Root Folder", self.txt_proj_root.text())
        if dir_path:
            self.txt_proj_root.setText(dir_path)

    def browse_px4_dir(self):
        dir_path = QFileDialog.getExistingDirectory(self, "Select PX4 Autopilot Source Folder", self.txt_px4_dir.text())
        if dir_path:
            self.txt_px4_dir.setText(dir_path)

    def browse_qgc_path(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select QGroundControl AppImage", self.txt_qgc_path.text(), "AppImage Files (*.AppImage);;All Files (*)")
        if file_path:
            self.txt_qgc_path.setText(file_path)

    def save_settings(self):
        self.config.project_root = self.txt_proj_root.text().strip()
        self.config.px4_dir = self.txt_px4_dir.text().strip()
        self.config.qgc_path = self.txt_qgc_path.text().strip()
        self.config.save()
        self.console.append_log("[Config] Settings saved and written to JSON file.")
        QMessageBox.information(self, "Success", "Configuration settings saved successfully!")

    # --- Launching Suite handler ---
    def on_launch_suite(self, launch_px4, launch_qgc):
        self.console.append_log("[Launcher] Spawning selected simulation targets...")

        # 1. PX4 & Gazebo Launch
        if launch_px4:
            if self.px4_worker and self.px4_worker.isRunning():
                self.console.append_log("[Launcher] PX4 already starting/running.")
            else:
                self.px4_worker = PX4MonitorWorker(self.pm)
                self.px4_worker.log_received.connect(self.console.append_log)
                self.px4_worker.status_changed.connect(self.on_component_status_changed)
                self.px4_worker.finished.connect(self.on_px4_worker_finished)
                self.px4_worker.start()

        # 2. QGroundControl Launch
        if launch_qgc:
            if self.qgc_worker and self.qgc_worker.isRunning():
                self.console.append_log("[Launcher] QGroundControl already starting/running.")
            else:
                self.qgc_worker = QGCMonitorWorker(self.pm)
                self.qgc_worker.log_received.connect(self.console.append_log)
                self.qgc_worker.status_changed.connect(self.status_panel.qgc_card.update_status)
                self.qgc_worker.finished.connect(self.on_qgc_worker_finished)
                self.qgc_worker.start()

        # Notify loaded modules simulation started
        for mod in self.loaded_modules:
            mod.on_simulation_started(self.pm)

    # --- Stopping Suite handler ---
    def on_stop_suite(self):
        self.console.append_log("[Launcher] Initiating clean shutdown request...")
        
        # Stop workers if running
        if self.px4_worker:
            self.px4_worker.stop()
        if self.qgc_worker:
            self.qgc_worker.stop()

        # Terminate processes
        self.pm.stop_all(self.console.append_log)

        # Wait for threads to clean up
        if self.px4_worker:
            self.px4_worker.wait()
            self.px4_worker = None
        if self.qgc_worker:
            self.qgc_worker.wait()
            self.qgc_worker = None

        # Force status update
        self.status_panel.px4_card.update_status("Offline")
        self.status_panel.gz_card.update_status("Offline")
        self.status_panel.qgc_card.update_status("Offline")

        # Notify loaded modules simulation stopped
        for mod in self.loaded_modules:
            mod.on_simulation_stopped(self.pm)

        self.control_buttons.reset_ui_state()

    @pyqtSlot(str, str)
    def on_component_status_changed(self, component, status):
        if component == "px4":
            self.status_panel.px4_card.update_status(status)
        elif component == "gazebo":
            self.status_panel.gz_card.update_status(status)

    def on_px4_worker_finished(self):
        self.console.append_log("[Launcher] PX4 simulation run thread ended.")
        # If both workers are done, reset UI
        if (not self.px4_worker or not self.px4_worker.isRunning()) and \
           (not self.qgc_worker or not self.qgc_worker.isRunning()):
            self.control_buttons.reset_ui_state()

    def on_qgc_worker_finished(self):
        self.console.append_log("[Launcher] QGroundControl launch thread ended.")
        if (not self.px4_worker or not self.px4_worker.isRunning()) and \
           (not self.qgc_worker or not self.qgc_worker.isRunning()):
            self.control_buttons.reset_ui_state()

    def closeEvent(self, event):
        # Trigger cleanup
        self.on_stop_suite()
        for mod in self.loaded_modules:
            mod.on_cleanup()
        event.accept()
