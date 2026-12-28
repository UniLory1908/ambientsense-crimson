import unittest
from main import load_config
from src.detection.c5 import LightLeftOn
from src.frame import Frame


class LightTest(unittest.TestCase):
    def run_trace(self, motion=False, distance=260, lux=350, step=1000):
        detector = LightLeftOn(load_config()["C5"])
        return [t for t in range(0, 6000, step)
                if detector.update(Frame(t, motion, distance, 0, 0, lux))]

    def test_stable_empty_zone(self):
        self.assertEqual(self.run_trace(), [4000])

    def test_motion(self):
        self.assertEqual(self.run_trace(motion=True), [])

    def test_stationary_person(self):
        self.assertEqual(self.run_trace(distance=60), [])

    def test_timeout_is_unknown(self):
        self.assertEqual(self.run_trace(distance=None), [])

    def test_dark_room(self):
        self.assertEqual(self.run_trace(lux=20), [])

    def test_stale_data(self):
        self.assertEqual(self.run_trace(step=2000), [])
