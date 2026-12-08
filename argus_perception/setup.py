from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'argus_perception'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='marcos',
    maintainer_email='marcosmarb92@gmail.com',
    description='ROS 2 perception pipeline for aerial drone video (VisDrone)',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'video_publisher = argus_perception.video_publisher:main',
            'detector = argus_perception.detector:main',
            'overlay = argus_perception.overlay:main',
            'mot_writer = argus_perception.mot_writer:main',
        ],
    },
)
