import time

import rclpy

import yasmin
from yasmin import Blackboard, State, StateMachine
from yasmin_ros import set_ros_loggers
from yasmin_ros.yasmin_node import YasminNode
from yasmin_viewer import YasminViewerPub
from registry import register

class ManipulatorMachine():
    def __init__(self, states) -> None:
        self._states = states
        machine = StateMachine(outcome=["end"])
        machine.add_state(create_state("EntryState"))
