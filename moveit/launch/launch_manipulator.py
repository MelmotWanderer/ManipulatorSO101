import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (IncludeLaunchDescription, RegisterEventHandler,
                            SetEnvironmentVariable)
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from moveit_configs_utils import MoveItConfigsBuilder
import xacro
# Имена подгоните под свой проект
ROBOT_NAME = 'so101_new_calib'
CAMERA_NAME = 'world_camera'
DESC_PKG = 'manipulator_description'
MOVEIT_PKG = 'moveit'
STATE_MACHINE_PKG = 'state_machine'


def generate_launch_description():
    desc_share = get_package_share_directory(DESC_PKG)
    moveit_share = get_package_share_directory(MOVEIT_PKG)
    ros_gz_sim_share = get_package_share_directory('ros_gz_sim')
    camera_file = xacro.process_file(os.path.join(desc_share, 'urdf', 'camera.urdf.xacro')).toxml()
    coke_file = os.path.join(moveit_share, 'obstacles_objects', 'coke', 'model.sdf')
    xacro_file = os.path.join(desc_share, 'urdf', 'robot.urdf.xacro')
    controllers_file = os.path.join(moveit_share, 'config', 'ros2_controllers.yaml')
    controllers_file_moveit = os.path.join(moveit_share, 'config', 'moveit_controllers.yaml')
    use_sim_time = {'use_sim_time': True}

    # Конфигурация MoveIt (robot_description берём из нашего xacro)
    moveit_config = (
        MoveItConfigsBuilder(ROBOT_NAME, package_name=MOVEIT_PKG)
        .robot_description(
            file_path=xacro_file,
            mappings={'controllers_file': controllers_file},
        )
        .robot_description_semantic(file_path=f'config/{ROBOT_NAME}.srdf')
        .robot_description_kinematics(file_path='config/kinematics.yaml')
        .joint_limits(file_path='config/joint_limits.yaml')
        .trajectory_execution(file_path=controllers_file_moveit)
        .planning_pipelines(pipelines=['ompl'])
        .to_moveit_configs()
    )

    gz_resource_path = SetEnvironmentVariable(
        'GZ_SIM_RESOURCE_PATH', os.path.dirname(desc_share) + ":" + os.path.dirname(moveit_share))

    # Gazebo
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ros_gz_sim_share, 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': '-r empty.sdf'}.items(),
    )

    # Публикует модель и TF
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[moveit_config.robot_description, use_sim_time],
    )

    camera_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': camera_file, 'use_sim_time': True}],
        remappings=[('robot_description', 'camera_description')],
        name="camera_state_publisher"
    )

    cam_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        arguments=['--x', '0.94', '--y', '0', '--z', '0.51',
                   '--roll', '0', '--pitch', '0.54', '--yaw', '3.14',
                   '--frame-id', 'base_link',
                   '--child-frame-id', 'stereo_camera_link'],
        parameters=[{'use_sim_time': True}],
    )

    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-topic', 'robot_description', '-name', ROBOT_NAME, '-z', '0'],
        output='screen',
    )

    spawn_camera = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-string', camera_file, '-name', CAMERA_NAME, '-x', '0.94', '-y', '0', '-z', '0.51', '-P', '0.54', '-Y', '3.14'],
        output='screen',
    )

    spawn_coke = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-file', coke_file, '-name', "coke", '-x', '0.44', '-y', '0', '-z', '0'],
        output='screen',
    )

    stereo_image_processing = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('stereo_image_proc'), 'launch', 'stereo_image_proc.launch.py')),
        launch_arguments={'namespace': 'world_camera', 'use_sim_time': 'true', 'approximate_sync' : 'true', 'disparity_range': '240', 'speckle_size' : '129', 'texture_threshold' : '840', 'uniqueness_ratio' : '2.0'}.items(),
    )

    # Время симуляции
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock', '/world_camera/left/image_raw@sensor_msgs/msg/Image[gz.msgs.Image',
                   '/world_camera/right/image_raw@sensor_msgs/msg/Image[gz.msgs.Image',
                   '/world_camera/left/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo',
                   '/world_camera/right/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo'],
        parameters=[{
            'qos_overrides./world_camera/left/camera_info.publisher.durability': 'transient_local',
            'qos_overrides./world_camera/right/camera_info.publisher.durability': 'transient_local',
        }],
        output='screen',
    )

    joint_state_broadcaster = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster', '--controller-manager', '/controller_manager'],
    )
    arm_controller = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['arm_controller', '--controller-manager', '/controller_manager', '--param-file','/home/danil/PycharmProjects/Manipulator9000/moveit/config/ros2_controllers.yaml'],
    )

    after_spawn = RegisterEventHandler(OnProcessExit(
        target_action=spawn_robot, on_exit=[joint_state_broadcaster]))
    after_jsb = RegisterEventHandler(OnProcessExit(
        target_action=joint_state_broadcaster, on_exit=[arm_controller]))

    # MoveIt
    move_group = Node(
        package='moveit_ros_move_group',
        executable='move_group',
        output='screen',
        parameters=[moveit_config.to_dict(), use_sim_time,
                    {'publish_robot_description_semantic': True}],
    )

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        output='screen',
        arguments=['-d', os.path.join(moveit_share, 'config', 'moveit.rviz')],
        parameters=[
            moveit_config.robot_description,
            moveit_config.robot_description_semantic,
            moveit_config.robot_description_kinematics,
            moveit_config.planning_pipelines,
            moveit_config.joint_limits,
            use_sim_time,
        ],
    )
    state_machine = Node(
        package='state_machine',
        executable='launch_machine.py',
    )
    return LaunchDescription([
        gz_resource_path,
        gz_sim,
        robot_state_publisher,
        camera_state_publisher,
        cam_tf,
        bridge,
        spawn_robot,
        spawn_camera,
        spawn_coke,
        after_spawn,
        after_jsb,
        move_group,
        stereo_image_processing,
        state_machine,
        rviz,
    ])