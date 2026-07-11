import os
import signal
import time
import subprocess
import shlex
import psutil
from typing import Optional, Callable
from config import RCSConfig

class RCSProcessManager:
    """Manages the lifecycle of PX4, Gazebo, and QGroundControl processes."""
    def __init__(self, config: RCSConfig) -> None:
        self.config = config
        self.px4_process: Optional[subprocess.Popen] = None
        self.qgc_process: Optional[subprocess.Popen] = None

    def is_px4_running(self) -> bool:
        return self.px4_process is not None and self.px4_process.poll() is None

    def is_qgc_running(self) -> bool:
        return self.qgc_process is not None and self.qgc_process.poll() is None

    def launch_px4(self, log_callback: Callable[[str, str], None]) -> bool:
        if self.is_px4_running():
            return False
        px4_dir = self.config.px4_dir
        if not os.path.isdir(px4_dir):
            log_callback(f"PX4 directory does not exist: {px4_dir}\n", "stderr")
            return False
        try:
            log_callback(f"Launching simulation: {self.config.launch_command}\n", "system")
            self.px4_process = subprocess.Popen(
                shlex.split(self.config.launch_command),
                cwd=px4_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True, bufsize=1, preexec_fn=os.setsid
            )
            return True
        except Exception as e:
            log_callback(f"Failed to launch simulation: {e}\n", "stderr")
            return False

    def launch_qgc(self, log_callback: Callable[[str, str], None]) -> bool:
        if self.is_qgc_running():
            return False
        qgc_path = self.config.qgc_path
        if not os.path.isfile(qgc_path):
            log_callback(f"QGroundControl not found at: {qgc_path}\n", "stderr")
            return False
        try:
            log_callback(f"Launching QGroundControl: {qgc_path}\n", "system")
            self.qgc_process = subprocess.Popen(
                [qgc_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True, bufsize=1, preexec_fn=os.setsid
            )
            return True
        except Exception as e:
            log_callback(f"Failed to launch QGroundControl: {e}\n", "stderr")
            return False

    def terminate_group(self, proc: Optional[subprocess.Popen], name: str, log_callback: Callable[[str, str], None]) -> None:
        if proc is None or proc.poll() is not None:
            return
        try:
            pgid = os.getpgid(proc.pid)
            log_callback(f"Terminating {name} process group...\n", "system")
            os.killpg(pgid, signal.SIGTERM)
            for _ in range(20):
                if proc.poll() is not None: return
                time.sleep(0.1)
            if proc.poll() is None:
                os.killpg(pgid, signal.SIGKILL)
        except Exception as e:
            log_callback(f"Error terminating {name}: {e}\n", "stderr")

    def stop_all(self, log_callback: Callable[[str, str], None]) -> None:
        self.terminate_group(self.px4_process, "PX4/Gazebo", log_callback)
        self.px4_process = None
        self.terminate_group(self.qgc_process, "QGroundControl", log_callback)
        self.qgc_process = None
        self.cleanup_orphans(log_callback)

    def cleanup_orphans(self, log_callback: Callable[[str, str], None]) -> None:
        targets = ["px4", "gzserver", "gzclient", "ignserver", "ignclient", "ruby", "parameter_bridge"]
        current_username = psutil.Process().username()
        killed = 0
        for proc in psutil.process_iter(["pid", "name", "cmdline", "username"]):
            try:
                if proc.info["username"] != current_username or proc.info["pid"] == os.getpid():
                    continue
                name = proc.info["name"] or ""
                cmdline = " ".join(proc.info["cmdline"] or []).lower()
                match = any(t in name.lower() for t in targets) or any(t in cmdline for t in ["px4", "gazebo", "gz sim", "parameter_bridge"])
                if match and "launcher" not in cmdline:
                    os.kill(proc.info["pid"], signal.SIGKILL)
                    killed += 1
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        if killed > 0:
            log_callback(f"Cleaned up {killed} orphan simulation processes.\n", "system")
