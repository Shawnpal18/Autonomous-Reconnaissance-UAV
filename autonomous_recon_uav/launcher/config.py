import os
import json
from typing import Dict, Any

class RCSConfig:
    """Manages loading and saving settings from launcher_config.json."""
    def __init__(self) -> None:
        self.project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.config_path = os.path.join(self.project_root, "launcher_config.json")
        self.data = {
            "px4_dir": "/home/darkwayne5566/PX4-Autopilot",
            "qgc_path": "/home/darkwayne5566/Applications/QGroundControl.AppImage",
            "default_airframe": "gz_recon_f450",
            "launch_command": "make px4_sitl gz_recon_f450"
        }
        self.load()

    def load(self) -> None:
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    if isinstance(loaded, dict):
                        self.data.update(loaded)
            except Exception as e:
                print(f"[Config] Error reading configuration: {e}")
        else:
            self.save()

    def save(self) -> None:
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=4)
        except Exception as e:
            print(f"[Config] Error writing configuration: {e}")

    @property
    def px4_dir(self) -> str: return self.data.get("px4_dir", "")
    @property
    def qgc_path(self) -> str: return self.data.get("qgc_path", "")
    @property
    def launch_command(self) -> str: return self.data.get("launch_command", "")
