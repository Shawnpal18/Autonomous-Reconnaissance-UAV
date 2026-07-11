# 🚁 Autonomous UAV Reconnaissance using PX4, Gazebo Harmonic, MAVSDK, YOLOv8 & MATLAB

<p align="center">
  <img src="images/Hero_Banner.png" width="100%">
</p>

<p align="center">

![PX4](https://img.shields.io/badge/PX4-SITL-blue)
![Gazebo](https://img.shields.io/badge/Gazebo-Harmonic-orange)
![Python](https://img.shields.io/badge/Python-3.10-blue)
![YOLOv8](https://img.shields.io/badge/YOLO-v8-green)
![MATLAB](https://img.shields.io/badge/MATLAB-R2024b-red)
![Ubuntu](https://img.shields.io/badge/Ubuntu-22.04-E95420)
![CUDA](https://img.shields.io/badge/CUDA-13.2-green)
![RTX3050](https://img.shields.io/badge/GPU-RTX3050-success)

</p>


## Project Overview

This project demonstrates an end-to-end autonomous UAV reconnaissance system built using PX4 SITL, Gazebo Harmonic, MAVSDK, YOLOv8, and MATLAB.

The mission is executed in a custom warehouse simulation where an autonomous quadrotor performs lawnmower-based coverage planning while detecting ground objects using a YOLOv8 vision pipeline.

Mission detections are GPS-tagged, logged, and post-processed in MATLAB to generate mission analytics, confidence profiles, altitude plots, and detection statistics.

The project combines robotics simulation, autonomous navigation, computer vision, and data analytics into a modular reconnaissance pipeline suitable for research and educational applications.


## 🎯 Project Objectives

- Develop a complete autonomous UAV reconnaissance workflow.
- Simulate warehouse inspection using PX4 SITL and Gazebo Harmonic.
- Execute autonomous lawnmower coverage path planning.
- Detect ground objects using YOLOv8.
- Record GPS-tagged detections.
- Analyse mission performance using MATLAB.
- Build a modular and extensible UAV software framework.


# 🎬 Project Demonstration

## Autonomous Reconnaissance Mission

<p align="center">

<img src="videos/demo.gif" width="900">

</p>

The UAV autonomously:

- Arms and takes off
- Executes a lawnmower coverage mission
- Searches the warehouse environment
- Returns to launch (RTL)
- Lands autonomously


## Real-Time YOLOv8 Detection

<p align="center">

<img src="videos/yolo_demo.gif" width="900">

</p>

The onboard perception pipeline performs:

- Vehicle Detection
- Multi-object Detection
- Confidence Estimation
- Real-time GPU Inference


# 🏗 System Architecture
The project follows a modular robotics architecture.

<p align="center">

<img src="architecture/system_architecture.png" width="900">

</p>
The architecture separates mission planning, flight control, perception and post-processing into independent modules, making the project scalable and easier to maintain.
---

# 🚀 Mission Pipeline

<p align="center">

<img src="architecture/mission_pipeline.png" width="900">

</p>
Mission execution sequence:

1. Launch PX4 SITL
2. Start Gazebo Harmonic
3. Spawn F450 UAV
4. Upload autonomous mission
5. Execute lawnmower coverage
6. Run YOLO detection
7. Log GPS-tagged detections
8. Generate MATLAB analytics
9. Produce mission report


## ✨ Features

- Autonomous UAV mission execution
- PX4 SITL flight controller
- Gazebo Harmonic warehouse simulation
- MAVSDK mission control
- Lawnmower coverage path planning
- YOLOv8 object detection
- GPU accelerated inference
- Detection logging
- MATLAB analytics
- Video analytics
- Modular software architecture


## 💻 Technology Stack

| Category | Technology |
|-----------|------------|
| Flight Controller | PX4 SITL |
| Simulator | Gazebo Harmonic |
| UAV Platform | F450 Quadcopter |
| Mission Control | MAVSDK |
| Programming Language | Python 3.10 |
| Computer Vision | YOLOv8 |
| Analytics | MATLAB |
| Operating System | Ubuntu 22.04 |
| GPU | NVIDIA RTX 3050 Laptop GPU |
| IDE | Visual Studio Code |


## 📂 Repository Structure

```text
Autonomous-Reconnaissance-UAV/
│
├── autonomous_recon_uav/      # UAV mission and vision modules
├── architecture/              # System architecture diagrams
├── images/                    # Screenshots and MATLAB plots
├── videos/                    # Demo videos and GIFs
├── matlab/                    # MATLAB analytics scripts
├── docs/                      # Documentation
├── results/                   # Detection logs and mission summaries
├── README.md
├── requirements.txt
└── LICENSE
```

## 📸 Simulation Results

The UAV was tested inside a custom warehouse environment developed in Gazebo Harmonic.

### Warehouse Environment

<p align="center">
<img src="images/screenshots/01_warehouse_overview.png" width="850">
</p>

A custom industrial warehouse world used for autonomous reconnaissance and inspection missions.


### Autonomous Flight

<p align="center">
<img src="images/screenshots/02_autonomous_inspection.png" width="850">
</p>

The UAV performs an autonomous lawnmower coverage mission for systematic area inspection.


### Warehouse Inspection

<p align="center">
<img src="images/screenshots/04_corridor_inspection.png" width="850">
</p>

Low-altitude inspection inside warehouse aisles demonstrating autonomous navigation.


## 👁️ Real-Time Object Detection

YOLOv8 is integrated into the perception pipeline to perform real-time object detection from aerial imagery.

### Detection Features

- Vehicle Detection
- Multi-object Detection
- Confidence Estimation
- GPU Accelerated Inference
- Automatic Detection Logging

<p align="center">
<img src="images/screenshots/05_yolo_detection_highway.png" width="900">
</p>

Example of real-time vehicle detection from an aerial viewpoint using YOLOv8.


## 📊 MATLAB Mission Analytics

Mission data is analysed using MATLAB to generate engineering insights and post-mission reports.

### Generated Analytics

- GPS Detection Map
- Altitude Profile
- Detection Confidence Profile
- Object Count Statistics
- Video Analytics

<p align="center">

<img src="images/matlab_results/matlab_detection_map.png" width="420">

<img src="images/matlab_results/matlab_altitude_profile.png" width="420">

</p>

<p align="center">

<img src="images/matlab_results/matlab_confidence_profile.png" width="420">

<img src="images/matlab_results/matlab_object_count.png" width="420">

</p>


## 📈 Performance Summary

| Component | Description |
|------------|-------------|
| Flight Controller | PX4 SITL |
| Mission Execution | MAVSDK |
| Simulator | Gazebo Harmonic |
| Coverage Strategy | Lawnmower Coverage Path |
| Object Detection | YOLOv8 |
| GPU Acceleration | NVIDIA RTX 3050 Laptop GPU |
| Mission Analytics | MATLAB |
| Detection Logging | GPS Tagged CSV |


## 🚀 Installation

Clone the repository

```bash
git clone https://github.com/<your-username>/Autonomous-Reconnaissance-UAV.git
```

Navigate into the project

```bash
cd Autonomous-Reconnaissance-UAV
```

Install Python dependencies

```bash
pip install -r requirements.txt
```

Launch PX4 SITL

```bash
cd PX4-Autopilot

PX4_GZ_WORLD=recon_warehouse_yard make px4_sitl gz_recon_f450
```

Execute the autonomous mission

```bash
python3 mission/recon_grid_mission.py
```

Run YOLO Detection

```bash
python3 vision/yolo_camera_viewer.py
```

Generate MATLAB analytics

```matlab
run("matlab/mission_analysis.m")
```


## 🔮 Future Improvements

- Dynamic obstacle avoidance
- Multi-UAV cooperative reconnaissance
- ROS 2 Navigation Stack integration
- SLAM-based autonomous exploration
- Semantic mapping
- A* and RRT* path planning
- Real UAV hardware deployment
- Live telemetry dashboard


## 🧠 Skills Demonstrated

This project demonstrates practical experience in:

- Autonomous UAV Systems
- PX4 Flight Stack
- Gazebo Harmonic Simulation
- MAVSDK Mission Planning
- Coverage Path Planning
- Computer Vision with YOLOv8
- Python Software Development
- MATLAB Engineering Analytics
- GPU Accelerated Computing
- Robotics Software Integration


## 📜 License

This project is released under the MIT License.

See the `LICENSE` file for more details.


## 👨‍💻 Author

**Shawn Pal**

Mechanical Engineering Student  
Netaji Subhas University of Technology (NSUT)

### Areas of Interest

- Autonomous Systems
- Robotics
- UAV Technologies
- Computer Vision
- Artificial Intelligence
- Simulation & Digital Twins

If you found this project interesting, feel free to connect with me on LinkedIn or explore the repository by opening an issue or starting a discussion.


## 📚 Key Learnings

Throughout this project I gained practical experience in integrating multiple robotics technologies into a unified autonomous UAV workflow. The development process involved simulation setup, mission planning, computer vision integration, GPU acceleration, post-mission analytics, and systematic debugging across the PX4, Gazebo, MAVSDK, and MATLAB ecosystem.

Some of the most valuable lessons included:

- Designing modular robotics software
- Integrating perception with autonomous flight
- Building reproducible simulation environments
- Debugging multi-component robotics systems
- Presenting engineering results through analytics and visualization


## 📌 Project Status

**Version:** 1.0

### Current Capabilities

- Autonomous reconnaissance mission
- Warehouse simulation
- YOLOv8 object detection
- GPU acceleration
- MATLAB mission analytics
- Detection logging

### Planned Features

- Dynamic obstacle avoidance
- ROS 2 Navigation integration
- Multi-UAV missions
- Real hardware deployment