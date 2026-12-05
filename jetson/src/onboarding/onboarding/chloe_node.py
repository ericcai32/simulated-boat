"""Chloe's project. Use no_go_band_node.py as a reference."""

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import Int32, UInt8


def rudder_status(angle_goal, angle_received, angle_previous):
    error = abs(angle_goal - angle_received)
    movement = abs(angle_received - angle_previous)

    if error > 5 and movement < 1:
        status = 1
    else:
        status = 0

    return status


class ChloeNode(Node):
    def __init__(self):
        super().__init__("rudder_status")
        # TODO: add your publishers, subscriptions, and project logic.
        self.publisher = self.create_publisher(UInt8, "rudder_status", 10)
        self.create_subscription(
            Int32, "received_rudder_angle", self.received_callback, 10
        )
        self.create_subscription(Int32, "rudder_angle", self.desired_callback, 10)
        self.previous_angle = None
        self.current_angle = None
        self.desired_angle = None

    def desired_callback(self, msg):
        self.desired_angle = msg.data

    def received_callback(self, msg):
        self.previous_angle = self.current_angle
        self.current_angle = msg.data

        if self.previous_angle is not None and self.current_angle is not None:
            self.publisher.publish(
                UInt8(
                    data=rudder_status(
                        self.desired_angle, self.current_angle, self.previous_angle
                    )
                )
            )


def main(args=None):
    rclpy.init(args=args)
    node = None
    try:
        node = ChloeNode()
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        if node is not None:
            node.destroy_node()
        rclpy.try_shutdown()
