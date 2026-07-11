# UAV Digital Twin: Camera Topic Bridge Diagnosis

This report reviews the configuration of the custom DJI F450 UAV digital twin project and diagnoses the issue where the camera topic `/recon/camera` appears in ROS 2 but no image frames are received (i.e., `ros2 topic hz` receives nothing).

---

## 1. Project Structure Inspection

The project is structured under the `~/autonomous_recon_uav` workspace:

* **`ros2_ws/`**: Contains the active ROS 2 workspace.
  * **`src/recon_f450_description/`**: The custom ROS 2 package containing models, launch files, and world definitions:
    * `models/recon_f450/` -> contains `model.sdf` (SDF 1.10) and mesh `.glb` files.
    * `worlds/` -> contains `recon_test_world.sdf` (SDF 1.10).
    * `launch/` -> contains `spawn_recon_f450.launch.py`.
    * `package.xml` and `CMakeLists.txt` configured to build and install resource directories.
* **Other directories** (`config`, `scripts`, `worlds`, `tools`, `docs`, `gazeebo_model`, `px4`): Currently empty or placeholder directories.

---

## 2. Review of Configuration Files

### 2.1. Model Definition (`model.sdf`)
* **Location:** [model.sdf](file:///home/darkwayne5566/autonomous_recon_uav/ros2_ws/src/recon_f450_description/models/recon_f450/model.sdf)
* **Camera Sensor Config:**
  ```xml
  <sensor name="rgb_camera" type="camera">
    <always_on>true</always_on>
    <update_rate>30</update_rate>
    <visualize>true</visualize>
    <topic>/recon/camera</topic>
    <camera> ... </camera>
  </sensor>
  ```
  * **Status:** Correct. The camera sensor specifies `<topic>/recon/camera</topic>`, forcing Gazebo to publish the images on `/recon/camera` (of type `gz.msgs.Image`) rather than the default deep-nested topic.

### 2.2. World Definition (`recon_test_world.sdf`)
* **Location:** [recon_test_world.sdf](file:///home/darkwayne5566/autonomous_recon_uav/ros2_ws/src/recon_f450_description/worlds/recon_test_world.sdf)
* **Sensor Plugin Config:**
  ```xml
  <plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors">
    <render_engine>ogre2</render_engine>
  </plugin>
  ```
  * **Status:** Correct. The world file correctly loads the `gz-sim-sensors-system` plugin. Since the plugin is loaded, the simulation renders camera frames. Testing confirms that Gazebo is publishing frames with format `RGB_INT8` on the topic `/recon/camera` inside the Gazebo environment.

### 2.3. Launch File (`spawn_recon_f450.launch.py`)
* **Location:** [spawn_recon_f450.launch.py](file:///home/darkwayne5566/autonomous_recon_uav/ros2_ws/src/recon_f450_description/launch/spawn_recon_f450.launch.py)
* **Execution Command:**
  ```python
  ExecuteProcess(cmd=["gz", "sim", world_path], output="screen")
  ```
  * **Status:** Correct for starting the GUI and simulator. Note that it runs `gz sim` without the `-r` (run/unpause) flag, meaning it starts in a **paused** state. If not manually unpaused in the GUI, sensors will not publish. However, our checks verified that the simulator is currently unpaused and running.
  * **Missing Component:** The launch file does not launch the ROS 2 to Gazebo bridge nodes (`parameter_bridge` or `image_bridge`) automatically. They must be launched manually or added to the launch file.

### 2.4. Build files (`package.xml`, `CMakeLists.txt`)
* **Locations:** [package.xml](file:///home/darkwayne5566/autonomous_recon_uav/ros2_ws/src/recon_f450_description/package.xml) | [CMakeLists.txt](file:///home/darkwayne5566/autonomous_recon_uav/ros2_ws/src/recon_f450_description/CMakeLists.txt)
* **Status:** Standard installation layout. `package.xml` specifies `ros_gz_sim` as an execution dependency. It would be good practice to also declare `ros_gz_bridge` and `ros_gz_image` here if they are run by this workspace.

---

## 3. Root Cause Analysis

We verified two facts by checking the running processes and system libraries:
1. The Gazebo simulation publishes `/recon/camera` of type `gz.msgs.Image` (using `gz-transport13` from Gazebo Harmonic).
2. Sourcing ROS 2 Humble and checking the library link dependencies of `/opt/ros/humble/lib/ros_gz_bridge/parameter_bridge` shows:
   ```bash
   libignition-transport11.so.11 => /lib/x86_64-linux-gnu/libignition-transport11.so.11
   libignition-msgs8.so.8 => /lib/x86_64-linux-gnu/libignition-msgs8.so.8
   ```

### Primary Reason for Failure: Transport Version Mismatch
The binary ROS 2 bridge package installed from APT (`ros-humble-ros-gz-bridge` / `ros-humble-ros-gz-image`) is compiled against **Gazebo Fortress** (using `ignition-transport11` / `ignition-msgs8`).
Meanwhile, the simulator running on the system is **Gazebo Harmonic**, which uses `gz-transport13` / `gz-msgs10`.

Because `ignition-transport11` and `gz-transport13` use different underlying transport protocols, serialization namespaces (`ign` vs `gz`), and message definitions, **they cannot discover or communicate with each other over the network**. 

When running the bridge:
* The ROS 2 bridge starts up and advertises `/recon/camera [sensor_msgs/msg/Image]` on the ROS 2 DDS network. This is why the topic appears in `ros2 topic list`.
* However, because the bridge is linking against `ignition-transport11`, it is searching for an Ignition topic `/recon/camera`.
* Gazebo Harmonic publishes `/recon/camera` on `gz-transport13`.
* The bridge never discovers or receives the image data from Gazebo. Thus, no frames are bridged to ROS 2, and `ros2 topic hz` times out.

---

## 4. Short Diagnosis & Recommendations

### Summary Diagnosis
The binary version of `ros_gz_bridge`/`ros_gz_image` installed via `apt` is compiled for Gazebo Fortress (`ignition-transport11`), making it incompatible with the running Gazebo Harmonic (`gz-transport13`).

### Recommended Fix
To fix the issue, you must compile `ros_gz` from source in your ROS 2 workspace. Because Gazebo Harmonic is installed on your system, the source build will automatically compile the bridge against the correct libraries (`libgz-transport13.so`).

#### Step-by-Step Resolution:
1. Navigate to your workspace's `src` folder:
   ```bash
   cd ~/autonomous_recon_uav/ros2_ws/src
   ```
2. Clone the `ros_gz` repository (using the `humble` branch):
   ```bash
   git clone https://github.com/gazebosim/ros_gz.git -b humble
   ```
3. Set the environment variable `GZ_VERSION` to `harmonic`:
   ```bash
   export GZ_VERSION=harmonic
   ```
4. Build the workspace using `colcon`:
   ```bash
   cd ~/autonomous_recon_uav/ros2_ws
   colcon build --symlink-install --packages-up-to recon_f450_description ros_gz_bridge ros_gz_image
   ```
5. Sourcing the new workspace setup will override the binary package and load the Harmonic-compatible bridge.

---

## 5. Non-Destructive Commands to Verify the Mismatch

Use the following exact, non-destructive commands to test and inspect the status:

### Command 1: Inspect Bridge Library Linkage
Check if the bridge binary is linked against the old `ignition-transport11` library:
```bash
source /opt/ros/humble/setup.bash && ldd /opt/ros/humble/lib/ros_gz_bridge/parameter_bridge | grep -E "transport|msgs"
```
*(If it outputs `libignition-transport11` instead of `libgz-transport13`, a version mismatch is present.)*

### Command 2: Verify Gazebo Topic Publisher Type
Confirm that Gazebo Harmonic is actively publishing on `/recon/camera` with `gz.msgs.Image`:
```bash
gz topic -i -t /recon/camera
```
*(Verify the publisher address and message type are printed, and check for any active subscribers.)*

### Command 3: Test Local Image Generation
Test if Gazebo can print a single raw message of `/recon/camera` to confirm rendering is functioning:
```bash
gz topic -e -t /recon/camera -n 1
```
*(If it prints binary or header data, Gazebo's camera rendering works correctly.)*
