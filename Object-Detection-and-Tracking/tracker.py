"""SORT (Simple Online and Realtime Tracking) implementation.

SORT tracks detected objects across video frames by combining:
  * a Kalman filter that predicts each object's next position, and
  * IoU (Intersection over Union) association between predicted
    tracks and new detections.

Each object keeps a unique tracking ID while it remains visible
(or briefly occluded, up to ``max_age`` frames).

Reference: Bewley et al., "Simple Online and Realtime Tracking"
(ICIP 2016). This is a clean-room implementation written for this
CodeAlpha internship task; it depends only on NumPy.
"""

from __future__ import annotations

import numpy as np


def bbox_to_measurement(bbox: np.ndarray) -> np.ndarray:
    """Convert [x1, y1, x2, y2] to [cx, cy, area, aspect_ratio]."""
    x1, y1, x2, y2 = bbox
    width = max(x2 - x1, 1e-6)
    height = max(y2 - y1, 1e-6)
    return np.array(
        [(x1 + x2) / 2.0, (y1 + y2) / 2.0, width * height, width / height],
        dtype=float,
    )


def measurement_to_bbox(measurement: np.ndarray) -> np.ndarray:
    """Convert [cx, cy, area, aspect_ratio] back to [x1, y1, x2, y2]."""
    cx, cy, area, aspect = measurement
    area = max(area, 1e-6)
    aspect = max(aspect, 1e-6)
    width = np.sqrt(area * aspect)
    height = area / width
    return np.array(
        [cx - width / 2.0, cy - height / 2.0, cx + width / 2.0, cy + height / 2.0],
        dtype=float,
    )


def iou(box_a: np.ndarray, box_b: np.ndarray) -> float:
    """Intersection over Union of two [x1, y1, x2, y2] boxes."""
    x1 = max(box_a[0], box_b[0])
    y1 = max(box_a[1], box_b[1])
    x2 = min(box_a[2], box_b[2])
    y2 = min(box_a[3], box_b[3])
    intersection = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    area_a = max(0.0, box_a[2] - box_a[0]) * max(0.0, box_a[3] - box_a[1])
    area_b = max(0.0, box_b[2] - box_b[0]) * max(0.0, box_b[3] - box_b[1])
    union = area_a + area_b - intersection
    return intersection / union if union > 0 else 0.0


class KalmanBoxTracker:
    """One tracked object with a constant-velocity Kalman filter.

    State: [cx, cy, area, aspect, vx, vy, v_area]
    """

    _next_id = 1

    def __init__(self, bbox: np.ndarray, label: str = "object"):
        self.id = KalmanBoxTracker._next_id
        KalmanBoxTracker._next_id += 1
        self.label = label
        self.hits = 1
        self.time_since_update = 0
        self.age = 0

        # State transition (constant velocity)
        self.F = np.eye(7)
        for i in range(3):
            self.F[i, i + 4] = 1.0
        # Measurement matrix (observe cx, cy, area, aspect)
        self.H = np.zeros((4, 7))
        for i in range(4):
            self.H[i, i] = 1.0
        # Covariances (standard SORT values)
        self.P = np.eye(7) * 10.0
        self.P[4:, 4:] *= 1000.0
        self.Q = np.eye(7)
        self.Q[4:, 4:] *= 0.01
        self.R = np.eye(4)
        self.R[2:, 2:] *= 10.0

        self.x = np.zeros(7)
        self.x[:4] = bbox_to_measurement(np.asarray(bbox, dtype=float))

    @classmethod
    def reset_ids(cls) -> None:
        cls._next_id = 1

    def predict(self) -> np.ndarray:
        if self.x[6] + self.x[2] <= 0:
            self.x[6] = 0.0
        self.x = self.F @ self.x
        self.P = self.F @ self.P @ self.F.T + self.Q
        self.age += 1
        self.time_since_update += 1
        return measurement_to_bbox(self.x[:4])

    def update(self, bbox: np.ndarray, label: str | None = None) -> None:
        measurement = bbox_to_measurement(np.asarray(bbox, dtype=float))
        innovation = measurement - self.H @ self.x
        s = self.H @ self.P @ self.H.T + self.R
        kalman_gain = self.P @ self.H.T @ np.linalg.inv(s)
        self.x = self.x + kalman_gain @ innovation
        self.P = (np.eye(7) - kalman_gain @ self.H) @ self.P
        self.hits += 1
        self.time_since_update = 0
        if label:
            self.label = label

    def get_bbox(self) -> np.ndarray:
        return measurement_to_bbox(self.x[:4])


class SortTracker:
    """Multi-object tracker: predict, associate by IoU, update."""

    def __init__(
        self,
        max_age: int = 30,
        min_hits: int = 3,
        iou_threshold: float = 0.3,
    ):
        self.max_age = max_age
        self.min_hits = min_hits
        self.iou_threshold = iou_threshold
        self.trackers: list[KalmanBoxTracker] = []
        self.frame_count = 0
        KalmanBoxTracker.reset_ids()

    def update(
        self, detections: list[tuple[np.ndarray, str, float]]
    ) -> list[dict]:
        """Update tracks with this frame's detections.

        Args:
            detections: list of (bbox [x1,y1,x2,y2], label, confidence)

        Returns:
            list of confirmed tracks:
            {"id", "bbox", "label", "confidence", "hits"}
        """
        self.frame_count += 1

        # 1. Predict existing tracks, drop dead ones
        predicted = []
        alive = []
        for tracker in self.trackers:
            predicted.append(tracker.predict())
            if tracker.time_since_update <= self.max_age:
                alive.append(tracker)
        self.trackers = alive
        predicted = [t.get_bbox() for t in self.trackers]

        # 2. Associate detections to tracks by IoU (greedy, best first)
        pairs: list[tuple[float, int, int]] = []
        for det_index, (bbox, _label, _conf) in enumerate(detections):
            for track_index, track_bbox in enumerate(predicted):
                score = iou(np.asarray(bbox, dtype=float), track_bbox)
                if score >= self.iou_threshold:
                    pairs.append((score, det_index, track_index))
        pairs.sort(reverse=True)

        matched_detections: set[int] = set()
        matched_tracks: set[int] = set()
        confidences: dict[int, float] = {}
        for _score, det_index, track_index in pairs:
            if det_index in matched_detections or track_index in matched_tracks:
                continue
            bbox, label, conf = detections[det_index]
            self.trackers[track_index].update(np.asarray(bbox, dtype=float), label)
            confidences[self.trackers[track_index].id] = conf
            matched_detections.add(det_index)
            matched_tracks.add(track_index)

        # 3. Start new tracks for unmatched detections
        for det_index, (bbox, label, conf) in enumerate(detections):
            if det_index not in matched_detections:
                tracker = KalmanBoxTracker(np.asarray(bbox, dtype=float), label)
                self.trackers.append(tracker)
                confidences[tracker.id] = conf

        # 4. Return confirmed, recently-seen tracks
        results = []
        for tracker in self.trackers:
            confirmed = (
                tracker.hits >= self.min_hits
                or self.frame_count <= self.min_hits
            )
            if confirmed and tracker.time_since_update <= 1:
                results.append(
                    {
                        "id": tracker.id,
                        "bbox": tracker.get_bbox(),
                        "label": tracker.label,
                        "confidence": confidences.get(tracker.id, 0.0),
                        "hits": tracker.hits,
                    }
                )
        return results
