import unittest

from main import ROOT, detect, load_config
from mock.station import replay
from src.detection.c5 import REQUIRED, Detector
from src.frame import Frame

# Fixed values keep these tests independent of tuning in config.json.
CONFIG = {
    "label": "Light left on",
    "lux_on": 150,
    "lux_off": 100,
    "light_stable_ms": 2000,
    "baseline_cm": 300,
    "baseline_tolerance_cm": 20,
    "empty_ms": 30000,
    "max_unknown_ms": 1000,
}
STEP_MS = 500


class TestC5(unittest.TestCase):
    def setUp(self):
        self.detector = Detector(dict(CONFIG))

    def sample(self, ms, lux=300, cm=300, motion=False):
        return self.detector.update(Frame(ms, motion, cm, 0, 0, lux))

    def hold(self, start, end, **readings):
        """Repeat the same readings from start to end inclusive. Return the event times."""
        return [ms for ms in range(start, end + 1, STEP_MS) if self.sample(ms, **readings)]

    # Positive cases

    def test_light_on_in_empty_room(self):
        self.assertEqual(self.hold(0, 35000), [30000])

    def test_person_leaves_with_light_on(self):
        self.assertEqual(self.hold(0, 9500, cm=90, motion=True), [])
        self.assertEqual(self.hold(10000, 45000), [40000])

    def test_report_only_once_per_episode(self):
        self.assertEqual(self.hold(0, 120000), [30000])

    def test_light_off_then_on_rearms(self):
        self.assertEqual(self.hold(0, 31000), [30000])
        self.assertEqual(self.hold(31500, 34500, lux=20), [])
        # The room stayed empty, so only the light must become stable again.
        self.assertEqual(self.hold(35000, 80000), [37000])

    def test_person_returning_rearms(self):
        for presence in ({"motion": True}, {"cm": 90}):
            with self.subTest(presence=presence):
                self.setUp()
                self.assertEqual(self.hold(0, 31000), [30000])
                self.assertEqual(self.hold(31500, 34500, **presence), [])
                self.assertEqual(self.hold(35000, 80000), [65000])

    def test_reading_beyond_baseline_is_clear(self):
        self.assertEqual(self.hold(0, 35000, cm=380), [30000])

    # Negative cases

    def test_empty_dark_room(self):
        self.assertEqual(self.hold(0, 60000, lux=20), [])

    def test_person_moving_in_the_beam(self):
        self.assertEqual(self.hold(0, 60000, cm=90, motion=True), [])

    def test_still_person_in_the_beam(self):
        self.assertEqual(self.hold(0, 60000, cm=90), [])

    def test_motion_outside_the_beam(self):
        self.assertEqual(self.hold(0, 60000, motion=True), [])

    def test_distance_always_unknown(self):
        self.assertEqual(self.hold(0, 60000, cm=None), [])

    def test_brief_flash_in_dark_empty_room(self):
        self.assertEqual(self.hold(0, 39500, lux=20), [])
        self.assertEqual(self.hold(40000, 41000, lux=400), [])
        self.assertEqual(self.hold(41500, 60000, lux=20), [])

    # Boundaries

    def test_empty_time_is_inclusive(self):
        self.sample(0)
        self.assertFalse(self.sample(29999))
        self.assertTrue(self.sample(30000))

    def test_beam_tolerance_boundary(self):
        self.sample(0, cm=280)
        self.assertTrue(self.sample(30000, cm=280))
        self.setUp()
        self.sample(0, cm=279.9)
        self.assertFalse(self.sample(30000, cm=279.9))

    def test_short_dropouts_are_tolerated(self):
        self.hold(0, 10000)
        self.assertFalse(self.sample(10300, cm=None))
        self.assertFalse(self.sample(10700, cm=None))
        self.assertEqual(self.hold(11000, 20000), [])
        self.assertFalse(self.sample(20500, cm=None))
        self.assertEqual(self.hold(21000, 35000), [30000])

    def test_dropout_at_limit_is_tolerated(self):
        self.sample(0)
        self.sample(500, cm=None)
        self.sample(1000)
        self.assertTrue(self.sample(30000))

    def test_long_dropout_restarts_the_window(self):
        self.assertEqual(self.hold(0, 10000), [])
        self.assertEqual(self.hold(10500, 12000, cm=None), [])
        self.assertEqual(self.hold(12500, 45000), [42500])

    def test_long_dropout_seen_only_when_echo_returns(self):
        self.sample(0)
        self.sample(500, cm=None)
        self.sample(1001)
        self.assertFalse(self.sample(31000))
        self.assertTrue(self.sample(31001))

    def test_long_dropout_does_not_rearm(self):
        self.assertEqual(self.hold(0, 31000), [30000])
        self.assertEqual(self.hold(31500, 40000, cm=None), [])
        self.assertEqual(self.hold(40500, 80000), [])

    def test_unknown_distance_after_presence_is_not_empty(self):
        self.sample(0, motion=True)
        self.sample(500, cm=None)
        self.sample(1000)
        self.assertFalse(self.sample(30500))
        self.assertTrue(self.sample(31000))

    def test_light_stability_decides_when_room_was_already_empty(self):
        self.assertEqual(self.hold(0, 39500, lux=20), [])
        self.sample(40000)
        self.assertFalse(self.sample(41999))
        self.assertTrue(self.sample(42000))

    def test_light_stays_on_between_thresholds(self):
        self.sample(0, lux=150)
        self.assertEqual(self.hold(500, 35000, lux=101), [30000])

    def test_light_stays_off_between_thresholds(self):
        self.sample(0, lux=100)
        self.assertEqual(self.hold(500, 35000, lux=149), [])

    def test_light_turns_off_at_lower_threshold(self):
        self.hold(0, 29000)
        self.sample(29500, lux=100)
        self.assertEqual(self.hold(30000, 35000, lux=120), [])

    # Configuration

    def test_missing_parameter_is_named(self):
        for name in sorted(REQUIRED):
            with self.subTest(name=name):
                config = {key: value for key, value in CONFIG.items() if key != name}
                with self.assertRaisesRegex(KeyError, name):
                    Detector(config)

    def test_light_thresholds_must_be_ordered(self):
        for lux_off in (150, 151):
            with self.subTest(lux_off=lux_off), self.assertRaises(ValueError):
                Detector({**CONFIG, "lux_off": lux_off})

    def test_project_config_is_complete(self):
        self.assertLessEqual(REQUIRED | {"label"}, load_config()["C5"].keys())


class TestC5Replay(unittest.TestCase):
    def timestamps(self, name):
        config = {**load_config(), "C5": CONFIG}
        frames = replay(ROOT / "scenarios" / name, config)
        return [event["timestamp_ms"] for event in detect(frames, config, "C5")]

    def test_two_episodes(self):
        self.assertEqual(self.timestamps("c5.csv"), [75000, 122000])

    def test_misleading_stimuli(self):
        self.assertEqual(self.timestamps("c5_negative.csv"), [])
