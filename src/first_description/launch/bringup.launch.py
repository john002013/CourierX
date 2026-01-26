from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription, RegisterEventHandler, TimerAction
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    # Get package directories
    pkg_share = get_package_share_directory('first_description')
    
    # Path to URDF/Xacro file
    urdf_file = os.path.join(pkg_share, 'urdf', 'main.urdf.xacro')
    with open(urdf_file, 'r') as infp:
        robot_description = infp.read()
    
    # Robot state publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description, 'use_sim_time': True}]
    )
    
    # Start Ignition Gazebo (NOT gazebo_ros!)
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(get_package_share_directory('ros_gz_sim'), 
                        'launch', 'gz_sim.launch.py')
        ]),
        launch_arguments={
            'gz_args': '-r -v 4 empty.sdf'  # -r starts unpaused, -v 4 is verbose
        }.items()
    )
    
    # Spawn robot in Ignition Gazebo
    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-topic', 'robot_description', 
                   '-name', 'your_robot',
                   '-allow_renaming', 'true'],
        output='screen'
    )
    
    # Controller spawners
    joint_state_broadcaster_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=[
            "joint_state_broadcaster",
            "--controller-manager", "/controller_manager"
        ],
    )

    wheel_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=[
            "wheel_controller",
            "--controller-manager", "/controller_manager"
        ],
    )
    
    # Delay controller spawning
    delayed_joint_state_spawner = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=spawn_entity,
            on_exit=[TimerAction(
                period=3.0,  # Wait 3 seconds after spawn
                actions=[joint_state_broadcaster_spawner]
            )]
        )
    )
    
    delayed_wheel_spawner = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=joint_state_broadcaster_spawner,
            on_exit=[wheel_controller_spawner]
        )
    )

    return LaunchDescription([
        robot_state_publisher,
        gazebo,
        spawn_entity,
        delayed_joint_state_spawner,
        delayed_wheel_spawner,
    ])
