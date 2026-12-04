# Argus Perception

> Work in progress.

ROS 2 perception pipeline that detects and tracks targets in aerial drone video
([VisDrone](https://github.com/VisDrone/VisDrone-Dataset)).

## Goal

```
video_publisher ──► detector (YOLO + ByteTrack) ──► overlay ──► rqt_image_view
   sensor_msgs/Image     vision_msgs/Detection2DArray      annotated image
                         (track ID in Detection2D.id)
```

1. Publish a VisDrone sequence as if it were the drone camera.
2. Detect objects with YOLO and publish standard `vision_msgs/Detection2DArray` messages.
3. Track targets with ByteTrack so each one keeps a stable ID.
4. Visualize boxes and IDs.
5. Measure FPS, end-to-end latency and, if time allows, tracking metrics (MOTA/HOTA).
6. Launch everything with a single command.

## Status

| Component | Status |
|---|---|
| `video_publisher` | Done |
| `detector` | Done |
| `detector` (ByteTrack) | Done |
| `overlay` + launch | Done |
| Benchmarks | Planned |

## Results

No results yet. All numbers in this section will come from real measurements
on the hardware listed below.

## Requirements

- Ubuntu 24.04 (tested on WSL2)
- ROS 2 Jazzy
- Python 3.12

## Installation

Clone into the `src/` folder of a colcon workspace and install the ROS dependencies:

_If you have never used rosdep_ 

```bash
sudo apt install python3-rosdep && sudo rosdep init && rosdep update
```

```bash
mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
git clone https://github.com/Marcosmarb/argus-perception.git
cd ~/ros2_ws
rosdep install --from-paths src --ignore-src -y
```

YOLO and ByteTrack come from [Ultralytics](https://docs.ultralytics.com), which is not a ROS package.
Install it in a virtual environment that can still see the ROS Python packages.
`numpy<2` keeps `cv_bridge` working and `setuptools<80` keeps `colcon` working:

```bash
python3 -m venv --system-site-packages ~/venvs/argus
source ~/venvs/argus/bin/activate
pip install "numpy<2" "setuptools<80" ultralytics
```

Build:

```bash
cd ~/ros2_ws
colcon build --packages-select argus_perception
```

## Quick start

Download a VisDrone2019-MOT sequence (see [data/README.md](data/README.md)), then in a new terminal:

```bash
source /opt/ros/jazzy/setup.bash
source ~/venvs/argus/bin/activate
source ~/ros2_ws/install/setup.bash
ros2 launch argus_perception argus.launch.py sequence_path:=<path/to/sequence>
```

This starts `video_publisher`, `detector` (YOLO + ByteTrack) and `overlay`, and opens
`rqt_image_view` on `/overlay/image` with boxes and track IDs.

Optional launch arguments: `fps` (default `30.0`) and `model` (default `yolo11n.pt`).

## Data

See [data/README.md](data/README.md).

## License

[Apache 2.0](LICENSE)
