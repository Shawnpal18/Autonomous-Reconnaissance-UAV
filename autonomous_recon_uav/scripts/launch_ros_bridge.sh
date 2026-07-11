#!/bin/bash

echo "========================================================="
echo "   RECON F450 - ROS2 GEZEBO BRIDGE"
echo "========================================================="

# Source ROS 2 Humble setup
if [ -f "/opt/ros/humble/setup.bash" ]; then
    echo "[Setup] Sourcing ROS 2 Humble..."
    source /opt/ros/humble/setup.bash
else
    echo "[Error] ROS 2 Humble setup.bash not found at /opt/ros/humble/setup.bash"
    exit 1
fi

# Run the ROS-Gazebo bridge for camera (bidirectional) and GPS (unidirectional)
echo "[Run] Starting parameter_bridge..."
ros2 run ros_gz_bridge parameter_bridge \
  "/recon/camera@sensor_msgs/msg/Image@gz.msgs.Image" \
  "/recon/gps@sensor_msgs/msg/NavSatFix[gz.msgs.NavSat"
