from PyQt6.QtCore import QThread, pyqtSignal
import time
import os

class StreamReaderWorker(QThread):
    """
    Asynchronously reads lines from a process's stdout/stderr stream
    and emits a signal for each line.
    """
    line_read = pyqtSignal(str)
    finished = pyqtSignal()

    def __init__(self, stream, prefix=""):
        super().__init__()
        self.stream = stream
        self.prefix = prefix
        self._running = True

    def run(self):
        try:
            # stream.readline will block until a line is available or EOF is reached
            while self._running:
                line = self.stream.readline()
                if not line:
                    break
                self.line_read.emit(line)
        except Exception as e:
            self.line_read.emit(f"{self.prefix}Error reading stream: {e}\n")
        finally:
            self.finished.emit()

    def stop(self):
        self._running = False


class PX4MonitorWorker(QThread):
    """
    Monitors the PX4 simulation lifecycle, coordinating stream readers
    and parsing logs to determine the detailed state of PX4 and Gazebo.
    """
    status_changed = pyqtSignal(str, str)  # component ("px4" or "gazebo"), status string
    log_received = pyqtSignal(str)
    finished = pyqtSignal()

    def __init__(self, process_manager):
        super().__init__()
        self.pm = process_manager
        self.stdout_reader = None
        self.stderr_reader = None
        self._running = True

    def run(self):
        self.status_changed.emit("px4", "Compiling")
        self.status_changed.emit("gazebo", "Offline")

        # Launch PX4 SITL
        success = self.pm.launch_px4(
            stdout_callback=self.log_received.emit,
            stderr_callback=self.log_received.emit
        )

        if not success or not self.pm.px4_process:
            self.status_changed.emit("px4", "Error")
            self.finished.emit()
            return

        # Start stream readers
        self.stdout_reader = StreamReaderWorker(self.pm.px4_process.stdout, "[PX4] ")
        self.stderr_reader = StreamReaderWorker(self.pm.px4_process.stderr, "[PX4-Err] ")

        self.stdout_reader.line_read.connect(self.parse_px4_line)
        self.stderr_reader.line_read.connect(self.log_received.emit)

        self.stdout_reader.start()
        self.stderr_reader.start()

        # Wait for PX4 process to terminate
        while self._running and self.pm.is_px4_running():
            time.sleep(0.2)

        # Clean up readers
        if self.stdout_reader:
            self.stdout_reader.stop()
            self.stdout_reader.wait()
        if self.stderr_reader:
            self.stderr_reader.stop()
            self.stderr_reader.wait()

        self.status_changed.emit("px4", "Offline")
        self.status_changed.emit("gazebo", "Offline")
        self.finished.emit()

    def parse_px4_line(self, line):
        # Forward line to UI log
        self.log_received.emit(line)

        # Parse states
        line_lower = line.lower()
        
        # Gazebo states
        if "waiting for simulator" in line_lower:
            self.status_changed.emit("gazebo", "Starting")
        elif "successfully connected to simulator" in line_lower or "gazebo simulator connected" in line_lower:
            self.status_changed.emit("gazebo", "Running")
        elif "gz_recon_f450" in line_lower and "spawn" in line_lower:
            self.status_changed.emit("gazebo", "Running")

        # PX4 states
        if "ninja:" in line_lower or "entering directory" in line_lower:
            self.status_changed.emit("px4", "Compiling")
        elif "px4 starting" in line_lower or "px4_sitl" in line_lower or "info  [px4]" in line_lower:
            self.status_changed.emit("px4", "Booting")
        elif "ready to fly" in line_lower or "gps lock" in line_lower or "ekf2 secondary gps check passed" in line_lower:
            self.status_changed.emit("px4", "Ready")
        elif "fmu_initialized" in line_lower:
            self.status_changed.emit("px4", "Booting")

    def stop(self):
        self._running = False


class QGCMonitorWorker(QThread):
    """
    Monitors QGroundControl process lifecycle.
    """
    status_changed = pyqtSignal(str)  # status string
    log_received = pyqtSignal(str)
    finished = pyqtSignal()

    def __init__(self, process_manager):
        super().__init__()
        self.pm = process_manager
        self.stdout_reader = None
        self.stderr_reader = None
        self._running = True

    def run(self):
        self.status_changed.emit("Running")

        success = self.pm.launch_qgc(
            stdout_callback=self.log_received.emit,
            stderr_callback=self.log_received.emit
        )

        if not success or not self.pm.qgc_process:
            self.status_changed.emit("Error")
            self.finished.emit()
            return

        # Start stream readers
        self.stdout_reader = StreamReaderWorker(self.pm.qgc_process.stdout, "[QGC] ")
        self.stderr_reader = StreamReaderWorker(self.pm.qgc_process.stderr, "[QGC-Err] ")

        self.stdout_reader.line_read.connect(self.log_received.emit)
        self.stderr_reader.line_read.connect(self.log_received.emit)

        self.stdout_reader.start()
        self.stderr_reader.start()

        # Wait for QGC process to terminate
        while self._running and self.pm.is_qgc_running():
            time.sleep(0.2)

        # Clean up readers
        if self.stdout_reader:
            self.stdout_reader.stop()
            self.stdout_reader.wait()
        if self.stderr_reader:
            self.stderr_reader.stop()
            self.stderr_reader.wait()

        self.status_changed.emit("Offline")
        self.finished.emit()

    def stop(self):
        self._running = False
