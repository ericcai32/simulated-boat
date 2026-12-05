"""Forward navigation updates to the Teensy bridge."""

import math

import rclpy
from geometry_msgs.msg import Vector3
from interface.msg import Waypoint
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import NavSatFix
from std_msgs.msg import UInt8


# instance vars
# each callback assigns instance vars value & calls the ledcallback
# ledcallback calls maths fctn
# maths fctn has if statement to wait for all vars initially then runs


class YulNode(Node):
    def __init__(self):
        super().__init__("yul_node")
        self.serial_publisher = self.create_publisher(UInt8, "yul/led_coordinate", 10)
        self.create_subscription(NavSatFix, "gps", self.gps_callback, 10)
        self.create_subscription(
            Waypoint, "current_waypoint", self.waypoint_callback, 10
        )
        self.create_subscription(Vector3, "imu", self.heading_callback, 10)
        self.gps_long = None
        self.gps_lat = None
        self.way_long = None
        self.way_lat = None
        self.heading = None

    def gps_callback(self, msg):
        self.gps_long = msg.longitude
        self.gps_lat = msg.latitude
        self.led_publish()

    def waypoint_callback(self, msg):
        self.way_long = msg.longitude
        self.way_lat = msg.latitude
        self.led_publish()

    def heading_callback(self, msg):
        self.heading = msg.z
        self.led_publish()

    def led_publish(self):
        code = maths(
            self.gps_long, self.gps_lat, self.way_long, self.way_lat, self.heading
        )
        self.serial_publisher.publish(UInt8(data=code))


def maths(gps_long, gps_lat, way_long, way_lat, heading):
    if None in (gps_long, gps_lat, way_long, way_lat, heading):
        return 9

    meters_per_degree = 111_200
    north = (way_lat - gps_lat) * meters_per_degree
    delta_long = (way_long - gps_long + 180) % 360 - 180
    east = delta_long * meters_per_degree * math.cos(math.radians(gps_lat))
    if math.hypot(north, east) <= 5:
        return 8

    bearing = math.degrees(math.atan2(east, north))
    relative_angle = (bearing - heading) % 360

    return int((relative_angle + 22.5) // 45) % 8


def main(args=None):
    rclpy.init(args=args)
    node = None
    try:
        node = YulNode()
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        if node is not None:
            node.destroy_node()
        rclpy.try_shutdown()
