import math
import random
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QComboBox, QLineEdit, QGroupBox, 
                             QFormLayout, QFrame)
from PyQt6.QtCore import Qt, QTimer, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QFont, QBrush
from .base_module import BaseLauncherModule

class HUDWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.roll = 0.0      # Degrees
        self.pitch = 0.0     # Degrees
        self.yaw = 0.0       # Degrees (Heading)
        self.altitude = 0.0  # Meters
        self.speed = 0.0     # m/s
        self.battery = 100   # %
        self.gps_satellites = 12
        self.status = "DISARMED"
        
        # Simulation states for animation
        self.sim_timer = QTimer(self)
        self.sim_timer.timeout.connect(self.update_simulation)
        self.sim_timer.start(33)  # ~30 FPS

        # Simulated targets for YOLO demonstration
        self.targets = [
            {"label": "person", "x": 0.2, "y": 0.4, "w": 0.08, "h": 0.15, "conf": 0.89, "dx": 0.001, "dy": 0.0},
            {"label": "car", "x": 0.6, "y": 0.7, "w": 0.15, "h": 0.1, "conf": 0.94, "dx": -0.002, "dy": 0.0005}
        ]

    def update_simulation(self):
        # Only simulate movement if HUD is active or simulation is running
        self.yaw = (self.yaw + 0.1) % 360
        # Add slight natural oscillation
        t = time_ms() / 1000.0
        self.roll = 5.0 * math.sin(t)
        self.pitch = 2.0 * math.cos(t * 0.7)
        self.altitude = max(0.0, 15.0 + 3.0 * math.sin(t * 0.2))
        self.speed = max(0.0, 5.0 + 2.0 * math.cos(t * 0.4))
        self.battery = max(0, 98 - int(t * 0.01) % 100)

        # Move YOLO simulated targets
        for tgt in self.targets:
            tgt["x"] += tgt["dx"]
            tgt["y"] += tgt["dy"]
            if tgt["x"] < 0.1 or tgt["x"] > 0.8:
                tgt["dx"] *= -1
            if tgt["y"] < 0.2 or tgt["y"] > 0.8:
                tgt["dy"] *= -1

        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        w = self.width()
        h = self.height()
        cx = w / 2
        cy = h / 2

        # 1. Draw Camera Feed background (Dark green/blue grid matrix to simulate empty thermal/IR cam)
        painter.fillRect(0, 0, w, h, QColor(20, 26, 32))
        
        # Draw background grid lines (green scan lines)
        painter.setPen(QPen(QColor(0, 255, 0, 15), 1))
        grid_size = 40
        for x in range(0, w, grid_size):
            painter.drawLine(x, 0, x, h)
        for y in range(0, h, grid_size):
            painter.drawLine(0, y, w, y)

        # 2. Draw HUD graphics (Bright Electric Green)
        hud_color = QColor(0, 255, 127)
        painter.setPen(QPen(hud_color, 2))
        painter.setFont(QFont("Monospace", 9))

        # --- ARTIFICIAL HORIZON ---
        painter.save()
        painter.translate(cx, cy)
        painter.rotate(-self.roll)
        
        # Pitch line displacement (e.g. 5 pixels per degree)
        pitch_offset = self.pitch * 5
        painter.translate(0, pitch_offset)

        # Horizon Line
        painter.setPen(QPen(hud_color, 2))
        painter.drawLine(-100, 0, 100, 0)
        
        # Pitch scales (10 deg, 20 deg, etc.)
        for deg in [-20, -10, 10, 20]:
            py = -deg * 5
            painter.drawLine(-40, py, 40, py)
            painter.drawText(-65, py + 4, f"{deg}")
            painter.drawText(45, py + 4, f"{deg}")
            
            # Tick marks
            painter.drawLine(-40, py, -40, py + (5 if deg > 0 else -5))
            painter.drawLine(40, py, 40, py + (5 if deg > 0 else -5))

        painter.restore()

        # Fixed Crosshair
        painter.setPen(QPen(QColor(255, 50, 50), 2))
        painter.drawLine(int(cx - 15), int(cy), int(cx - 5), int(cy))
        painter.drawLine(int(cx + 5), int(cy), int(cx + 15), int(cy))
        painter.drawLine(int(cx), int(cy - 15), int(cx), int(cy - 5))
        painter.drawLine(int(cx), int(cy + 5), int(cx), int(cy + 15))

        # --- SPEED LADDER (Left) ---
        painter.setPen(QPen(hud_color, 1.5))
        painter.drawRect(15, int(cy - 80), 45, 160)
        painter.drawText(20, int(cy - 90), "SPD m/s")
        # Draw central indicator
        painter.drawRect(10, int(cy - 10), 10, 20)
        painter.drawText(22, int(cy + 5), f"{self.speed:.1f}")

        # --- ALTITUDE LADDER (Right) ---
        painter.drawRect(w - 60, int(cy - 80), 45, 160)
        painter.drawText(w - 60, int(cy - 90), "ALT m")
        # Draw central indicator
        painter.drawRect(w - 20, int(cy - 10), 10, 20)
        painter.drawText(w - 55, int(cy + 5), f"{self.altitude:.1f}")

        # --- HEADING TAPE (Top) ---
        painter.drawRect(int(cx - 100), 15, 200, 30)
        heading_text = f"HDG: {int(self.yaw):03d}°"
        painter.drawText(int(cx - 35), 33, heading_text)

        # --- TELEMETRY SUMMARY (Bottom) ---
        painter.drawRect(15, h - 45, w - 30, 30)
        summary_text = (
            f"BATT: {self.battery}%  |  "
            f"SATS: {self.gps_satellites}  |  "
            f"ROLL: {self.roll:+.1f}°  |  "
            f"PITCH: {self.pitch:+.1f}°  |  "
            f"STATUS: {self.status}"
        )
        painter.drawText(25, h - 25, summary_text)

        # --- YOLO BOXES OVERLAY ---
        # Draw bounding boxes from targets array
        for target in self.targets:
            tx = int(target["x"] * w)
            ty = int(target["y"] * h)
            tw = int(target["w"] * w)
            th = int(target["h"] * h)
            
            # YOLO tracking box (Bright Yellow/Green)
            painter.setPen(QPen(QColor(255, 215, 0), 1.5, Qt.PenStyle.DashLine))
            painter.drawRect(tx, ty, tw, th)
            
            # Text label
            label_str = f"{target['label']} [{target['conf']:.2f}]"
            painter.setPen(QPen(QColor(255, 215, 0), 1.5))
            painter.drawText(tx, ty - 5, label_str)

            # Draw target corners
            painter.setPen(QPen(QColor(255, 50, 50), 2))
            cs = 8  # Corner size
            painter.drawLine(tx, ty, tx + cs, ty)
            painter.drawLine(tx, ty, tx, ty + cs)
            painter.drawLine(tx + tw, ty, tx + tw - cs, ty)
            painter.drawLine(tx + tw, ty, tx + tw, ty + cs)
            painter.drawLine(tx, ty + th, tx + cs, ty + th)
            painter.drawLine(tx, ty + th, tx, ty + th - cs)
            painter.drawLine(tx + tw, ty + th, tx + tw - cs, ty + th)
            painter.drawLine(tx + tw, ty + th, tx + tw, ty + th - cs)

