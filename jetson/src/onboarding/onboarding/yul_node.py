"""Forward navigation updates to the Teensy bridge."""

import rclpy
from geometry_msgs.msg import Vector3
from interface.msg import Waypoint
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import NavSatFix
from std_msgs.msg import String


class YulNode(Node):
    def __init__(self):
        super().__init__("yul_node")
        self.serial_publisher = self.create_publisher(String, "yul/serial_update", 10) # create publisher to send string msgs on /yul/serial_update topic
        self.create_subscription(NavSatFix, "gps", self.gps_callback, 10) #node subscribes to /gps and calls gps_callback each time subscriber (/gps) gets a msg
        self.create_subscription(
            Waypoint, "current_waypoint", self.waypoint_callback, 10 # same as the /gps sub but for /current_waypoint and calls waypoint_callback
        )
        self.create_subscription(Vector3, "imu", self.heading_callback, 10) # same as previous 2 but for /imu and calls heading_callback
    
    #  callbacks turn the incoming ROS messages / subscriber msgs from serial to text for the Teensy bridge when it looks into my /yul/serial_update topic
    def gps_callback(self, msg):
        update = f"GPS,{msg.latitude:.8f},{msg.longitude:.8f}" #convert serial to normal stuff
        self.serial_publisher.publish(String(data=update)) # publish the normal stuff on my topic

    def waypoint_callback(self, msg):
        update = f"Waypoint,{msg.latitude:.8f},{msg.longitude:.8f}"
        self.serial_publisher.publish(String(data=update))

    def heading_callback(self, msg):
        self.serial_publisher.publish(String(data=f"Heading,{msg.z!r}")) #takes the z 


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
