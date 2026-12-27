import time

import rclpy

import yasmin
from yasmin import Blackboard, State, StateMachine
from yasmin_ros import set_ros_loggers
from yasmin_ros.yasmin_node import YasminNode
from yasmin_viewer import YasminViewerPub

class PlanningMoveToAreaState(State):
    def __init__(self) -> None:
        super().__init__(["outcome1", "outcome2"])
    def configure(self) -> None:
        pass
    def execute(self, blackboard: Blackboard) -> str:
        return "outcome1"