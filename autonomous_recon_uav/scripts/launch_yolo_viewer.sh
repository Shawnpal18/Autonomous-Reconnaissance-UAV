#!/bin/bash

echo "========================================================="
echo "   RECON F450 - YOLOv8 CAMERA VIEWER"
echo "========================================================="

# Resolve project root
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( dirname "$SCRIPT_DIR" )"

# Source ROS 2 Humble setup
if [ -f "/opt/ros/humble/setup.bash" ]; then
    echo "[Setup] Sourcing ROS 2 Humble..."
    source /opt/ros/humble/setup.bash
else
    echo "[Error] ROS 2 Humble setup.bash not found at /opt/ros/humble/setup.bash"
    exit 1
fi

# Navigate to project root so yolov8n.pt can be resolved correctly
cd "$PROJECT_ROOT"

# Run the python script
echo "[Run] Launching yolo_camera_viewer.py..."
python3 vision/yolo_camera_viewer.py
