from pathlib import Path

import cv2
from cv_bridge import CvBridge
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from rclpy.time import Time
from rclpy.executors import ExternalShutdownException


class VideoPublisher(Node):
    def __init__(self):
        super().__init__('video_publisher')

        self.declare_parameter('sequence_path', '')
        self.declare_parameter('fps', 30.0)
        self.declare_parameter('loop', True)
        self.declare_parameter('frame_id', 'camera')
        self.declare_parameter('frame_log', '')

        sequence_path = self.get_parameter('sequence_path').value
        fps = self.get_parameter('fps').value
        self.loop = self.get_parameter('loop').value
        self.frame_id = self.get_parameter('frame_id').value
        self.frame_log_path = self.get_parameter('frame_log').value
        self.frame_log = open(self.frame_log_path, 'w') if self.frame_log_path else None
        if self.frame_log:
            self.frame_log.write('stamp_ns,frame\n')
        self.frames = sorted(Path(sequence_path).glob('*.jpg'))
        if not self.frames:
            self.get_logger().error(f'No .jpg frames found in "{sequence_path}"')
            raise SystemExit(1)

        self.bridge = CvBridge()
        self.index = 0
        self.publisher = self.create_publisher(Image, 'camera/image_raw', 10)
        self.create_timer(1.0 / fps, self.publish_frame)

        self.get_logger().info(f'Publishing {len(self.frames)} frames at {fps} FPS')

    def publish_frame(self):
        if self.index >= len(self.frames):
            if self.loop:
                self.index = 0
            else:
                return

        image = cv2.imread(str(self.frames[self.index]))
        msg = self.bridge.cv2_to_imgmsg(image, encoding='bgr8')
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = self.frame_id
        if self.frame_log:
            stamp_ns = Time.from_msg(msg.header.stamp).nanoseconds
            self.frame_log.write(f'{stamp_ns},{int(self.frames[self.index].stem)}\n')
            self.frame_log.flush()
        self.publisher.publish(msg)
        self.index += 1


def main():
    rclpy.init()
    node = VideoPublisher()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
