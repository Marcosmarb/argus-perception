import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image


class Detector(Node):
    def __init__(self):
        super().__init__('detector')
        self.subscription = self.create_subscription(
            Image, 'camera/image_raw', self.on_image, qos_profile_sensor_data)
        self.get_logger().info('Detector ready, waiting for images')

    def on_image(self, msg):
        self.get_logger().info(
            f'Image {msg.width}x{msg.height}, stamp {msg.header.stamp.sec}')


def main():
    rclpy.init()
    node = Detector()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()