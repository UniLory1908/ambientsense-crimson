import unittest

from main import ROOT, detect, load_config
from mock.station import replay
from src.detection.d1 import Detector
from src.frame import Frame


class TestD1(unittest.TestCase):
    def setUp(self):
        self.config = load_config()["D1"]
        self.detector = Detector(self.config)

    def sample(self, ms, cm=60, motion=False, audio=0, vibration=0):
        frame = Frame(ms, motion, cm, audio, vibration, 100)
        return self.detector.update(frame)

    def approach(self, motion=True):
        self.sample(0, 210)
        self.sample(500, 140, motion)
        self.sample(1000, 60)

    def knock(self, ms):
        return self.sample(ms, audio=0.8, vibration=0.4)

    def test_approach_then_knock(self):
        self.approach()
        self.assertTrue(self.knock(1300))

    def test_approach_without_knock(self):
        self.approach()
        self.assertFalse(self.sample(1300))

    def test_knock_without_approach(self):
        self.assertFalse(self.knock(100))

    def test_moving_object_without_pir(self):
        self.approach(motion=False)
        self.assertFalse(self.knock(1200))

    def test_motion_at_constant_distance(self):
        self.sample(0, 60, True)
        self.sample(500, 60, True)
        self.assertFalse(self.knock(1000))

    def test_one_sudden_distance_change_is_not_an_approach(self):
        self.sample(0, 210)
        self.sample(500, 60, True)
        self.sample(1000, 60)
        self.assertFalse(self.knock(1200))

    def test_backing_away_breaks_the_approach(self):
        self.sample(0, 210)
        self.sample(300, 120, True)
        self.sample(600, 170, True)
        self.sample(900, 60)
        self.assertFalse(self.knock(1200))

    def test_small_range_fluctuation_is_tolerated(self):
        self.sample(0, 210)
        self.sample(300, 130, True)
        self.sample(600, 132)
        self.sample(900, 60)
        self.assertTrue(self.knock(1200))

    def test_approach_window_expires(self):
        self.config["approach_ms"] = 999
        self.approach()
        self.assertFalse(self.knock(1200))

    def test_minimum_drop_and_near_boundary(self):
        self.sample(0, 160)
        self.sample(500, 120, True)
        self.sample(1000, 80)
        self.assertTrue(self.sample(1100, 80, audio=0.65, vibration=0.30))

    def test_short_drop_is_rejected(self):
        self.sample(0, 139)
        self.sample(500, 100, True)
        self.sample(1000, 60)
        self.assertFalse(self.knock(1100))

    def test_long_idle_period_before_person_approaches(self):
        self.sample(0, 210)
        self.sample(2400, 210)
        self.sample(2800, 140, True)
        self.sample(3200, 60)
        self.assertTrue(self.knock(3500))

    def test_outside_near_zone(self):
        self.sample(0, 240)
        self.sample(500, 140, True)
        self.sample(1000, 81)
        self.assertFalse(self.sample(1200, 81, audio=0.8, vibration=0.4))

    def test_impact_on_arrival_is_too_early(self):
        self.sample(0, 210)
        self.sample(500, 140, True)
        self.assertFalse(self.sample(1000, 60, audio=0.8, vibration=0.4))

    def test_peak_thresholds_are_independent(self):
        for audio, vibration in [(0.64, 0.4), (0.8, 0.29)]:
            with self.subTest(audio=audio, vibration=vibration):
                self.detector = Detector(self.config)
                self.approach()
                self.assertFalse(self.sample(1200, audio=audio, vibration=vibration))

    def test_audio_does_not_carry_over_to_next_approach(self):
        self.approach()
        self.sample(1200, audio=0.9)
        self.sample(1210, 220)
        self.sample(1230, 140, True)
        self.sample(1250, 60)
        self.assertFalse(self.sample(1270, vibration=0.4))

    def test_impact_before_arrival_is_ignored(self):
        self.sample(0, 210)
        self.sample(500, 140, True, 0.9, 0.5)
        self.sample(1000, 60)
        self.assertFalse(self.sample(1020))

    def test_clap_only(self):
        self.approach()
        self.assertFalse(self.sample(1300, audio=0.9))

    def test_vibration_only(self):
        self.approach()
        self.assertFalse(self.sample(1300, vibration=0.5))

    def test_gentle_arm_contact(self):
        self.approach()
        self.assertFalse(self.sample(1300, audio=0.2, vibration=0.12))

    def test_audio_first_at_pairing_limit(self):
        self.approach()
        self.sample(1300, audio=0.8)
        self.assertTrue(self.sample(1380, vibration=0.4))

    def test_vibration_first(self):
        self.approach()
        self.sample(1300, vibration=0.4)
        self.assertTrue(self.sample(1330, audio=0.8))

    def test_unrelated_peaks(self):
        self.approach()
        self.sample(1300, audio=0.8)
        self.assertFalse(self.sample(1381, vibration=0.4))

    def test_leave_or_lose_echo_before_knock(self):
        for distance in (None, 150):
            with self.subTest(distance=distance):
                self.detector = Detector(self.config)
                self.approach()
                self.sample(1200, distance)
                self.assertFalse(self.knock(1400))

    def test_knock_at_deadline(self):
        self.approach()
        self.assertTrue(self.knock(3000))

    def test_knock_after_deadline(self):
        self.approach()
        self.assertFalse(self.knock(3001))

    def test_report_only_once_per_approach(self):
        self.approach()
        self.knock(1300)
        self.assertFalse(self.knock(1500))


class TestD1Replay(unittest.TestCase):
    def timestamps(self, name):
        config = load_config()
        frames = replay(ROOT / "scenarios" / name, config)
        return [event["timestamp_ms"] for event in detect(frames, config, "D1")]

    def test_two_independent_visits(self):
        self.assertEqual(self.timestamps("d1.csv"), [1240, 4750])

    def test_misleading_stimuli(self):
        self.assertEqual(self.timestamps("d1_negative.csv"), [])
