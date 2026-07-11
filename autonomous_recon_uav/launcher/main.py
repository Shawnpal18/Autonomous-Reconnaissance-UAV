import sys, os, time, html
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QTextEdit, QPushButton, QFrame)
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal
from PyQt6.QtGui import QColor, QPainter, QBrush

# Inject launcher/ directory to python PATH for relative imports
LAUNCHER_DIR = os.path.dirname(os.path.abspath(__file__))
if LAUNCHER_DIR not in sys.path:
    sys.path.insert(0, LAUNCHER_DIR)

from config import RCSConfig
from logger import RCSLogger
from process_manager import RCSProcessManager
from styles import RCS_STYLESHEET

class StreamReader(QThread):
    """Asynchronous stream reader thread to prevent GUI blocking."""
    line_read = pyqtSignal(str, str)
    def __init__(self, stream, stream_id: str) -> None:
        super().__init__()
        self.stream, self.stream_id, self._running = stream, stream_id, True
    def run(self) -> None:
        try:
            while self._running:
                line = self.stream.readline()
                if not line: break
                self.line_read.emit(line, self.stream_id)
        except Exception as e:
            self.line_read.emit(f"Error reading {self.stream_id}: {e}\n", "stderr")
    def stop(self) -> None:
        self._running = False

class StatusLED(QWidget):
    """Custom painted LED indicator widget."""
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setFixedSize(16, 16)
        self.color = QColor("#ff1744")
    def set_color(self, hex_val: str) -> None:
        self.color = QColor(hex_val)
        self.update()
    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QBrush(QColor(self.color.red(), self.color.green(), self.color.blue(), 60)))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(0, 0, 16, 16)
        painter.setBrush(QBrush(self.color))
        painter.drawEllipse(3, 3, 10, 10)

class StatusCard(QFrame):
    """Combines a label, a value text and a status LED."""
    def __init__(self, name: str, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("statusCard")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)
        self.title_label = QLabel(name.upper())
        self.title_label.setObjectName("statusLabel")
        self.value_label = QLabel("OFFLINE")
        self.value_label.setObjectName("statusValue")
        text_layout.addWidget(self.title_label)
        text_layout.addWidget(self.value_label)
        layout.addLayout(text_layout)
        layout.addStretch()
        self.led = StatusLED()
        layout.addWidget(self.led, alignment=Qt.AlignmentFlag.AlignVCenter)
        self.set_state("Red", "OFFLINE")

    def set_state(self, color: str, text: str) -> None:
        self.value_label.setText(text.upper())
        hex_map = {"green": ("#00e676", "color: #00e676; font-weight: bold;"),
                   "yellow": ("#ffd600", "color: #ffd600; font-weight: bold;"),
                   "red": ("#ff1744", "color: #ff1744; font-weight: bold;")}
        cfg = hex_map.get(color.lower(), hex_map["red"])
        self.led.set_color(cfg[0])
        self.value_label.setStyleSheet(cfg[1])

