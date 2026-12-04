from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            'sequence_path', description='Folder with VisDrone .jpg frames'),
        DeclareLaunchArgument('fps', default_value='30.0'),
        DeclareLaunchArgument('model', default_value='yolo11n.pt'),
        Node(package='argus_perception', executable='video_publisher',
             parameters=[{'sequence_path': LaunchConfiguration('sequence_path'),
                          'fps': LaunchConfiguration('fps')}]),
        Node(package='argus_perception', executable='detector',
             parameters=[{'model': LaunchConfiguration('model')}]),
        Node(package='argus_perception', executable='overlay'),
        Node(package='rqt_image_view', executable='rqt_image_view',
             arguments=['/overlay/image']),
    ])