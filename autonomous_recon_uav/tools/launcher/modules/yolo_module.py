import os
import time
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QSlider, QComboBox, QCheckBox, 
                             QGroupBox, QFormLayout, QListWidget, QGridLayout)
from PyQt6.QtCore import Qt, QTimer
from .base_module import BaseLauncherModule

class YOLOModule(BaseLauncherModule):
    def __init__(self, config):
        super().__init__(config)
        self.yolo_timer = QTimer()
        self.yolo_timer.timeout.connect(self.simulate_detections)
        self.classes = ["Person", "Car", "Bicycle", "UAV", "Backpack"]
        self.active_classes = set(self.classes)

    def get_id(self) -> str:
        return "yolo"

    def get_name(self) -> str:
        return "YOLO Detection"

    def get_description(self) -> str:
        """Configure object tracking models."""
        return "Enable real-time YOLO object detection and classification on camera streams."

    def create_widget(self, parent_widget) -> QWidget:
        widget = QWidget(parent_widget)
        main_layout = QHBoxLayout(widget)
        main_layout.setContentsMargins(10, 10, 10, 10)

        # Left Column - Settings & Options
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)

        # Model Config
        model_group = QGroupBox("Model Architecture")
        form_layout = QFormLayout(model_group)

        self.model_combo = QComboBox()
        self.model_combo.addItems(["YOLOv8n (Fastest - Nano)", "YOLOv8s (Balanced - Small)", "YOLOv8m (Accurate - Medium)", "Custom Model (.pt)..."])
        form_layout.addRow("Inference Engine:", self.model_combo)

        self.device_combo = QComboBox()
        self.device_combo.addItems(["CPU", "CUDA (GPU 0)", "OpenVINO (Intel CPU/GPU)"])
        form_layout.addRow("Hardware Acceleration:", self.device_combo)
        
        left_layout.addWidget(model_group)

        # Slider thresholds
        thresh_group = QGroupBox("Detection Thresholds")
        thresh_form = QFormLayout(thresh_group)

        # Conf Threshold
        self.conf_slider = QSlider(Qt.Orientation.Horizontal)
        self.conf_slider.setRange(10, 95)
        self.conf_slider.setValue(50)
        self.conf_label = QLabel("0.50")
        self.conf_slider.valueChanged.connect(self.on_conf_changed)
        
        conf_layout = QHBoxLayout()
        conf_layout.addWidget(self.conf_slider)
        conf_layout.addWidget(self.conf_label)
        thresh_form.addRow("Confidence Min:", conf_layout)

        # NMS IoU Threshold
        self.iou_slider = QSlider(Qt.Orientation.Horizontal)
        self.iou_slider.setRange(10, 95)
        self.iou_slider.setValue(45)
        self.iou_label = QLabel("0.45")
        self.iou_slider.valueChanged.connect(self.on_iou_changed)
        
        iou_layout = QHBoxLayout()
        iou_layout.addWidget(self.iou_slider)
        iou_layout.addWidget(self.iou_label)
        thresh_form.addRow("IoU Overlap NMS:", iou_layout)

        left_layout.addWidget(thresh_group)

        # Class filters
        class_group = QGroupBox("Target Classes Filter")
        class_layout = QGridLayout(class_group)
        self.checkboxes = []
        for idx, cls in enumerate(self.classes):
            cb = QCheckBox(cls)
            cb.setChecked(True)
            cb.stateChanged.connect(self.on_class_toggle)
            class_layout.addWidget(cb, idx // 2, idx % 2)
            self.checkboxes.append(cb)

        left_layout.addWidget(class_group)

        # Control Node buttons
        ctrl_group = QGroupBox("YOLO Node Control")
        ctrl_layout = QVBoxLayout(ctrl_group)
        self.btn_toggle = QPushButton("Start YOLO Inference")
        self.btn_toggle.setObjectName("primaryButton")
        self.btn_toggle.clicked.connect(self.toggle_yolo)
        ctrl_layout.addWidget(self.btn_toggle)
        left_layout.addWidget(ctrl_group)

        left_layout.addStretch()
        main_layout.addWidget(left_widget, stretch=1)

        # Right Column - Inference Log & Diagnostics
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)

        diag_group = QGroupBox("Real-time Inference Diagnostics")
        diag_layout = QVBoxLayout(diag_group)
        
        stats_layout = QHBoxLayout()
        self.fps_label = QLabel("FPS: 0.0")
        self.detect_label = QLabel("Active Targets: 0")
        stats_layout.addWidget(self.fps_label)
        stats_layout.addWidget(self.detect_label)
        diag_layout.addLayout(stats_layout)

        self.log_list = QListWidget()
        self.log_list.setObjectName("terminalConsole")
        self.log_list.setSelectionMode(QListWidget.SelectionMode.NoSelection)
        diag_layout.addWidget(self.log_list)

        right_layout.addWidget(diag_group)
        main_layout.addWidget(right_widget, stretch=2)

        return widget

    def on_conf_changed(self, value):
        self.conf_label.setText(f"{value / 100.0:.2f}")

    def on_iou_changed(self, value):
        self.iou_label.setText(f"{value / 100.0:.2f}")

    def on_class_toggle(self):
        self.active_classes = {cb.text() for cb in self.checkboxes if cb.isChecked()}

    def toggle_yolo(self):
        if self.yolo_timer.isActive():
            self.yolo_timer.stop()
            self.btn_toggle.setText("Start YOLO Inference")
            self.fps_label.setText("FPS: 0.0")
            self.detect_label.setText("Active Targets: 0")
            self.log_list.addItem(f"[{time.strftime('%H:%M:%S')}] YOLO Inference Stopped.")
            self.is_active = False
        else:
            self.yolo_timer.start(1000)  # Add mock log entry every 1 second
            self.btn_toggle.setText("Stop YOLO Inference")
            self.btn_toggle.setObjectName("dangerButton")
            # Style update trigger
            self.btn_toggle.setStyleSheet("")
            fps_val = 22.4 if "cpu" in self.device_combo.currentText().lower() else 74.8
            self.fps_label.setText(f"FPS: {fps_val:.1f}")
            self.log_list.addItem(f"[{time.strftime('%H:%M:%S')}] Loading weights...")
            self.log_list.addItem(f"[{time.strftime('%H:%M:%S')}] Inference running on {self.device_combo.currentText()}.")
            self.is_active = True

    def simulate_detections(self):
        if not self.active_classes:
            return
        
        # Pick a random class and generate mock detection
        cls = random_choice(list(self.active_classes))
        conf = random_range(int(self.conf_slider.value()), 99) / 100.0
        x = int(random_range(100, 540))
        y = int(random_range(80, 400))
        w = int(random_range(30, 150))
        h = int(random_range(40, 200))
        
        timestamp = time.strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] Detected: {cls} (conf: {conf:.2f}) at [{x},{y},{w},{h}]"
        self.log_list.addItem(log_entry)
        self.log_list.scrollToBottom()
        self.detect_label.setText(f"Active Targets: {random_range(1, 4)}")

        # Keep log size within bounds
        if self.log_list.count() > 100:
            self.log_list.takeItem(0)

    def on_simulation_stopped(self, process_manager):
        if self.yolo_timer.isActive():
            self.toggle_yolo()

    def on_cleanup(self):
        self.yolo_timer.stop()

def random_choice(lst):
    import random
    return random.choice(lst)

def random_range(a, b):
    import random
    return random.randint(a, b)
