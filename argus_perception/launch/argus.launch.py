from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, TimerAction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch.conditions import IfCondition
from launch.substitutions import PythonExpression


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            'sequence_path', description='Folder with VisDrone .jpg frames'),
        DeclareLaunchArgument('fps', default_value='30.0'),
        DeclareLaunchArgument('model', default_value='yolo11n.pt'),
        DeclareLaunchArgument('latency_csv', default_value=''),
        DeclareLaunchArgument('loop', default_value='true'),
        DeclareLaunchArgument('frame_log', default_value=''),
        DeclareLaunchArgument('mot_csv', default_value=''),
        TimerAction(period=15.0, actions=[
            Node(package='argus_perception', executable='video_publisher',
                 parameters=[{'sequence_path': LaunchConfiguration('sequence_path'),
                              'fps': LaunchConfiguration('fps'),
                              'loop': LaunchConfiguration('loop'),
                              'frame_log': LaunchConfiguration('frame_log')
                              }]),
        ]),
        Node(package='argus_perception', executable='detector',
             parameters=[{'model': LaunchConfiguration('model')}]),
        Node(package='argus_perception', executable='overlay',
             parameters=[{'latency_csv': LaunchConfiguration('latency_csv')}]),
        Node(package='argus_perception', executable='mot_writer',
             parameters=[{'output_csv': LaunchConfiguration('mot_csv')}],
             condition=IfCondition(PythonExpression(
                 ["'", LaunchConfiguration('mot_csv'), "' != ''"]))),
        Node(package='rqt_image_view', executable='rqt_image_view',
             arguments=['/overlay/image']),
    ])