def time_ms():
    import time
    return int(time.time() * 1000)


class CameraModule(BaseLauncherModule):
    def __init__(self, config):
        super().__init__(config)
        self.hud_widget = None

    def get_id(self) -> str:
        return "camera"

    def get_name(self) -> str:
        return "Camera Viewer"

    def get_description(self) -> str:
        """GStreamer video HUD feed."""
        return "Real-time F450 camera feed display with head-up telemetry overlay."

    def create_widget(self, parent_widget) -> QWidget:
        widget = QWidget(parent_widget)
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(10, 10, 10, 10)

        # Source Selection Panel
        source_group = QGroupBox("Camera Stream Configuration")
        source_layout = QFormLayout(source_group)
        
        self.source_combo = QComboBox()
        self.source_combo.addItems([
            "Simulated Drone Telemetry HUD Feed",
            "GStreamer UDP (udp://127.0.0.1:5600)",
            "ROS2 /camera/image_raw Subscriber",
            "Local Webcam (/dev/video0)"
        ])
        source_layout.addRow("Video Stream Source:", self.source_combo)
        
        self.rtsp_input = QLineEdit("rtsp://127.0.0.1:8554/live")
        source_layout.addRow("Custom RTSP URI:", self.rtsp_input)

        layout.addWidget(source_group)

        # Video Viewer area (Frame wrapper)
        viewer_frame = QFrame()
        viewer_frame.setFrameShape(QFrame.Shape.StyledPanel)
        viewer_layout = QVBoxLayout(viewer_frame)
        viewer_layout.setContentsMargins(2, 2, 2, 2)

        self.hud_widget = HUDWidget()
        viewer_layout.addWidget(self.hud_widget)
        
        layout.addWidget(viewer_frame, stretch=1)

        # Control row
        ctrl_layout = QHBoxLayout()
        self.btn_play = QPushButton("Connect Stream")
        self.btn_play.setObjectName("primaryButton")
        self.btn_play.clicked.connect(self.connect_stream)
        
        self.btn_snapshot = QPushButton("Capture Frame")
        self.btn_snapshot.clicked.connect(self.capture_frame)
        
        ctrl_layout.addWidget(self.btn_play)
        ctrl_layout.addWidget(self.btn_snapshot)
        layout.addLayout(ctrl_layout)

        return widget

    def connect_stream(self):
        # In a real environment, we'd start an OpenCV/GStreamer thread here.
        # Currently, the HUDWidget always runs a simulation view to demonstrate capability.
        source = self.source_combo.currentText()
        if self.hud_widget:
            self.hud_widget.status = "CONNECTED"

    def capture_frame(self):
        # Placeholder for grabbing frame and saving to assets/captures
        pass

    def on_simulation_started(self, process_manager):
        if self.hud_widget:
            self.hud_widget.status = "STANDBY"

    def on_simulation_stopped(self, process_manager):
        if self.hud_widget:
            self.hud_widget.status = "DISARMED"
            self.hud_widget.speed = 0
            self.hud_widget.altitude = 0
