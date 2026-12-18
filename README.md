# new_simu_ros2

ROS 2 (`ament_cmake`) and Gazebo simulation workspace migrating the **DART** 2-axis camera turret, joystick controller, OpenCV crosshair overlay, and 22-balloon aerial target arena from ROS 1 to ROS 2.

---

## Architecture Overview

```mermaid
flowchart LR
    JOY["Joystick (/joy)"] --> J2C["joy_to_command_ros2.py (100 Hz)"]
    J2C -->|"/position_controller1/command (Yaw)"| GAZ["Gazebo (new_simu.world + camera_turret.urdf)"]
    J2C -->|"/position_controller2/command (Pitch)"| GAZ
    GAZ -->|"/camera1/image_raw"| OVL["camera_overlay.py (OpenCV Crosshair)"]
    OVL -->|"/camera1/image_with_crosshair"| VIEW["OpenCV Preview Window"]
    GAZ -->|"/gazebo/model_states"| DEL["delete.py (DeleteEntity when x > 7.5)"]
```

---

## Repository Structure

| Path | Language / Framework | Responsibility |
| :--- | :--- | :--- |
| `camera-turret/CMakeLists.txt` & `package.xml` | CMake / `ament_cmake` | Primary ROS 2 package manifest and build rules. |
| `camera-turret/launch/joy_to_command.launch.py` | Python (ROS 2 Launch) | Launches Gazebo with `new_simu.world`, spawns `camera_turret.urdf`, starts `robot_state_publisher`, `camera_node`, `camera_overlay.py`, and `joy_to_command_ros2.py`. |
| `camera-turret/src/camera_node.cpp` | C++ (`rclcpp`) | ROS 2 joystick listener node (`joy_topic` → `command_topic`). |
| `camera-turret/scripts/joy_to_command_ros2.py` | Python (`rclpy`) | 100 Hz smoothed joystick-to-turret controller (`SMOOTH_FACTOR=0.1`, yaw/pitch clamped to `±2.0`) publishing `Float64` commands to `/position_controller1/command` and `/position_controller2/command`. |
| `camera-turret/scripts/camera_overlay.py` | Python (`rclpy`, `cv_bridge`, OpenCV) | Subscribes to `/camera1/image_raw`, draws a green centered crosshair, displays an OpenCV window, and republishes `/camera1/image_with_crosshair`. |
| `camera-turret/scripts/delete.py` | Python (`rclpy`, `gazebo_msgs`) | Monitors `/gazebo/model_states` and removes non-static models (excluding `ground_plane` and `camera_turret`) whose `x` coordinate exceeds `7.5` via `/gazebo/delete_entity`. |
| `camera-turret/scripts/bullet.py` | Python (`rospy` — legacy ROS 1) | Spawns and launches `models/bullet/model.sdf` along the current turret yaw/pitch on joystick button press (`buttons[0]`). |
| `camera-turret/urdf/camera_turret.urdf` | URDF | 2-axis camera turret robot description. |
| `camera-turret/worlds/new_simu.world` | Gazebo SDF | Simulation arena world file. |
| `camera-turret/models/` | SDF Models | 7 models: `small`, `medium`, and `big` red/blue target balloons plus `bullet`. |
| `camera_turret/22_ball_simu/` | Python & Bash | 22 moving-balloon scripts and `new_balloons_simu.sh` launcher. |

---

## Requirements

- **ROS 2** (e.g., Humble) with `ament_cmake`, `rclcpp`, `rclpy`, `sensor_msgs`, `std_msgs`, `gazebo_ros`, `gazebo_msgs`, `robot_state_publisher`, `cv_bridge`, and `launch_ros`
- **Gazebo** & **OpenCV** (`python3-opencv`)

---

## Build & Run

1. Place the packages inside a ROS 2 workspace (`~/ros2_ws/src/`) and update the hardcoded URDF/world paths inside `camera-turret/launch/joy_to_command.launch.py` if your username or workspace path differs from `/home/erim/ros2_ws`.
2. Build and source the workspace:
   ```bash
   cd ~/ros2_ws
   colcon build
   source install/setup.bash
   ```
3. Launch the simulation:
   ```bash
   ros2 launch camera-turret joy_to_command.launch.py
   ```
4. Optionally run the boundary cleanup node:
   ```bash
   ros2 run camera-turret delete.py
   ```

---

## Migration Notes

- `joy_to_command_ros2.py`, `camera_overlay.py`, `delete.py`, `camera_node.cpp`, and `joy_to_command.launch.py` use native **ROS 2** APIs (`rclpy`/`rclcpp`).
- `camera-turret/scripts/bullet.py` and the `camera_turret/22_ball_simu/` scripts still import ROS 1 `rospy` and require porting to `rclpy` before running natively in ROS 2.
