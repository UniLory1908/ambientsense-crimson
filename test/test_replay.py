import unittest
from unittest.mock import Mock, patch

from main import ROOT, detect, load_config
from mock import GPIO
from mock.station import MockOLED, replay
from src.frame import Frame


class ReplayTest(unittest.TestCase):
    def setUp(self):
        self.config = load_config()
        self.path = ROOT / "scenarios/demo.csv"

    def test_feature_mapping(self):
        frames = list(replay(self.path, self.config))
        self.assertEqual(frames[1], Frame(250, True, 160, .1, .02, 80))

    def test_blank_range_is_unknown(self):
        frames = list(replay(self.path, self.config))
        self.assertIsNone(frames[2].cm)

    def test_gpio_cleanup(self):
        list(replay(self.path, self.config))
        self.assertIsNone(GPIO.getmode())

    def test_oled_records_message(self):
        display = MockOLED()
        with patch("builtins.print"):
            display.show("Test", 300)
        self.assertEqual(display.messages, [("Test", 300)])

    def test_single_track_receives_frames_in_order(self):
        frames = list(replay(self.path, self.config))
        for code in ("D1", "D2", "C5"):
            with self.subTest(code=code):
                detector = Mock()
                detector.update.side_effect = [False, True, False, False]
                with patch.dict("main.DETECTORS", {code: lambda config: detector}, clear=True):
                    events = list(detect(frames, self.config, code))
                self.assertEqual([(e["type"], e["timestamp_ms"]) for e in events],
                                 [(code, 250)])
