from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import TimerAction, RegisterEventHandler
from launch.event_handlers import OnProcessExit


def generate_launch_description():
    joint_state_broadcaster_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=[
            "joint_state_broadcaster",
            "--controller-manager",
            "/controller_manager",
            "--controller-manager-timeout",
            "40",
            "--switch-timeout",  # Critical for activation phase
            "30"  # Time to wait for controller switching
        ],
    )

    wheel_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=[
            "wheel_controller",
            "--controller-manager",
            "/controller_manager",
            "--controller-manager-timeout",
            "40",
            "--switch-timeout",
            "30"
        ],
    )
    
    # Delay spawners to ensure hardware interface is ready
    delayed_joint_state_spawner = TimerAction(
        period=5.0,  # Wait 5 seconds after launch
        actions=[joint_state_broadcaster_spawner]
    )
    
    # Chain wheel controller to start after joint_state_broadcaster loads
    delayed_wheel_spawner = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=joint_state_broadcaster_spawner,
            on_exit=[wheel_controller_spawner],
        )
    )

    return LaunchDescription([
        delayed_joint_state_spawner,
        delayed_wheel_spawner,
    ])
