"""Object detection backends for the CodeAlpha tracking task.

Primary backend: a pre-trained YOLO model (Ultralytics), which
downloads its weights automatically on first use, for example
``yolov8n.pt`` (small and fast) or ``yolov8s.pt`` (more accurate).

A lightweight colour/contour detector is also included for the
built-in synthetic demo, so the tracking pipeline can be tested
without downloading model weights or using a webcam.
"""

from __future__ import annotations

import numpy as np


class YoloDetector:
    """Pre-trained YOLO object detector (Ultralytics)."""

    def __init__(self, model_path: str = "yolov8n.pt", confidence: float = 0.4):
        try:
            from ultralytics import YOLO
        except ImportError as exc:
            raise ImportError(
                "Ultralytics is not installed. Run:\n"
                "    pip install -r requirements.txt\n"
                "or test the pipeline first with:  python main.py --demo"
            ) from exc
        self.model = YOLO(model_path)
        self.confidence = confidence
        self.class_names = self.model.names

    def detect(self, frame: np.ndarray) -> list[tuple[np.ndarray, str, float]]:
        """Detect objects in one frame.

        Returns a list of (bbox [x1, y1, x2, y2], label, confidence).
        """
        results = self.model.predict(
            frame, conf=self.confidence, verbose=False
        )[0]
        detections = []
        for box in results.boxes:
            x1, y1, x2, y2 = (float(v) for v in box.xyxy[0].tolist())
            label = self.class_names[int(box.cls[0])]
            confidence = float(box.conf[0])
            detections.append(
                (np.array([x1, y1, x2, y2], dtype=float), label, confidence)
            )
        return detections


class ContourDetector:
    """Simple moving-object detector for the synthetic demo.

    Finds bright coloured shapes on a dark background using OpenCV
    thresholding and contours. It exists so the SORT tracking
    pipeline can be demonstrated and tested anywhere; real-world
    detection uses :class:`YoloDetector`.
    """

    def __init__(self, min_area: int = 800):
        import cv2

        self.cv2 = cv2
        self.min_area = min_area

    def detect(self, frame: np.ndarray) -> list[tuple[np.ndarray, str, float]]:
        cv2 = self.cv2
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        _, mask = cv2.threshold(gray, 60, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(
            mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        detections = []
        for contour in contours:
            if cv2.contourArea(contour) < self.min_area:
                continue
            x, y, w, h = cv2.boundingRect(contour)
            # Label by the dominant colour inside the box
            patch = frame[y : y + h, x : x + w]
            blue, green, red = (float(patch[:, :, i].mean()) for i in range(3))
            label = max(
                [("red object", red), ("green object", green), ("blue object", blue)],
                key=lambda item: item[1],
            )[0]
            detections.append(
                (
                    np.array([x, y, x + w, y + h], dtype=float),
                    label,
                    0.95,
                )
            )
        return detections
