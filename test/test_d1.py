import unittest
from main import load_config
from src.detection.d1 import ApproachKnock
from src.frame import Frame


class ApproachTest(unittest.TestCase):
    def setUp(self):
        self.detector = ApproachKnock(load_config()["D1"])

    def approach(self):
        for t, distance in [(0, 210), (500, 140), (1000, 60)]:
            self.detector.update(Frame(t, True, distance, 0, 0, 50))

    def test_inclusive_deadline(self):
        self.approach()
        self.assertTrue(self.detector.update(Frame(3000, False, 60, .8, .4, 50)))

    def test_late_knock(self):
        self.approach()
        self.assertFalse(self.detector.update(Frame(3001, False, 60, .8, .4, 50)))

    def test_clap_after_approach(self):
        self.approach()
        self.assertFalse(self.detector.update(Frame(1200, False, 60, .8, 0, 50)))

    def test_knock_first(self):
        self.assertFalse(self.detector.update(Frame(0, True, 60, .8, .4, 50)))
