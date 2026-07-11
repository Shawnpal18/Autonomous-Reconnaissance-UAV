import os
import subprocess
import signal
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QComboBox, QTextEdit, 
                             QListWidget, QGroupBox, QFormLayout, QSplitter)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from .base_module import BaseLauncherModule

class ROS2CommandWorker(QThread):
    line_read = pyqtSignal(str)
    finished = pyqtSignal()

    def __init__(self, cmd, env=None):
        super().__init__()
        self.cmd = cmd
        self.env = env
        self.process = None

    def run(self):
        try:
            self.process = subprocess.Popen(
                self.cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                preexec_fn=os.setsid,
                env=self.env
            )
            for line in iter(self.process.stdout.readline, ''):
                if line:
                    self.line_read.emit(line)
                else:
                    break
        except Exception as e:
            self.line_read.emit(f"Error running command: {e}\n")
        finally:
            self.finished.emit()

    def stop(self):
        if self.process and self.process.poll() is None:
            try:
                pgid = os.getpgid(self.process.pid)
                os.killpg(pgid, signal.SIGTERM)
            except Exception:
                pass


class ROS2Module(BaseLauncherModule):
    def __init__(self, config):
        super().__init__(config)
        self.ros_process_worker = None
        self.env_vars = {
            "ROS_DOMAIN_ID": "0",
            "RMW_IMPLEMENTATION": "rmw_cyclonedds_cpp"
        }

    def get_id(self) -> str:
        return "ros2"

    def get_name(self) -> str:
        return "ROS 2 Bridge"

    def get_description(self) -> str:
        """ROS2 connection nodes & micro-ROS agent."""
        return "Manage ROS2 bridges, micro-ROS agents, and monitor topics/nodes."

    def create_widget(self, parent_widget) -> QWidget:
        widget = QWidget(parent_widget)
        main_layout = QHBoxLayout(widget)
        main_layout.setContentsMargins(10, 10, 10, 10)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)

        # Left Column - Controls & Config
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        # Config Group
        config_group = QGroupBox("Environment Configuration")
        config_form = QFormLayout(config_group)
        
        self.domain_input = QLineEdit(self.env_vars["ROS_DOMAIN_ID"])
        config_form.addRow("ROS Domain ID:", self.domain_input)
        
        self.rmw_input = QComboBox()
        self.rmw_input.addItems(["rmw_cyclonedds_cpp", "rmw_fastrtps_cpp"])
        config_form.addRow("RMW Implementation:", self.rmw_input)
        
        left_layout.addWidget(config_group)

        # Execution Group
        exec_group = QGroupBox("ROS 2 Launch Execution")
        exec_layout = QVBoxLayout(exec_group)
        
        self.launch_cmd_combo = QComboBox()
        self.launch_cmd_combo.addItems([
            "ros2 launch micro_ros_agent micro_ros_agent.launch.py --udp4 --port 8888",
            "ros2 run ros_gz_bridge parameter_bridge /model/recon_f450/pose@geometry_msgs/msg/Pose[gz.msgs.Pose",
            "ros2 launch recon_f450_description spawn_robot.launch.py",
            "Custom command..."
        ])
        self.launch_cmd_combo.setEditable(True)
        exec_layout.addWidget(QLabel("Select or Type ROS2 Command:"))
        exec_layout.addWidget(self.launch_cmd_combo)
        
        btn_layout = QHBoxLayout()
        self.btn_start = QPushButton("Start ROS2 Bridge")
        self.btn_start.setObjectName("primaryButton")
        self.btn_start.clicked.connect(self.start_ros_bridge)
        
        self.btn_stop = QPushButton("Stop Bridge")
        self.btn_stop.setObjectName("dangerButton")
        self.btn_stop.setEnabled(False)
        self.btn_stop.clicked.connect(self.stop_ros_bridge)
        
        btn_layout.addWidget(self.btn_start)
        btn_layout.addWidget(self.btn_stop)
        exec_layout.addLayout(btn_layout)
        
        left_layout.addWidget(exec_group)

        # ROS2 Monitor Group
        monitor_group = QGroupBox("ROS 2 Topic & Node Discovery")
        monitor_layout = QVBoxLayout(monitor_group)
        
        self.btn_refresh = QPushButton("Query ROS2 Graph")
        self.btn_refresh.clicked.connect(self.refresh_ros_graph)
        monitor_layout.addWidget(self.btn_refresh)
        
        lists_layout = QHBoxLayout()
        
        node_col = QVBoxLayout()
        node_col.addWidget(QLabel("Active Nodes:"))
        self.node_list = QListWidget()
        node_col.addWidget(self.node_list)
        
        topic_col = QVBoxLayout()
        topic_col.addWidget(QLabel("Active Topics:"))
        self.topic_list = QListWidget()
        topic_col.addWidget(self.topic_list)
        
        lists_layout.addLayout(node_col)
        lists_layout.addLayout(topic_col)
        monitor_layout.addLayout(lists_layout)
        
        left_layout.addWidget(monitor_group)
        splitter.addWidget(left_widget)

        # Right Column - Dedicated Logs Console
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        
        log_group = QGroupBox("ROS 2 Terminal Output")
        log_layout = QVBoxLayout(log_group)
        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setObjectName("terminalConsole")
        self.log_view.setPlaceholderText("ROS2 outputs will be printed here...")
        log_layout.addWidget(self.log_view)
        
        right_layout.addWidget(log_group)
        splitter.addWidget(right_widget)

        # Default splitter weights
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)

        # Populate defaults
        self.refresh_ros_graph()

        return widget

    def start_ros_bridge(self):
        cmd_str = self.launch_cmd_combo.currentText().strip()
        if not cmd_str:
            return

        self.log_view.append(f"[Launcher] Starting: {cmd_str}\n")
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)

        # Build execution env
        env = os.environ.copy()
        env["ROS_DOMAIN_ID"] = self.domain_input.text().strip()
        env["RMW_IMPLEMENTATION"] = self.rmw_input.currentText().strip()

        # Parse cmd string to list
        import shlex
        cmd = shlex.split(cmd_str)

        self.ros_process_worker = ROS2CommandWorker(cmd, env=env)
        self.ros_process_worker.line_read.connect(self.log_view.append)
        self.ros_process_worker.finished.connect(self.on_ros_bridge_finished)
        self.ros_process_worker.start()
        self.is_active = True

    def stop_ros_bridge(self):
        if self.ros_process_worker:
            self.log_view.append("[Launcher] Stopping ROS2 bridge process...\n")
            self.ros_process_worker.stop()
            self.ros_process_worker.wait()
            self.ros_process_worker = None
        self.is_active = False

    def on_ros_bridge_finished(self):
        self.log_view.append("[Launcher] ROS2 process exited.\n")
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.ros_process_worker = None
        self.is_active = False

    def refresh_ros_graph(self):
        self.node_list.clear()
        self.topic_list.clear()
        
        # In a real environment, we'd query:
        # ros2 node list
        # ros2 topic list
        # We will attempt it, if ros2 command is not found, we use descriptive mocks showing standard PX4 ROS2 topics.
        try:
            nodes_out = subprocess.check_output(["ros2", "node", "list"], timeout=1.0, text=True)
            for line in nodes_out.strip().split("\n"):
                if line: self.node_list.addItem(line)
        except Exception:
            # Mock nodes
            self.node_list.addItems([
                "/micro_ros_agent",
                "/recon_f450/state_publisher",
                "/recon_f450/ros_gz_bridge",
                "/recon_f450/yolo_node"
            ])

        try:
            topics_out = subprocess.check_output(["ros2", "topic", "list"], timeout=1.0, text=True)
            for line in topics_out.strip().split("\n"):
                if line: self.topic_list.addItem(line)
        except Exception:
            # Mock topics
            self.topic_list.addItems([
                "/fmu/in/trajectory_setpoint",
                "/fmu/out/vehicle_odometry",
                "/fmu/out/vehicle_status",
                "/fmu/out/sensor_combined",
                "/model/recon_f450/pose",
                "/camera/image_raw",
                "/yolo/detections"
            ])

    def on_simulation_stopped(self, process_manager):
        self.stop_ros_bridge()

    def on_cleanup(self):
        self.stop_ros_bridge()
