import unittest
from unittest.mock import patch

from main import ROOT, load_config, detect
from mock import GPIO
from mock.station import replay


class ReplayTest(unittest.TestCase):
    def setUp(self):
        self.config = load_config()

    def events(self, name):
        frames = replay(ROOT / "scenarios" / (name + ".csv"), self.config)
        return [(e["type"], e["timestamp_ms"]) for e in detect(frames, self.config)]

    def test_one_notification_per_episode(self):
        self.assertEqual(self.events("demo"), [("D1", 1500), ("B5", 2600), ("C5", 8000)])

    def test_reject_misleading_stimuli(self):
        self.assertEqual(self.events("negative"), [])

    @patch("mock.GPIO.input", return_value=GPIO.LOW)
    def test_no_approach_without_motion(self, _input):
        self.assertNotIn(("D1", 1500), self.events("demo"))

    def test_gpio_cleanup(self):
        self.events("demo")
        self.assertIsNone(GPIO.getmode())
