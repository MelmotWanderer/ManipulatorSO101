#!/usr/bin/env python3
import os
import yasmin
from ament_index_python.packages import get_package_share_directory
from yasmin_ros.yasmin_node import YasminNode
from yasmin_viewer import YasminViewerPub
from yasmin_factory import YasminFactory

def launch():
    factory = YasminFactory()
    sm = factory.create_sm_from_file(
        os.path.join(
            get_package_share_directory("state_machine"), "manipulator_machine", "manipulator_machine.xml"
        )
    )
    pub = YasminViewerPub(sm, "manipulator_machine")
    try:
        outcome = sm()
        yasmin.YASMIN_LOG_INFO(outcome)
    except Exception as e:
        yasmin.YASMIN_LOG_WARN(e)
    finally:
        pub.shutdown()
if __name__ == "__main__":
    launch()