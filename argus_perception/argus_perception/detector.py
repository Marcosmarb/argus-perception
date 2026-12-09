import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from ultralytics import YOLO
from vision_msgs.msg import Detection2D, Detection2DArray, ObjectHypothesisWithPose
import numpy as np
from rclpy.executors import ExternalShutdownException


class Detector(Node):
    def __init__(self):
        super().__init__('detector')
        self.declare_parameter('model', 'yolo11n.pt')
        self.declare_parameter('conf_threshold', 0.1)
        self.declare_parameter('imgsz', 1280)
        self.declare_parameter('tracker', 'bytetrack.yaml')
        model_path = self.get_parameter('model').value
        self.conf_threshold = self.get_parameter('conf_threshold').value
        self.imgsz = self.get_parameter('imgsz').value
        self.tracker = self.get_parameter('tracker').value

        self.model = YOLO(model_path)
        dummy = np.zeros((720, 1280, 3), dtype=np.uint8)
        for _ in range(5):
            self.model.predict(dummy, imgsz=self.imgsz, verbose=False)
        self.get_logger().info('Warm-up done')
        self.bridge = CvBridge()
        self.publisher = self.create_publisher(Detection2DArray, 'detections', 10)
        self.subscription = self.create_subscription(
            Image, 'camera/image_raw', self.on_image, qos_profile_sensor_data)
        self.get_logger().info(
            f'Detector ready: model={model_path}, conf={self.conf_threshold}, '
            f'imgsz={self.imgsz}, tracker={self.tracker}')

    def on_image(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        result = self.model.track(
            frame, persist=True, tracker=self.tracker,
            conf=self.conf_threshold, imgsz=self.imgsz, verbose=False)[0]

        boxes = result.boxes
        if boxes.id is not None:
            track_ids = boxes.id.int().tolist()
        else:
            track_ids = [None] * len(boxes)

        out = Detection2DArray()
        out.header = msg.header
        for xywh, cls, conf, track_id in zip(boxes.xywh.tolist(), boxes.cls.tolist(),
                                             boxes.conf.tolist(), track_ids):
            det = Detection2D()
            det.header = msg.header
            det.id = str(track_id) if track_id is not None else ''
            det.bbox.center.position.x = xywh[0]
            det.bbox.center.position.y = xywh[1]
            det.bbox.size_x = xywh[2]
            det.bbox.size_y = xywh[3]
            hyp = ObjectHypothesisWithPose()
            hyp.hypothesis.class_id = result.names[int(cls)]
            hyp.hypothesis.score = conf
            det.results.append(hyp)
            out.detections.append(det)
        self.publisher.publish(out)


def main():
    rclpy.init()
    node = Detector()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
