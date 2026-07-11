import os
import json

# Resolve defaults relative to this script:
# This file is in: project_root/tools/launcher/config.py
# Default project root: project_root
DEFAULT_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# Default PX4 Autopilot is typically a sibling of the project root
DEFAULT_PX4_DIR = os.path.join(os.path.dirname(DEFAULT_PROJECT_ROOT), "PX4-Autopilot")
# Default QGroundControl AppImage path
DEFAULT_QGC_PATH = os.path.join(os.path.dirname(DEFAULT_PROJECT_ROOT), "Applications", "QGroundControl.AppImage")

CONFIG_FILE_PATH = os.path.join(DEFAULT_PROJECT_ROOT, "config", "launcher_config.json")

class LauncherConfig:
    def __init__(self):
        self.project_root = DEFAULT_PROJECT_ROOT
        self.px4_dir = DEFAULT_PX4_DIR
        self.qgc_path = DEFAULT_QGC_PATH
        self.load()

    def load(self):
        """Loads configuration from JSON file. Creates one with default paths if missing."""
        if os.path.exists(CONFIG_FILE_PATH):
            try:
                with open(CONFIG_FILE_PATH, 'r') as f:
                    data = json.load(f)
                    self.project_root = data.get("project_root", self.project_root)
                    self.px4_dir = data.get("px4_dir", self.px4_dir)
                    self.qgc_path = data.get("qgc_path", self.qgc_path)
            except Exception as e:
                print(f"[Config] Error loading config file: {e}")
        else:
            self.save()

    def save(self):
        """Saves current configuration to the config/launcher_config.json."""
        os.makedirs(os.path.dirname(CONFIG_FILE_PATH), exist_ok=True)
        try:
            with open(CONFIG_FILE_PATH, 'w') as f:
                json.dump({
                    "project_root": self.project_root,
                    "px4_dir": self.px4_dir,
                    "qgc_path": self.qgc_path
                }, f, indent=4)
        except Exception as e:
            print(f"[Config] Error saving config file: {e}")

    def get_px4_make_command(self):
        """Returns the lists of arguments to compile/launch PX4 SITL."""
        return ["make", "px4_sitl", "gz_recon_f450"]
