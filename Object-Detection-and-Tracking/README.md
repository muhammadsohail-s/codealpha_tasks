# Object Detection and Tracking

## Description

A real-time object detection and tracking system created as part of my CodeAlpha internship. Video input is captured with **OpenCV** from a webcam or a video file, objects are detected in every frame with a pre-trained **YOLO** model, and each object is tracked across frames with the **SORT** algorithm. The output displays bounding boxes with class labels, confidence scores and persistent tracking IDs in real time.

![Sample output](sample_output.jpg)

*Sample output from the built-in demo mode: three moving objects detected and tracked with unique IDs.*

## Features

- Real-time video input using OpenCV — webcam or video file
- Pre-trained **YOLO** object detection (Ultralytics, `yolov8n.pt` by default; weights download automatically on first use)
- Every frame processed for detection with bounding boxes drawn on the output
- **SORT object tracking** implemented in this project: Kalman filter motion prediction + IoU association, so each object keeps a unique tracking ID, even through brief occlusions
- Labels, confidence percentages, tracking IDs, FPS and object count displayed in real time
- Save the annotated output as an MP4 video
- Built-in synthetic **demo mode** to test the full tracking pipeline without a webcam or model download
- Unit tests for the tracker (IoU, ID persistence, occlusion, multiple objects)

## Technologies Used

- Python 3
- OpenCV (video capture, drawing, video writing)
- Ultralytics YOLO (pre-trained object detection)
- NumPy
- SORT tracking algorithm (Kalman filter + IoU), implemented in `tracker.py`

## Project Structure

```text
Object-Detection-and-Tracking/
├── main.py            # CLI: webcam / video / demo, drawing, saving output
├── detector.py        # YOLO detector + demo contour detector
├── tracker.py         # SORT tracker (Kalman filter + IoU association)
├── test_tracker.py    # Unit tests for the tracker
├── requirements.txt   # Python dependencies
├── sample_output.jpg  # Sample annotated frame from demo mode
└── README.md          # Project documentation
```

## Installation

```bash
pip install -r requirements.txt
```

## How to Check on Your PC (Step by Step)

1. Download this repository: green **Code** button on GitHub → **Download ZIP**, then right-click the ZIP → **Extract All**.
2. Install Python from [python.org](https://www.python.org/downloads/). During installation, tick **"Add python.exe to PATH"**.
3. Open PowerShell (Windows) or Terminal (Mac/Linux) and go into this folder:

```bash
cd Object-Detection-and-Tracking
pip install -r requirements.txt
```

Wait for the installation to finish. The first time takes a few minutes.

4. First test **demo mode** — no webcam or model download needed:

```bash
python main.py --demo
```

You will see coloured squares moving, each with a tracking ID label. Press **q** to close the window.

5. Now test your **real webcam**:

```bash
python main.py
```

The first run downloads the small YOLO model automatically (internet needed, one time only). Then your webcam opens: stand in front of it and you will see a box around you labelled like `ID 1: person 92%`. Move around — your ID stays the same. Press **q** to quit.

## How to Use

Webcam (real-time):

```bash
python main.py
```

Second webcam:

```bash
python main.py --source 1
```

Video file:

```bash
python main.py --source video.mp4
```

Save the annotated output video:

```bash
python main.py --source video.mp4 --save output.mp4
```

Use a larger, more accurate YOLO model and a higher confidence threshold:

```bash
python main.py --model yolov8s.pt --conf 0.5
```

Demo mode options:

```bash
python main.py --demo
python main.py --demo --save demo_output.mp4 --no-display
```

Run the tests:

```bash
python -m unittest -v
```

Press **q** in the video window to quit.

## Troubleshooting

- **`python is not recognized`:** Python was installed without the PATH option. Reinstall Python and tick **"Add python.exe to PATH"**.
- **Webcam does not open:** allow camera permission (Windows Settings → Privacy → Camera) and close other apps using the camera. Try `--source 1` if you have a second camera.
- **Slow detection:** close heavy apps. The default `yolov8n.pt` model is the fastest; larger models are more accurate but slower.
- **Model download fails:** check your internet connection and run the command again; the weights download automatically on first use.

## How It Works

1. OpenCV captures frames from the webcam or video file.
2. The pre-trained YOLO model detects objects in each frame and returns bounding boxes, class labels and confidence scores.
3. The SORT tracker predicts each existing object's next position with a Kalman filter.
4. New detections are matched to predicted tracks using IoU (Intersection over Union).
5. Matched tracks are updated, unmatched detections start new tracks with new IDs, and tracks that disappear for more than `--max-age` frames are removed.
6. Bounding boxes, labels and tracking IDs are drawn on the frame and displayed in real time.

## Author

Muhammad Sohail

## Internship

CodeAlpha