class MainWindow(QMainWindow):
    """Main Application Window housing LEDs, console, and Launch/Stop controls."""
    def __init__(self, config: RCSConfig) -> None:
        super().__init__()
        self.config, self.pm = config, RCSProcessManager(config)
        self.logger, self.readers, self.qgc_launched = RCSLogger.get_logger(), [], False
        self.setWindowTitle("Recon Control Station Launcher")
        self.setMinimumSize(800, 600)
        self.setStyleSheet(RCS_STYLESHEET)
        
        widget = QWidget()
        self.setCentralWidget(widget)
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        
        banner = QVBoxLayout()
        title = QLabel("RECON CONTROL STATION")
        title.setObjectName("bannerTitle")
        subtitle = QLabel("LIGHTWEIGHT SIMULATION LAUNCHER")
        subtitle.setStyleSheet("color: #94a3b8; font-size: 11px;")
        banner.addWidget(title)
        banner.addWidget(subtitle)
        layout.addLayout(banner)
        
        status_lay = QHBoxLayout()
        status_lay.setSpacing(12)
        self.px4_card = StatusCard("PX4")
        self.gz_card = StatusCard("Gazebo")
        self.qgc_card = StatusCard("QGroundControl")
        for card in (self.px4_card, self.gz_card, self.qgc_card): status_lay.addWidget(card)
        layout.addLayout(status_lay)
        
        self.log_display = QTextEdit()
        self.log_display.setReadOnly(True)
        self.log_display.setObjectName("terminalView")
        layout.addWidget(self.log_display)
        
        btn_lay = QHBoxLayout()
        btn_lay.setSpacing(12)
        self.btn_launch = QPushButton("Launch")
        self.btn_launch.setObjectName("launchButton")
        self.btn_launch.setFixedHeight(45)
        self.btn_launch.clicked.connect(self.start_simulation)
        self.btn_stop = QPushButton("Stop")
        self.btn_stop.setObjectName("stopButton")
        self.btn_stop.setFixedHeight(45)
        self.btn_stop.setEnabled(False)
        self.btn_stop.clicked.connect(self.stop_simulation)
        btn_lay.addWidget(self.btn_launch, stretch=3)
        btn_lay.addWidget(self.btn_stop, stretch=2)
        layout.addLayout(btn_lay)
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.check_processes)
        self.timer.start(500)
        self.append_log("System initialized. Click 'Launch' to start.", "system")

    def append_log(self, text: str, stream_type: str = "stdout") -> None:
        if not text: return
        clean = text.rstrip("\r\n")
        timestamp = time.strftime("%H:%M:%S")
        escaped = html.escape(clean)
        cfg = {"stderr": ("#ff1744", "[ERR]", self.logger.error),
               "system": ("#00d2ff", "[SYS]", self.logger.info)}.get(
                   stream_type, ("#00ff66", "[OUT]", self.logger.debug))
        cfg[2](clean)
        self.log_display.append(f'<span style="color:#64748b;">[{timestamp}]</span> '
                                f'<span style="color:{cfg[0]}; font-weight:bold;">{cfg[1]}</span> '
                                f'<span style="color:{cfg[0]};">{escaped}</span>')
        self.log_display.verticalScrollBar().setValue(self.log_display.verticalScrollBar().maximum())

    def start_simulation(self) -> None:
        self.append_log("Launching simulation suite...", "system")
        self.qgc_launched = False
        for card, state in ((self.px4_card, "BOOTING"), (self.gz_card, "BOOTING")):
            card.set_state("Yellow", state)
        self.qgc_card.set_state("Red", "OFFLINE")
        self.btn_launch.setEnabled(False)
        self.btn_stop.setEnabled(True)
        if not self.pm.launch_px4(lambda msg, st="system": self.append_log(msg, st)):
            self.append_log("Failed to launch PX4 Simulation.", "stderr")
            self.stop_simulation()
            return
        for st_id, stream in (("px4_stdout", self.pm.px4_process.stdout), ("px4_stderr", self.pm.px4_process.stderr)):
            reader = StreamReader(stream, st_id)
            reader.line_read.connect(self.handle_stream_line)
            self.readers.append(reader)
            reader.start()

    def handle_stream_line(self, line: str, stream_id: str) -> None:
        self.append_log(line, "stderr" if "stderr" in stream_id else "stdout")
        line_lower = line.lower()
        if any(x in line_lower for x in ["simulator connected", "successfully connected to simulator", "gazebo simulator connected"]):
            self.gz_card.set_state("Green", "CONNECTED")
        if "ready for takeoff!" in line_lower:
            self.px4_card.set_state("Green", "RUNNING")
            if not self.qgc_launched: self.launch_qgroundcontrol()

    def launch_qgroundcontrol(self) -> None:
        self.qgc_launched = True
        self.qgc_card.set_state("Yellow", "STARTING")
        if not self.pm.launch_qgc(lambda msg, st="system": self.append_log(msg, st)):
            self.append_log("Failed to launch QGroundControl.", "stderr")
            self.qgc_card.set_state("Red", "FAILED")
            return
        for st_id, stream in (("qgc_stdout", self.pm.qgc_process.stdout), ("qgc_stderr", self.pm.qgc_process.stderr)):
            reader = StreamReader(stream, st_id)
            reader.line_read.connect(self.handle_stream_line)
            self.readers.append(reader)
            reader.start()
        self.qgc_card.set_state("Green", "RUNNING")

    def stop_simulation(self) -> None:
        self.append_log("Stopping all processes...", "system")
        for r in self.readers: r.stop()
        self.readers.clear()
        self.pm.stop_all(lambda msg, st="system": self.append_log(msg, st))
        for card in (self.px4_card, self.gz_card, self.qgc_card): card.set_state("Red", "OFFLINE")
        self.btn_launch.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.qgc_launched = False

    def check_processes(self) -> None:
        if not self.btn_launch.isEnabled():
            if not self.pm.is_px4_running():
                self.append_log("PX4 process terminated.", "system")
                self.stop_simulation()
            elif self.qgc_launched and not self.pm.is_qgc_running():
                self.qgc_card.set_state("Red", "OFFLINE")

    def closeEvent(self, event) -> None:
        self.stop_simulation()
        event.accept()

def main() -> None:
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
    try: config = RCSConfig()
    except Exception as e:
        print(f"CRITICAL: Config error: {e}"); sys.exit(1)
    logger = RCSLogger.setup_logger(config.project_root)
    logger.info("Initializing RCS Minimal Launcher...")
    app = QApplication(sys.argv)
    app.setApplicationName("Recon Control Station Launcher")
    try:
        window = MainWindow(config)
        window.show()
    except Exception as e:
        logger.critical(f"UI error: {e}", exc_info=True); sys.exit(1)
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
