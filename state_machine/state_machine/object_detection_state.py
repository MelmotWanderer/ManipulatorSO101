import time

import rclpy
from sensor_msgs.msg import Image
import yasmin
from yasmin import Blackboard, StateMachine
from yasmin_ros import set_ros_loggers, MonitorState
from yasmin_ros.yasmin_node import YasminNode
from yasmin_viewer import YasminViewerPub
from cv_bridge import CvBridge
import cv2

class ObjectDetectionState(MonitorState):
    def __init__(self) -> None:
        super().__init__(Image, "world_camera/left/image_raw",
                         ["outcome1", "outcome2"],
                         self.monitor_handler,
                         msg_queue=10,
                         timeout=10)
        self._bridge = CvBridge()

    def monitor_handler(self, blackboard: Blackboard, msg: Image) -> str:
        image = self._bridge.imgmsg_to_cv2(msg, "bgr8")
        cv2.imshow("image", image)
        cv2.waitKey(1)
        return "outcome1"

    def configure(self) -> None:
        pass