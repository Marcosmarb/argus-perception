import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from ultralytics import YOLO
from vision_msgs.msg import Detection2D, Detection2DArray, ObjectHypothesisWithPose


class Detector(Node):
    def __init__(self):
        super().__init__('detector')
        self.declare_parameter('model', 'yolo11n.pt')
        self.declare_parameter('conf_threshold', 0.25)
        self.model = YOLO(self.get_parameter('model').value)
        self.conf_threshold = self.get_parameter('conf_threshold').value

        self.bridge = CvBridge()
        self.publisher = self.create_publisher(Detection2DArray, 'detections', 10)
        self.subscription = self.create_subscription(
            Image, 'camera/image_raw', self.on_image, qos_profile_sensor_data)
        self.get_logger().info('Detector ready, waiting for images')
        

    def on_image(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        result = self.model(frame, conf=self.conf_threshold, verbose=False)[0]

        out = Detection2DArray()
        out.header = msg.header
        for xywh, cls, conf in zip(result.boxes.xywh.tolist(),
                                   result.boxes.cls.tolist(),
                                   result.boxes.conf.tolist()):
            det = Detection2D()
            det.header = msg.header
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
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()