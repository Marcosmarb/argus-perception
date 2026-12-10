# Argus Perception

> Work in progress.

ROS 2 perception pipeline that detects and tracks targets in aerial drone video
([VisDrone](https://github.com/VisDrone/VisDrone-Dataset)).

## Demo

https://github.com/user-attachments/assets/8d5daf9d-20a2-4174-9c60-6c4d232a74ef

## Goal

```mermaid
flowchart LR
    pub[video_publisher] -->|"/camera/image_raw <br> sensor_msgs/msg/Image"| det[detector] & ol
    det--> |"/detections <br>vision_msgs/msg/Detection2DArray"| ol[overlay]
    det-.-> |"/detections <br>vision_msgs/msg/Detection2DArray"|  mw[mot_writer]
    ol --> |"/overlay/image <br> sensor_msgs/msg/Image"| rqt_image_view
```

Track IDs travel in `Detection2D.id`. `mot_writer` (dashed) is optional and only
runs when recording tracks for evaluation.

1. Publish a VisDrone sequence as if it were the drone camera.
2. Detect objects with YOLO and publish standard `vision_msgs/Detection2DArray` messages.
3. Track targets with ByteTrack so each one keeps a stable ID.
4. Visualize boxes and IDs.
5. Measure end-to-end latency and tracking quality (HOTA, IDF1).
6. Launch everything with a single command.

## Status

| Component | Status |
|---|---|
| `video_publisher` | Done |
| `detector` | Done |
| `detector` (ByteTrack) | Done |
| `overlay` + launch | Done |
| Latency benchmark | Done |
| Tracking evaluation (TrackEval) | Done |
| `mot_writer` | Done |

## Results

End-to-end latency = time the annotated image is published by `overlay`
minus the `header.stamp` set by `video_publisher` when the frame is published
(JPEG decoding is not included). Median of 3 runs, range in brackets.
First 30 frames of each run discarded as warm-up.

| Camera input | Frames processed | p50 | p95 | p99 |
|---|---|---|---|---|
| 15 FPS | 392–456 / 464 | 56.5 ms (54.8–56.5) | 62.4 ms (62.4–80.8) | 68.7 ms (67.3–98.4) |
| 30 FPS | 374–397 / 464 | 137.3 ms (89.4–158.4) | 217.2 ms (206.7–218.7) | 235.0 ms (222.9–236.1) |

At 30 FPS the detector (~22 Hz) cannot keep up: frames wait in the
subscriber queue (depth 5) and latency grows by up to ~5 frame periods.
Below its throughput (15 FPS) latency is stable.

Setup: VisDrone2019-MOT `uav0000086_00000_v` (464 frames), YOLO11n at
`imgsz=1280` + ByteTrack, `rqt_image_view` running.
Hardware: AMD Ryzen 7 6800HS with Radeon Graphics, NVIDIA RTX 3050 Laptop GPU (4 GB), Windows 11 + WSL2 Ubuntu 24.04.

Reproduce:
`ros2 launch argus_perception argus.launch.py sequence_path:=<seq> loop:=false fps:=15.0 latency_csv:=latency.csv`
then `python3 tools/latency_stats.py latency.csv 30`.

### Tracking quality

Evaluated with [TrackEval](https://github.com/JonathonLuiten/TrackEval) against the
VisDrone ground truth, on the same live 15 FPS runs (frames dropped by the pipeline
count as misses). Persons only: VisDrone `pedestrian` + `people` vs YOLO `person`.
Detections lying mostly inside VisDrone ignored regions (IoA > 0.5) are removed.
Median of 3 runs, range in brackets.

| HOTA | DetA | AssA | IDF1 | MOTA |
|---|---|---|---|---|
| 35.7 (35.1–36.6) | 33.4 (33.0–34.1) | 38.5 (37.6–39.6) | 46.0 (45.1–46.2) | 36.9 (36.5–37.7) |

Detection recall is the bottleneck: DetRe 36.1 vs DetPr 67.0. The COCO-pretrained
YOLO11n misses many of the small, top-down people seen from the drone.
Association is the second issue: 134 track IDs for 79 people (89 ID switches).

Reproduce:
`ros2 launch argus_perception argus.launch.py sequence_path:=<seq> loop:=false fps:=15.0 frame_log:=<run>/frames.csv mot_csv:=<run>/tracks.csv`
then `tools/evaluate.sh <run> [<run> ...]`. The script evaluates `uav0000086_00000_v`
and expects TrackEval in `~/TrackEval` (or set `TRACKEVAL_DIR`).
TrackEval still uses `np.float`/`np.int`/`np.bool`, removed in NumPy 1.24,
so replace them with `float`/`int`/`bool` in your TrackEval copy.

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

Optional launch arguments:

| Argument | Default | Meaning |
|---|---|---|
| `fps` | `30.0` | Camera frame rate |
| `loop` | `true` | Restart the sequence when it ends |
| `model` | `yolo11n.pt` | YOLO weights |
| `latency_csv` | empty (off) | CSV with per-frame end-to-end latency, written by `overlay` |
| `frame_log` | empty (off) | CSV with the frame number of each published stamp, written by `video_publisher` |
| `mot_csv` | empty (off) | CSV with every tracked detection; `mot_writer` only starts when this is set |

## Data

See [data/README.md](data/README.md).

## License

[Apache 2.0](LICENSE)
