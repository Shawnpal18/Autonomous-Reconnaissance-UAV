# Recon Control Station (RCS) Documentation Index

Welcome to the documentation directory for the Recon Control Station. This folder houses design logs, configuration instructions, and modular API specifications.

## 🗂️ Documentation Contents

1.  **Architecture Guide**: Details on how `main_window.py` binds to background `QThread` workers and processes.
2.  **Simulation Environment Setup**: Guides on compiling PX4 SITL and Gazebo Harmonic to run the Recon F450 model.
3.  **Module Registry API**: Specifications for building extension plugins (ROS 2, YOLO tracking, Camera Feed overlays) inside the `launcher/modules/` directory.

## 🚀 Future Modules Roadmap

*   **ROS 2 Bridge**: Sourced node graphs integration for topic subscription.
*   **YOLO Object Tracker**: Computer Vision classification pipeline for real-time video inference.
*   **Telemetry Mapper**: MAVLink flight path rendering and waypoint planner.
