"""Tests for the SORT tracker. Run with: python -m unittest -v

These tests need only NumPy — no webcam, OpenCV window or YOLO
weights — because they feed synthetic detections to the tracker.
"""

import unittest

import numpy as np

from tracker import SortTracker, iou


def box(x, y, size=80):
    return np.array([x, y, x + size, y + size], dtype=float)


class TestIoU(unittest.TestCase):
    def test_identical_boxes(self):
        self.assertAlmostEqual(iou(box(0, 0), box(0, 0)), 1.0)

    def test_no_overlap(self):
        self.assertEqual(iou(box(0, 0), box(500, 500)), 0.0)

    def test_partial_overlap(self):
        score = iou(box(0, 0, 100), box(50, 0, 100))
        self.assertGreater(score, 0.3)
        self.assertLess(score, 0.4)


class TestSortTracker(unittest.TestCase):
    def test_moving_object_keeps_same_id(self):
        tracker = SortTracker(min_hits=1)
        ids = set()
        for frame in range(20):
            tracks = tracker.update([(box(50 + frame * 5, 100), "person", 0.9)])
            self.assertEqual(len(tracks), 1)
            ids.add(tracks[0]["id"])
        self.assertEqual(len(ids), 1)

    def test_two_objects_get_different_ids(self):
        tracker = SortTracker(min_hits=1)
        tracks = []
        for frame in range(10):
            tracks = tracker.update(
                [
                    (box(50 + frame * 4, 80), "person", 0.9),
                    (box(600 - frame * 4, 320), "car", 0.85),
                ]
            )
        self.assertEqual(len(tracks), 2)
        self.assertEqual(len({t["id"] for t in tracks}), 2)
        self.assertEqual({t["label"] for t in tracks}, {"person", "car"})

    def test_brief_occlusion_keeps_id(self):
        tracker = SortTracker(max_age=10, min_hits=1)
        first_id = None
        for frame in range(10):
            tracks = tracker.update([(box(100 + frame * 5, 100), "person", 0.9)])
            first_id = tracks[0]["id"]
        for _ in range(5):  # object hidden for 5 frames
            tracker.update([])
        tracks = tracker.update([(box(175, 100), "person", 0.9)])
        self.assertEqual(tracks[0]["id"], first_id)

    def test_new_object_gets_new_id(self):
        tracker = SortTracker(min_hits=1)
        for frame in range(5):
            tracker.update([(box(50 + frame * 3, 50), "person", 0.9)])
        tracks = tracker.update(
            [
                (box(65, 50), "person", 0.9),
                (box(700, 400), "dog", 0.8),
            ]
        )
        self.assertEqual(len({t["id"] for t in tracks}), 2)


if __name__ == "__main__":
    unittest.main()
