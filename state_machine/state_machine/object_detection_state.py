import time

import rclpy
from sensor_msgs.msg import Image
import yasmin
from yasmin import Blackboard, StateMachine
from yasmin_ros import set_ros_loggers, MonitorState
from yasmin_ros.yasmin_node import YasminNode
from yasmin_viewer import YasminViewerPub

class ObjectDetectionState(MonitorState):
    def __init__(self) -> None:
        super().__init__(Image, "world_camera/left/image_raw",
                         ["outcome1", "outcome2"],
                         self.monitor_handler)

    def monitor_handler(self, blackboard: Blackboard, msg: Image) -> str:
        time.sleep(10)
        return "outcome1"

    def configure(self) -> None:
        pass