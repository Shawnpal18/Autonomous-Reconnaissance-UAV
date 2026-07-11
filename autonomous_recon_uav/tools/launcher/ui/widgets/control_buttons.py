from PyQt6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QCheckBox, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt, pyqtSignal

class ControlButtons(QWidget):
    """
    Control panel widget housing the Launch and Stop buttons,
    with options to selectively launch components.
    """
    launch_requested = pyqtSignal(bool, bool)  # launch_px4, launch_qgc
    stop_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Checkboxes for configuration
        checkbox_layout = QHBoxLayout()
        self.chk_px4 = QCheckBox("Launch PX4 SITL & Gazebo")
        self.chk_px4.setChecked(True)
        self.chk_qgc = QCheckBox("Launch QGroundControl")
        self.chk_qgc.setChecked(True)
        
        checkbox_layout.addWidget(self.chk_px4)
        checkbox_layout.addWidget(self.chk_qgc)
        checkbox_layout.addStretch()
        main_layout.addLayout(checkbox_layout)

        # Buttons layout
        btn_layout = QHBoxLayout()
        
        self.btn_launch = QPushButton("Launch Simulation Suite")
        self.btn_launch.setObjectName("primaryButton")
        self.btn_launch.setFixedHeight(45)
        self.btn_launch.clicked.connect(self.on_launch_clicked)
        
        self.btn_stop = QPushButton("STOP SIMULATION")
        self.btn_stop.setObjectName("dangerButton")
        self.btn_stop.setFixedHeight(45)
        self.btn_stop.setEnabled(False)
        self.btn_stop.clicked.connect(self.on_stop_clicked)
        
        btn_layout.addWidget(self.btn_launch, stretch=3)
        btn_layout.addWidget(self.btn_stop, stretch=2)
        main_layout.addLayout(btn_layout)

    def on_launch_clicked(self):
        launch_px4 = self.chk_px4.isChecked()
        launch_qgc = self.chk_qgc.isChecked()
        if not launch_px4 and not launch_qgc:
            return # Nothing to do
            
        self.btn_launch.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.launch_requested.emit(launch_px4, launch_qgc)

    def on_stop_clicked(self):
        self.btn_launch.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.stop_requested.emit()

    def reset_ui_state(self):
        self.btn_launch.setEnabled(True)
        self.btn_stop.setEnabled(False)
