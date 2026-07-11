from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QFrame
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPainter, QBrush, QPen

class LEDIndicator(QWidget):
    """
    A small LED dot that changes color based on component state.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(14, 14)
        self.color = QColor(100, 116, 139) # Default gray

    def set_state(self, state):
        state = state.lower()
        if state in ["ready", "running", "connected"]:
            self.color = QColor(0, 230, 118) # Neon Green
        elif state in ["compiling", "starting"]:
            self.color = QColor(255, 214, 0) # Amber Gold
        elif state in ["booting"]:
            self.color = QColor(0, 210, 255) # Electric Blue
        elif state in ["error"]:
            self.color = QColor(255, 23, 68) # Red
        else:
            self.color = QColor(100, 116, 139) # Gray (Offline)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Draw soft glow
        glow_color = QColor(self.color.red(), self.color.green(), self.color.blue(), 50)
        painter.setBrush(QBrush(glow_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(0, 0, 14, 14)
        
        # Draw solid inner dot
        painter.setBrush(QBrush(self.color))
        painter.drawEllipse(3, 3, 8, 8)


class StatusCard(QFrame):
    """
    A styled card presenting the name, LED, and textual status of a component.
    """
    def __init__(self, name, parent=None):
        super().__init__(parent)
        self.setObjectName("statusCard")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 12, 15, 12)

        # Labels
        label_layout = QVBoxLayout()
        self.name_label = QLabel(name)
        self.name_label.setStyleSheet("font-weight: bold; font-size: 14px; color: #f8fafc;")
        
        self.status_label = QLabel("Offline")
        self.status_label.setStyleSheet("color: #94a3b8; font-size: 12px;")
        
        label_layout.addWidget(self.name_label)
        label_layout.addWidget(self.status_label)
        layout.addLayout(label_layout)
        
        layout.addStretch()

        # LED
        self.led = LEDIndicator()
        layout.addWidget(self.led, alignment=Qt.AlignmentFlag.AlignVCenter)

    def update_status(self, status):
        self.status_label.setText(status)
        self.led.set_state(status)
        
        # Style status text color dynamically
        status_lower = status.lower()
        if status_lower in ["ready", "running", "connected"]:
            self.status_label.setStyleSheet("color: #00e676; font-weight: bold; font-size: 12px;")
        elif status_lower in ["compiling", "starting"]:
            self.status_label.setStyleSheet("color: #ffd600; font-weight: bold; font-size: 12px;")
        elif status_lower in ["booting"]:
            self.status_label.setStyleSheet("color: #00d2ff; font-weight: bold; font-size: 12px;")
        elif status_lower in ["error"]:
            self.status_label.setStyleSheet("color: #ff1744; font-weight: bold; font-size: 12px;")
        else:
            self.status_label.setStyleSheet("color: #94a3b8; font-size: 12px;")


class StatusPanel(QWidget):
    """
    A grid panel containing StatusCards for all system components.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        self.px4_card = StatusCard("PX4 SITL")
        self.gz_card = StatusCard("Gazebo Sim")
        self.qgc_card = StatusCard("QGroundControl")
        self.ros_card = StatusCard("ROS 2 Bridge")

        layout.addWidget(self.px4_card)
        layout.addWidget(self.gz_card)
        layout.addWidget(self.qgc_card)
        layout.addWidget(self.ros_card)
