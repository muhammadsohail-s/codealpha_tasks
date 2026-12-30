"""Object Detection and Tracking — CodeAlpha internship task.

Real-time object detection with a pre-trained YOLO model (OpenCV
video input from a webcam or a video file) combined with SORT
object tracking. Every object is drawn with a bounding box, its
class label, confidence and a persistent tracking ID.

Examples:
    python main.py                          # webcam (camera 0)
    python main.py --source 1               # second webcam
    python main.py --source video.mp4       # video file
    python main.py --source video.mp4 --save output.mp4
    python main.py --model yolov8s.pt --conf 0.5
    python main.py --demo                   # synthetic demo, no webcam/model needed
    python main.py --demo --save demo_output.mp4 --no-display

Press "q" in the video window to quit.
"""

from __future__ import annotations

import argparse
import sys
import time

import numpy as np

from detector import ContourDetector, YoloDetector
from tracker import SortTracker

# Distinct BGR colours, cycled by tracking ID
COLORS = [
    (80, 220, 100), (60, 160, 255), (255, 180, 60), (220, 90, 200),
    (90, 220, 230), (120, 120, 255), (180, 255, 120), (255, 120, 160),
]


def draw_tracks(frame: np.ndarray, tracks: list[dict], fps: float) -> np.ndarray:
    """Draw bounding boxes, labels, tracking IDs and FPS on a frame."""
    import cv2

    for track in tracks:
        x1, y1, x2, y2 = (int(v) for v in track["bbox"])
        color = COLORS[track["id"] % len(COLORS)]
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        label = f"ID {track['id']}: {track['label']}"
        if track["confidence"]:
            label += f" {track['confidence']:.0%}"
        (text_w, text_h), _ = cv2.getTextSize(
            label, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 2
        )
        cv2.rectangle(
            frame, (x1, max(0, y1 - text_h - 10)), (x1 + text_w + 8, y1),
            color, -1,
        )
        cv2.putText(
            frame, label, (x1 + 4, max(text_h + 2, y1 - 5)),
            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (15, 18, 16), 2, cv2.LINE_AA,
        )
    cv2.putText(
        frame, f"FPS: {fps:.1f}  Objects: {len(tracks)}", (12, 26),
        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA,
    )
    return frame


def synthetic_frame(frame_index: int, width: int = 960, height: int = 540):
    """Generate a demo frame with three moving coloured objects."""
    import cv2

    frame = np.full((height, width, 3), 28, dtype=np.uint8)
    for x in range(0, width, 80):  # background grid
        cv2.line(frame, (x, 0), (x, height), (42, 46, 44), 1)
    for y in range(0, height, 80):
        cv2.line(frame, (0, y), (width, y), (42, 46, 44), 1)

    objects = [
        # (colour BGR, size, start x, start y, velocity x, velocity y)
        ((60, 60, 230), 90, 40, 90, 3.2, 0.9),       # red, left -> right
        ((70, 200, 80), 75, 830, 380, -2.8, -0.8),   # green, right -> left
        ((230, 150, 50), 65, 450, 30, 0.9, 2.2),     # blue, top -> bottom
    ]
    for color, size, start_x, start_y, vx, vy in objects:
        x = int(start_x + vx * frame_index)
        y = int(start_y + vy * frame_index)
        # Bounce inside the frame so objects stay visible
        span_x, span_y = width - size, height - size
        x = abs((x % (2 * span_x)) - span_x) if span_x else 0
        y = abs((y % (2 * span_y)) - span_y) if span_y else 0
        cv2.rectangle(frame, (x, y), (x + size, y + size), color, -1)
        cv2.rectangle(frame, (x, y), (x + size, y + size), (240, 240, 240), 2)
    return frame


def run(args: argparse.Namespace) -> int:
    try:
        import cv2
    except ImportError:
        print(
            "OpenCV is not installed. Run:\n    pip install -r requirements.txt",
            file=sys.stderr,
        )
        return 1

    tracker = SortTracker(
        max_age=args.max_age, min_hits=3, iou_threshold=0.3
    )
    writer = None
    capture = None

    if args.demo:
        detector = ContourDetector()
        total_frames = args.frames
        print("Demo mode: synthetic moving objects + SORT tracking.")
    else:
        try:
            detector = YoloDetector(args.model, confidence=args.conf)
        except ImportError as exc:
            print(exc, file=sys.stderr)
            return 1
        source: int | str = (
            int(args.source) if str(args.source).isdigit() else args.source
        )
        capture = cv2.VideoCapture(source)
        if not capture.isOpened():
            print(f"Could not open video source: {args.source}", file=sys.stderr)
            return 1
        total_frames = None
        print(f"Detecting with {args.model} on source: {args.source}")

    frame_index = 0
    fps = 0.0
    try:
        while True:
            start = time.time()
            if args.demo:
                if frame_index >= total_frames:
                    break
                frame = synthetic_frame(frame_index)
            else:
                ok, frame = capture.read()
                if not ok:
                    break

            detections = detector.detect(frame)
            tracks = tracker.update(detections)
            elapsed = max(time.time() - start, 1e-6)
            fps = 0.9 * fps + 0.1 * (1.0 / elapsed) if fps else 1.0 / elapsed
            frame = draw_tracks(frame, tracks, fps)

            if args.save:
                if writer is None:
                    height, width = frame.shape[:2]
                    writer = cv2.VideoWriter(
                        args.save,
                        cv2.VideoWriter_fourcc(*"mp4v"),
                        30.0,
                        (width, height),
                    )
                writer.write(frame)
            if args.snapshot and frame_index == min(45, args.frames // 2):
                cv2.imwrite(args.snapshot, frame)
                print(f"Saved snapshot: {args.snapshot}")

            if not args.no_display:
                cv2.imshow("Object Detection and Tracking (q to quit)", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
            frame_index += 1
    finally:
        if capture is not None:
            capture.release()
        if writer is not None:
            writer.release()
        try:
            cv2.destroyAllWindows()
        except cv2.error:
            pass  # headless OpenCV build has no window support

    print(f"Processed {frame_index} frames.")
    if args.save:
        print(f"Saved output video: {args.save}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Real-time object detection (YOLO) and tracking (SORT)"
    )
    parser.add_argument(
        "--source", default="0",
        help="Webcam index (0, 1, ...) or path to a video file",
    )
    parser.add_argument(
        "--model", default="yolov8n.pt",
        help="Pre-trained YOLO model (downloaded automatically on first use)",
    )
    parser.add_argument(
        "--conf", type=float, default=0.4, help="Detection confidence threshold"
    )
    parser.add_argument(
        "--max-age", type=int, default=30,
        help="Frames a track survives without a detection (occlusion)",
    )
    parser.add_argument("--save", help="Save the annotated output to this MP4 file")
    parser.add_argument(
        "--demo", action="store_true",
        help="Synthetic demo: no webcam or model weights needed",
    )
    parser.add_argument(
        "--frames", type=int, default=180, help="Demo length in frames"
    )
    parser.add_argument("--snapshot", help="Save a mid-demo frame as an image")
    parser.add_argument(
        "--no-display", action="store_true",
        help="Do not open a video window (useful with --save)",
    )
    return run(parser.parse_args(argv))


if __name__ == "__main__":
    sys.exit(main())
