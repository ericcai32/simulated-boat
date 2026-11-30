"""Matteus's project. Use no_go_band_node.py as a reference."""

import rclpy
from geometry_msgs.msg import Vector3
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import Int32


class MatteusNode(Node):
    def __init__(self):
        super().__init__("matteus_node")
        self.publisher = self.create_publisher(Int32, "roll_state", 10)
        self.create_subscription(Vector3, "imu", self.imu_callback, 10)

    def imu_callback(self, msg):
        self.publisher.publish(Int32(data=self.calculate_roll_state(msg.x)))

    @staticmethod
    def calculate_roll_state(roll_angle):
        """
        Determines the roll state based on the inputed roll angle

        Returns 0 if roll state is "Normal"
        Returns 1 if roll state is "Warning"
        Returns 2 if roll state is "Critical"

        Paramater roll_angle: The boat's roll angle (in degrees) relative to the water.
        Negative values indicate port-side rolling.
        Precondition: roll_angle is an int or float
        """
        assert isinstance(roll_angle, int) or isinstance(roll_angle, float)
        if (roll_angle > -25) and (roll_angle < 25):
            return 0
        elif (-35 < roll_angle <= -25) or (25 <= roll_angle < 35):
            return 1
        else:
            return 2


def main(args=None):
    rclpy.init(args=args)
    node = None
    try:
        node = MatteusNode()
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        if node is not None:
            node.destroy_node()
        rclpy.try_shutdown()
