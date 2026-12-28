import unittest
from main import load_config
from src.detection.b5 import Typing
from src.frame import Frame


class TypingTest(unittest.TestCase):
    def burst(self, audio, vibration, step=200):
        detector = Typing(load_config()["B5"])
        return [t for t in range(0, 5 * step, step)
                if detector.update(Frame(t, False, 60, audio, vibration, 50))]

    def test_repeated_keys(self):
        self.assertEqual(self.burst(.2, .08), [600])

    def test_recorded_audio_only(self):
        self.assertEqual(self.burst(.2, 0), [])

    def test_too_slow(self):
        self.assertEqual(self.burst(.2, .08, 500), [])

    def test_strong_knocks(self):
        self.assertEqual(self.burst(.8, .4), [])
