import os
import time
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, 
                             QPushButton, QCheckBox, QLineEdit, QLabel, 
                             QFileDialog, QMessageBox)
from PyQt6.QtCore import Qt

class TerminalConsole(QWidget):
    """
    A simulated terminal console that prints subprocess stdout/stderr.
    Includes text filtering, autoscrolling, and log exporting.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        # Toolbar Row
        toolbar = QHBoxLayout()
        
        # Filter Input
        toolbar.addWidget(QLabel("Filter:"))
        self.filter_input = QLineEdit()
        self.filter_input.setPlaceholderText("Filter logs (e.g., 'error', 'INFO')...")
        self.filter_input.textChanged.connect(self.apply_filter)
        toolbar.addWidget(self.filter_input, stretch=1)

        # Autoscroll Checkbox
        self.chk_scroll = QCheckBox("Autoscroll")
        self.chk_scroll.setChecked(True)
        toolbar.addWidget(self.chk_scroll)

        # Clear Button
        btn_clear = QPushButton("Clear")
        btn_clear.clicked.connect(self.clear_logs)
        toolbar.addWidget(btn_clear)

        # Export Button
        btn_export = QPushButton("Export Log")
        btn_export.clicked.connect(self.export_logs)
        toolbar.addWidget(btn_export)

        layout.addLayout(toolbar)

        # Text Console
        self.text_area = QTextEdit()
        self.text_area.setReadOnly(True)
        self.text_area.setObjectName("terminalConsole")
        self.text_area.setPlaceholderText("Simulation stdout and stderr logs will be printed here in real-time...")
        layout.addWidget(self.text_area)

        # All lines stored for filtering
        self.raw_logs = []

    def append_log(self, text):
        """Append log line to console and manage size limit."""
        if not text:
            return
        
        # Strip trailing newlines to avoid extra blank space
        text = text.rstrip('\r\n')
        
        # Format log entry with time
        time_str = time.strftime("%H:%M:%S")
        formatted = f"[{time_str}] {text}"
        self.raw_logs.append(formatted)

        # Apply limit to buffer size (10000 lines max)
        if len(self.raw_logs) > 10000:
            self.raw_logs.pop(0)

        # Filter check
        filter_text = self.filter_input.text().strip().lower()
        if not filter_text or filter_text in formatted.lower():
            self.text_area.append(formatted)

            # Perform autoscroll if enabled
            if self.chk_scroll.isChecked():
                self.text_area.verticalScrollBar().setValue(
                    self.text_area.verticalScrollBar().maximum()
                )

    def clear_logs(self):
        self.raw_logs.clear()
        self.text_area.clear()

    def apply_filter(self):
        filter_text = self.filter_input.text().strip().lower()
        self.text_area.clear()
        for log in self.raw_logs:
            if not filter_text or filter_text in log.lower():
                self.text_area.append(log)
        
        if self.chk_scroll.isChecked():
            self.text_area.verticalScrollBar().setValue(
                self.text_area.verticalScrollBar().maximum()
            )

    def export_logs(self):
        if not self.raw_logs:
            QMessageBox.information(self, "No Logs", "There are no logs to export.")
            return

        # Attempt to save to default logs dir
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        default_dir = os.path.join(project_root, "logs")
        os.makedirs(default_dir, exist_ok=True)
        
        default_file = os.path.join(default_dir, f"session_log_{int(time.time())}.txt")
        
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Simulation Logs", default_file, "Text Files (*.txt);;All Files (*)"
        )
        
        if path:
            try:
                with open(path, 'w') as f:
                    f.write("\n".join(self.raw_logs) + "\n")
                QMessageBox.information(self, "Saved", f"Successfully exported logs to:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save log file: {e}")
