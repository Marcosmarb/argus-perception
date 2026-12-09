import rclpy
from rclpy.node import Node
from rclpy.time import Time
from vision_msgs.msg import Detection2DArray
from rclpy.executors import ExternalShutdownException



class MotWriter(Node):
    def __init__(self):
        super().__init__('mot_writer')
        self.declare_parameter('output_csv', '')
        output_csv = self.get_parameter('output_csv').value
        if not output_csv:
            self.get_logger().error('Parameter "output_csv" is required')
            raise SystemExit(1)
        self.csv_file = open(output_csv, 'w')
        self.csv_file.write('stamp_ns,id,cx,cy,w,h,score,class\n')
        self.create_subscription(Detection2DArray, 'detections', self.on_detections, 10)
        self.get_logger().info(f'Writing tracks to {output_csv}')

    def on_detections(self, msg):
        stamp_ns = Time.from_msg(msg.header.stamp).nanoseconds
        for det in msg.detections:
            if det.id:
                cx = det.bbox.center.position.x
                cy = det.bbox.center.position.y
                w = det.bbox.size_x
                h = det.bbox.size_y
                score = det.results[0].hypothesis.score if det.results else 0.0
                class_id = det.results[0].hypothesis.class_id if det.results else ''
                self.csv_file.write(f'{stamp_ns},{det.id},{cx},{cy},{w},{h},{score},{class_id}\n')
            
        self.csv_file.flush()

def main():
    rclpy.init()
    node = MotWriter()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
