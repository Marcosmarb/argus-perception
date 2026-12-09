import cv2
from cv_bridge import CvBridge
from message_filters import Subscriber, TimeSynchronizer
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from vision_msgs.msg import Detection2DArray
from rclpy.time import Time
from rclpy.executors import ExternalShutdownException



class Overlay(Node):
    def __init__(self):
        super().__init__('overlay')
        self.bridge = CvBridge()
        self.publisher = self.create_publisher(
            Image, 'overlay/image', qos_profile_sensor_data)
        image_sub = Subscriber(
            self, Image, 'camera/image_raw', qos_profile=qos_profile_sensor_data)
        det_sub = Subscriber(self, Detection2DArray, 'detections')
        self.sync = TimeSynchronizer([image_sub, det_sub], queue_size=30)
        self.sync.registerCallback(self.on_pair)
        self.latencies_ms = []
        self.declare_parameter('latency_csv', '')
        csv_path = self.get_parameter('latency_csv').value
        self.csv_file = open(csv_path, 'w') if csv_path else None
        if self.csv_file:
            self.csv_file.write('stamp_ns,latency_ms,num_detections\n')
        self.get_logger().info('Overlay ready')

    def on_pair(self, image_msg, det_msg):
        frame = self.bridge.imgmsg_to_cv2(image_msg, desired_encoding='bgr8')
        for det in det_msg.detections:
            cx = det.bbox.center.position.x
            cy = det.bbox.center.position.y
            w, h = det.bbox.size_x, det.bbox.size_y
            x1, y1 = int(cx - w / 2), int(cy - h / 2)
            x2, y2 = int(cx + w / 2), int(cy + h / 2)
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            label = f'ID {det.id}' if det.id else det.results[0].hypothesis.class_id
            cv2.putText(frame, label, (x1, y1 - 4),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        out = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        out.header = image_msg.header
        self.publisher.publish(out)
        latency = self.get_clock().now() - Time.from_msg(image_msg.header.stamp)
        self.latencies_ms.append(latency.nanoseconds / 1e6)
        if self.csv_file:
            stamp_ns = Time.from_msg(image_msg.header.stamp).nanoseconds
            self.csv_file.write(
                f'{stamp_ns},{latency.nanoseconds / 1e6:.2f},{len(det_msg.detections)}\n')
            self.csv_file.flush()
        if len(self.latencies_ms) == 100:
            lat = sorted(self.latencies_ms)
            self.get_logger().info(
                f'Latency over {len(lat)} frames: mean={sum(lat) / len(lat):.1f} ms, '
                f'p50={lat[49]:.1f} ms, p95={lat[94]:.1f} ms, max={lat[-1]:.1f} ms')
            self.latencies_ms.clear()


def main():
    rclpy.init()
    node = Overlay()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
