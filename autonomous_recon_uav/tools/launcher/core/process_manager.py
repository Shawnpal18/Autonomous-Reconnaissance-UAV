import os
import signal
import subprocess
import time
import sys
import psutil

class ProcessManager:
    def __init__(self, config):
        self.config = config
        self.px4_process = None
        self.qgc_process = None

    def is_px4_running(self):
        if self.px4_process is not None:
            return self.px4_process.poll() is None
        return False

    def is_qgc_running(self):
        if self.qgc_process is not None:
            return self.qgc_process.poll() is None
        return False

    def launch_px4(self, stdout_callback, stderr_callback):
        """
        Launches the PX4 SITL and Gazebo simulation using:
        make px4_sitl gz_recon_f450 inside the PX4-Autopilot directory.
        """
        if self.is_px4_running():
            return False

        px4_dir = self.config.px4_dir
        cmd = self.config.get_px4_make_command()

        if not os.path.exists(px4_dir):
            stderr_callback(f"Error: PX4 Directory does not exist at '{px4_dir}'\n")
            return False

        try:
            # We use preexec_fn=os.setsid to launch in a new process group.
            # This allows us to cleanly terminate the make process AND all its children (Gazebo, PX4 SITL, etc.)
            self.px4_process = subprocess.Popen(
                cmd,
                cwd=px4_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                preexec_fn=os.setsid
            )
            return True
        except Exception as e:
            stderr_callback(f"Failed to launch PX4: {str(e)}\n")
            return False

    def launch_qgc(self, stdout_callback, stderr_callback):
        """
        Launches QGroundControl from the configured AppImage path.
        """
        if self.is_qgc_running():
            return False

        qgc_path = self.config.qgc_path
        if not os.path.exists(qgc_path):
            stderr_callback(f"Error: QGroundControl AppImage not found at '{qgc_path}'\n")
            return False

        try:
            # Run in a new session group
            self.qgc_process = subprocess.Popen(
                [qgc_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                preexec_fn=os.setsid
            )
            return True
        except Exception as e:
            stderr_callback(f"Failed to launch QGroundControl: {str(e)}\n")
            return False

    def stop_all(self, log_callback=None):
        """
        Cleanly stops PX4 SITL, Gazebo, and QGroundControl.
        Terminates subprocess groups and cleans up any orphan gz/px4 processes.
        """
        if log_callback is None:
            log_callback = print

        # 1. Terminate PX4 SITL & Gazebo Process Group
        if self.px4_process is not None:
            log_callback("[Launcher] Stopping PX4 and Gazebo process group...\n")
            try:
                # Send SIGTERM to the process group
                pgid = os.getpgid(self.px4_process.pid)
                os.killpg(pgid, signal.SIGTERM)
                
                # Wait for shutdown
                for _ in range(30):
                    if self.px4_process.poll() is not None:
                        break
                    time.sleep(0.1)
                
                # Force kill if still running
                if self.px4_process.poll() is None:
                    log_callback("[Launcher] PX4 group did not exit, forcing kill...\n")
                    os.killpg(pgid, signal.SIGKILL)
            except Exception as e:
                log_callback(f"[Launcher] Error killing PX4 process group: {e}\n")
            self.px4_process = None

        # 2. Terminate QGroundControl Process Group
        if self.qgc_process is not None:
            log_callback("[Launcher] Stopping QGroundControl...\n")
            try:
                pgid = os.getpgid(self.qgc_process.pid)
                os.killpg(pgid, signal.SIGTERM)
                for _ in range(10):
                    if self.qgc_process.poll() is not None:
                        break
                    time.sleep(0.1)
                if self.qgc_process.poll() is None:
                    os.killpg(pgid, signal.SIGKILL)
            except Exception as e:
                log_callback(f"[Launcher] Error killing QGC process: {e}\n")
            self.qgc_process = None

        # 3. Aggressive cleanup of orphan PX4 / Gazebo simulation processes on system.
        # This is critical because Gazebo and PX4 sometimes spawn daemon processes that detatch from the shell.
        log_callback("[Launcher] Cleaning up leftover simulation daemons...\n")
        self.cleanup_leftover_processes(log_callback)
        log_callback("[Launcher] Cleanup complete.\n")

    def cleanup_leftover_processes(self, log_callback):
        """
        Finds and terminates any orphaned px4, gazebo, ruby, parameter_bridge processes.
        """
        target_names = [
            "px4", "gzserver", "gzclient", "ignserver", "ignclient", 
            "gz sim", "ign gazebo", "ruby", "parameter_bridge"
        ]
        
        killed_count = 0
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                name = proc.info['name'] or ""
                cmdline = proc.info['cmdline'] or []
                cmdline_str = " ".join(cmdline).lower()
                
                # Match name or command line tokens
                match = False
                if any(t in name.lower() for t in target_names):
                    match = True
                elif any(t in cmdline_str for t in ["px4", "gazebo", "gz sim", "parameter_bridge"]):
                    # Don't kill our own launcher
                    if "launcher" not in cmdline_str and proc.pid != os.getpid():
                        match = True

                if match:
                    # Verify it's owned by current user (to avoid killing other users' tasks)
                    if proc.username() == psutil.Process().username():
                        log_callback(f"  Terminating orphan simulation process: {name} (PID: {proc.pid})\n")
                        proc.terminate()
                        killed_count += 1
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
                
        if killed_count > 0:
            log_callback(f"[Launcher] Terminated {killed_count} orphan processes.\n")
