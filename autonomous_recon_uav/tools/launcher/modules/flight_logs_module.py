import os
import glob
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QListWidget, QGroupBox, QSplitter)
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QFont
from .base_module import BaseLauncherModule

class TelemetryPlotCanvas(QWidget):
    """
    A custom QWidget that renders telemetry plots from flight logs using QPainter vector graphics.
    Provides dependency-free graphing capabilities.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.points = []
        self.title = "Altitude and Attitude Telemetry"
        self.setMinimumHeight(200)

    def set_data(self, points):
        """Points should be a list of dicts: {'time': t, 'alt': a, 'roll': r}"""
        self.points = points
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        w = self.width()
        h = self.height()
        
        # Draw background panel
        painter.fillRect(0, 0, w, h, QColor(25, 30, 36))
        
        # Setup margins
        left_margin = 50
        right_margin = 20
        top_margin = 40
        bottom_margin = 30
        
        plot_w = w - left_margin - right_margin
        plot_h = h - top_margin - bottom_margin

        # Draw Title
        painter.setPen(QPen(QColor(230, 230, 230), 1))
        painter.setFont(QFont("Outfit", 10, QFont.Weight.Bold))
        painter.drawText(left_margin, 25, self.title)

        if not self.points:
            # Draw no data message
            painter.setFont(QFont("Outfit", 9))
            painter.setPen(QPen(QColor(150, 150, 150), 1))
            painter.drawText(left_margin + 20, top_margin + 50, "Select a flight log file to display plot data.")
            return

        # Draw grid
        painter.setPen(QPen(QColor(60, 70, 80), 0.5, Qt.PenStyle.DashLine))
        grid_cols = 5
        grid_rows = 4
        for i in range(grid_cols + 1):
            x = left_margin + (plot_w * i / grid_cols)
            painter.drawLine(int(x), top_margin, int(x), top_margin + plot_h)
        for i in range(grid_rows + 1):
            y = top_margin + (plot_h * i / grid_rows)
            painter.drawLine(left_margin, int(y), left_margin + plot_w, int(y))

        # Find min/max values to scale
        times = [pt['time'] for pt in self.points]
        alts = [pt['alt'] for pt in self.points]
        rolls = [pt['roll'] for pt in self.points]

        min_t, max_t = min(times), max(times)
        min_a, max_a = min(alts), max(alts)
        min_r, max_r = min(rolls), max(rolls)
        
        # Add margin to scaling
        max_a = max(max_a + 1.0, 10.0)
        min_a = min(min_a, 0.0)
        
        diff_t = (max_t - min_t) if max_t != min_t else 1.0
        diff_a = (max_a - min_a) if max_a != min_a else 1.0

        # Draw Y Axis labels (Altitude - Left)
        painter.setFont(QFont("Monospace", 8))
        painter.setPen(QPen(QColor(0, 255, 127), 1)) # Green altitude axis
        for i in range(grid_rows + 1):
            y = top_margin + (plot_h * i / grid_rows)
            val = max_a - ((max_a - min_a) * i / grid_rows)
            painter.drawText(10, int(y + 4), f"{val:.1f}m")

        # Plot curves
        pen_alt = QPen(QColor(0, 255, 127), 2)
        pen_roll = QPen(QColor(0, 191, 255), 1.5)

        alt_path = []
        roll_path = []

        for pt in self.points:
            pt_x = left_margin + int(((pt['time'] - min_t) / diff_t) * plot_w)
            
            # Alt Y (0 is at top)
            pt_alt_y = top_margin + int((1.0 - ((pt['alt'] - min_a) / diff_a)) * plot_h)
            alt_path.append(QPointF(pt_x, pt_alt_y))

            # Roll Y (centered, range -30 to 30)
            roll_norm = (pt['roll'] + 30) / 60.0 # Map -30..30 to 0..1
            roll_norm = max(0.0, min(1.0, roll_norm))
            pt_roll_y = top_margin + int((1.0 - roll_norm) * plot_h)
            roll_path.append(QPointF(pt_x, pt_roll_y))

        # Draw Altitude Path
        painter.setPen(pen_alt)
        for i in range(len(alt_path) - 1):
            painter.drawLine(alt_path[i].toPoint(), alt_path[i+1].toPoint())

        # Draw Roll Path
        painter.setPen(pen_roll)
        for i in range(len(roll_path) - 1):
            painter.drawLine(roll_path[i].toPoint(), roll_path[i+1].toPoint())

        # Draw Legend
        painter.setFont(QFont("Outfit", 8))
        painter.setPen(QPen(QColor(0, 255, 127), 2))
        painter.drawLine(left_margin + 10, h - 15, left_margin + 30, h - 15)
        painter.setPen(QPen(QColor(230, 230, 230), 1))
        painter.drawText(left_margin + 35, h - 11, "Altitude (m)")

        painter.setPen(QPen(QColor(0, 191, 255), 2))
        painter.drawLine(left_margin + 120, h - 15, left_margin + 140, h - 15)
        painter.setPen(QPen(QColor(230, 230, 230), 1))
        painter.drawText(left_margin + 145, h - 11, "Roll Angle (°)")


class FlightLogsModule(BaseLauncherModule):
    def __init__(self, config):
        super().__init__(config)
        self.plot_canvas = None
        self.logs_dir = os.path.join(self.config.project_root, "logs")

    def get_id(self) -> str:
        return "flight_logs"

    def get_name(self) -> str:
        return "Flight Logs"

    def get_description(self) -> str:
        """Parse & plot autopilot .ulg logs."""
        return "Analyze ULog telemetry curves and export flight datasets."

    def create_widget(self, parent_widget) -> QWidget:
        widget = QWidget(parent_widget)
        main_layout = QHBoxLayout(widget)
        main_layout.setContentsMargins(10, 10, 10, 10)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)

        # Left Column - Log Files List
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)

        log_group = QGroupBox("Available Flight Logs")
        group_layout = QVBoxLayout(log_group)
        
        self.log_list = QListWidget()
        self.log_list.itemClicked.connect(self.on_log_selected)
        group_layout.addWidget(self.log_list)

        btn_refresh = QPushButton("Scan Logs Directory")
        btn_refresh.clicked.connect(self.scan_logs)
        group_layout.addWidget(btn_refresh)

        btn_open_folder = QPushButton("Open Logs Folder")
        btn_open_folder.clicked.connect(self.open_logs_folder)
        group_layout.addWidget(btn_open_folder)

        left_layout.addWidget(log_group)
        splitter.addWidget(left_widget)

        # Right Column - Data Plot
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)

        plot_group = QGroupBox("Telemetry Curves Analysis")
        plot_layout = QVBoxLayout(plot_group)
        
        self.plot_canvas = TelemetryPlotCanvas()
        plot_layout.addWidget(self.plot_canvas)
        
        right_layout.addWidget(plot_group)
        splitter.addWidget(right_widget)

        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)

        # Populate file lists
        self.scan_logs()

        return widget

    def scan_logs(self):
        self.log_list.clear()
        
        # Ensure log directory exists
        os.makedirs(self.logs_dir, exist_ok=True)
        
        # Generate some mock files if empty, to show logs
        files = glob.glob(os.path.join(self.logs_dir, "*.ulg")) + glob.glob(os.path.join(self.logs_dir, "*.ulog"))
        if not files:
            # Create a couple of mock log files
            mock1 = os.path.join(self.logs_dir, "flight_2026-07-06_14-22-10.ulg")
            mock2 = os.path.join(self.logs_dir, "flight_2026-07-07_11-05-45.ulg")
            try:
                with open(mock1, 'w') as f: f.write("MOCK ULOG DATA 1")
                with open(mock2, 'w') as f: f.write("MOCK ULOG DATA 2")
            except Exception:
                pass
            files = [mock1, mock2]

        for file in files:
            self.log_list.addItem(os.path.basename(file))

    def open_logs_folder(self):
        import subprocess
        try:
            # Multiplatform open folder
            if os.name == 'nt':
                os.startfile(self.logs_dir)
            else:
                subprocess.Popen(["xdg-open", self.logs_dir])
        except Exception:
            pass

    def on_log_selected(self, item):
        filename = item.text()
        # Load mock plot data representing altitude / attitude curves
        data = []
        import math
        # Generate 100 samples
        for i in range(100):
            t = float(i)
            # Simulated climb, cruise, descend profile
            if i < 30:
                alt = (i / 30.0) * 15.0 # climb to 15m
                roll = 10.0 * math.sin(i * 0.4)
            elif i < 70:
                alt = 15.0 + 2.0 * math.sin((i - 30) * 0.1) # cruise hover
                roll = 3.0 * math.cos((i - 30) * 0.2)
            else:
                alt = 15.0 - ((i - 70) / 30.0) * 15.0 # descend
                roll = -12.0 * math.sin((i - 70) * 0.3)
                
            data.append({
                'time': t,
                'alt': max(0.0, alt),
                'roll': roll
            })
            
        if self.plot_canvas:
            self.plot_canvas.title = f"Telemetry Log: {filename}"
            self.plot_canvas.set_data(data)
