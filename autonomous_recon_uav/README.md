# Recon Control Station (RCS) v1.0

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/release/python-3120/)
[![Platform: Linux](https://img.shields.io/badge/platform-Linux-lightgrey.svg)](https://ubuntu.com/)

**Recon Control Station (RCS)** is a professional Ground Control Station (GCS) and simulation dashboard built in PyQt6 for autonomous reconnaissance UAV operations. Tightly integrated with the **PX4 Autopilot** stack and **Gazebo Harmonic**, RCS serves as the central control desk for simulating and operating the custom **Recon F450** quadcopter.

---

## ✨ Features

- **Pre-Flight Path Verification**: Automatically check directories, models, and airframe scripts to ensure simulation readiness.
- **Dynamic LED Indicators**: Large color-coded LEDs showing live connection status for PX4, Gazebo Sim, QGroundControl, and Drone takeoff readiness.
- **Automated Startup Chain**: Spawns PX4 SITL simulation, automatically detects when the Gazebo simulator binds to PX4, and launches the QGroundControl AppImage.
- **Orphan Process Cleanup**: Implements a dedicated process group termination sequence (`preexec_fn=os.setsid`) combined with an active `psutil` sweep to cleanly shut down background simulation daemons.
- **Scrollable logs Console**: Monospace terminal viewer with electric green output styling, real-time regex search filtering, and local text log export capabilities.
- **Centralized Logs**: Stores detailed session debug files in the `logs/` directory.

---

## 📂 Project Architecture

```
autonomous_recon_uav/
├── launcher/
│   ├── main.py                     # GUI central entry point
│   ├── config.py                   # Path config parsing engine (RCSConfig)
│   ├── logger.py                   # Timestamped logs writer (RCSLogger)
│   ├── status_checker.py           # Pre-flight check validator (RCSStatusChecker)
│   ├── process_manager.py          # Process execution and sweep class (RCSProcessManager)
│   ├── worker.py                   # Non-blocking QThread stream parsers
│   └── ui/
│       ├── main_window.py          # Dashboard MainWindow orchestrator
│       ├── status_panel.py         # LED Status panel and card widgets
│       ├── control_buttons.py      # Launch & Stop button controllers
│       ├── terminal_console.py     # Terminal logs viewer and search box
│       └── styles.py               # Theme colors and QSS stylesheet
├── scripts/
│   └── launch_dashboard.sh         # Sourcing environments and application start script
├── docs/                           # Documentation logs folder
├── assets/icons/                   # Layout graphic resources
├── screenshots/                    # Dashboard UI images
├── requirements.txt                # Python library dependencies
├── .gitignore                      # Git repository file exclusion filter
├── LICENSE                         # MIT open source license terms
└── launcher_config.json.example    # Configuration example template
```

---

## 🛠️ Getting Started

### 📋 Prerequisites

RCS runs on **Linux (Ubuntu 22.04 / 24.04)**. Before running the station, ensure you have:
1.  A compiled **PX4-Autopilot** source tree with SITL capabilities.
2.  **Gazebo Harmonic** installed and accessible from command line (`gz`).
3.  **QGroundControl AppImage** downloaded.
4.  Custom **Recon F450** model and airframe configurations added to your PX4 folder.

### ⚙️ Installation & Setup

1.  Clone the repository:
    ```bash
    git clone https://github.com/yourusername/autonomous_recon_uav.git
    cd autonomous_recon_uav
    ```

2.  Install Python dependencies:
    ```bash
    pip3 install -r requirements.txt --user
    ```

3.  Configure Local Workspace Mappings:
    Copy the example configuration file and fill in your absolute paths:
    ```bash
    cp launcher_config.json.example launcher_config.json
    nano launcher_config.json
    ```
    *   `px4_dir`: Directory mapping to your local `PX4-Autopilot` folder.
    *   `qgc_path`: Path to the `QGroundControl.AppImage` executable.
    *   `airframe_path`: Location of the PX4 `4022_gz_recon_f450` airframe init script.
    *   `model_path`: Location of the Gazebo Sim `recon_f450` model folder.

4.  Execute:
    ```bash
    ./scripts/launch_dashboard.sh
    ```

---

## 🧑‍💻 Contributing & Development

Contributions are welcome! Please fork this repository and submit a pull request. Ensure that all Python scripts conform to standard style conventions and contain full type hints.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
