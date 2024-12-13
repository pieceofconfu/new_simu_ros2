#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Joy
from std_msgs.msg import Float64

# Global variables for the controller
current_yaw = 0.0
current_pitch = 0.0
target_yaw = 0.0
target_pitch = 0.0

# Maximum speed for control
MAX_YAW = 2.0  # Maximum yaw value (+2 and -2)
MAX_PITCH = 2.0  # Maximum pitch value (+2 and -2)

# Smooth transition factor (this makes the movement smoother)
SMOOTH_FACTOR = 0.1  # Between 0 and 1, closer to 0 means slower, 1 means instant response


class JoyToCommandNode(Node):
    def __init__(self):
        super().__init__('joy_to_command')

        # Publishers for yaw and pitch
        self.pub_yaw = self.create_publisher(Float64, '/position_controller1/command', 10)
        self.pub_pitch = self.create_publisher(Float64, '/position_controller2/command', 10)

        # Subscriber for joystick input
        self.subscription = self.create_subscription(
            Joy,
            'joy',
            self.joy_callback,
            10
        )

        self.get_logger().info("Joystick to turret command node started.")

        # Start the control loop timer
        self.create_timer(0.01, self.control_loop)  # 100 Hz control loop

    def joy_callback(self, msg):
        """
        Callback to process joystick input and set target yaw and pitch.
        """
        global target_yaw, target_pitch

        # Only update if joystick is being moved
        if msg.axes[0] != 0.0 or msg.axes[1] != 0.0:
            target_yaw = max(min(msg.axes[0], MAX_YAW), -MAX_YAW)  # Horizontal axis (yaw)
            target_pitch = max(min(-msg.axes[1], MAX_PITCH), -MAX_PITCH)  # Vertical axis (pitch)

    def control_loop(self):
        """
        Main control loop for smooth motion.
        """
        global current_yaw, current_pitch, target_yaw, target_pitch

        # Smooth transition from current to target yaw and pitch
        current_yaw += (target_yaw - current_yaw) * SMOOTH_FACTOR
        current_pitch += (target_pitch - current_pitch) * SMOOTH_FACTOR

        # Publish the commands
        self.pub_yaw.publish(Float64(data=current_yaw))
        self.pub_pitch.publish(Float64(data=current_pitch))

        self.get_logger().info(f"Yaw: {current_yaw:.2f}, Pitch: {current_pitch:.2f}")


def main(args=None):
    rclpy.init(args=args)

    # Initialize the node
    node = JoyToCommandNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("Node stopped by user.")
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

