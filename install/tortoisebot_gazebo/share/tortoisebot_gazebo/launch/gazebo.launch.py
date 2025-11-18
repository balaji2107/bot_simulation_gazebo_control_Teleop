import os
from launch import LaunchDescription
from launch.substitutions import LaunchConfiguration # <-- Add LaunchConfiguration
# from ros_gz_bridge.actions import RosGzBridge # <-- New/Essential Import
from launch_ros.actions import Node
from launch.actions import ExecuteProcess
from launch.actions import TimerAction
from launch.substitutions import Command
from launch.actions import IncludeLaunchDescription
from ament_index_python.packages import get_package_share_directory
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution


def generate_launch_description():
    world_file = os.path.join(
        get_package_share_directory('tortoisebot_gazebo'),
        'worlds',
        'empty_world.world'
    )
    urdf_file = os.path.join(
        get_package_share_directory('tortoisebot_description'),
        'urdf',
        'tortoisebot.urdf'
    )

    pkg_ros_gz_sim=get_package_share_directory('ros_gz_sim')

    robot_description = {"robot_description": open(urdf_file).read()}

    start_gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
        PathJoinSubstitution([pkg_ros_gz_sim,'launch','gz_sim.launch.py'])
        ),
        launch_arguments={'gz_args': f' {world_file} -r','on_exit_shutdown':'true'}.items(),
    
    )

    # 2️⃣ Publish robot state (URDF and TF)
    robot_state_publisher_node = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        parameters=[robot_description, {"use_sim_time": True}],
        output="screen"
    )

    spawn_entity_node = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-topic', 'robot_description', '-name', 'tortoisebot','-z','2'],
        output='screen'
    )
    
    bridge_cmd_vel = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='bridge_cmd_vel',
        arguments=[
            '/cmd_vel@geometry_msgs/msg/Twist@gz.msgs.Twist'
        ],
        output='screen'
    )


    # teleop_node = Node(
    #     package='teleop_twist_keyboard',
    #     executable='teleop_twist_keyboard',
    #     name='teleop_twist_keyboard',
    #     prefix='xterm -e',
    #     remappings=[
    #         ('cmd_vel', '/cmd_vel') 
    #     ], 
    #     output='screen'
    # )
    


    return LaunchDescription([
        start_gazebo,
        robot_state_publisher_node,
        spawn_entity_node,
        bridge_cmd_vel,
    ])
