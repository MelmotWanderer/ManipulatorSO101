import time

import rclpy

import yasmin
from yasmin import Blackboard, State, StateMachine
from yasmin_ros import set_ros_loggers
from yasmin_ros.yasmin_node import YasminNode
from yasmin_viewer import YasminViewerPub

from registry import register

@register
class EntryState(State):
    def execute(self) -> str:
        return "entry"