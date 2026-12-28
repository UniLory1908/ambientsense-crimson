import io
import struct
import unittest
from unittest.mock import MagicMock, Mock, patch

from main import ROOT, detect, load_config, record_frames
from mock import GPIO
from mock.raw import raw_frames
from src.sensors.station import live_frames, pi_frames


class TestAcquisition(unittest.TestCase):
    def setUp(self):
        self.config = load_config()

    def test_raw_signals_to_event(self):
        frames = raw_frames(ROOT / "scenarios/d1_raw.csv", self.config)
        events = detect(frames, self.config, "D1")
        self.assertEqual([(e["type"], e["timestamp_ms"]) for e in events], [("D1", 1240)])

    def test_gpio_released_after_replay(self):
        list(raw_frames(ROOT / "scenarios/d1_raw.csv", self.config))
        self.assertIsNone(GPIO.getmode())

    def test_echo_timeout_is_unknown(self):
        frames = list(raw_frames(ROOT / "scenarios/d1_raw.csv", self.config))
        self.assertIsNone(frames[-1].cm)

    def test_capture_feature_csv(self):
        file = io.StringIO()
        frames = raw_frames(ROOT / "scenarios/d1_raw.csv", self.config)
        list(record_frames(frames, file))
        self.assertIn("1240,1,63.46,0.0,0.5,0", file.getvalue())

    def test_no_default_microphone(self):
        self.config["sensors"]["audio_device"] = None
        with self.assertRaises(ValueError):
            next(pi_frames(self.config))

    @patch("src.sensors.station.ThreadPoolExecutor")
    @patch("src.sensors.station.time.monotonic", side_effect=[0, 0, .020, .060, .180])
    def test_expired_range_is_not_reused(self, clock, executor):
        worker = executor.return_value.__enter__.return_value
        worker.submit.return_value.result.return_value = (.010, 110)
        station = Mock()
        station.read_frame.side_effect = lambda ms, cm: cm
        frames = live_frames(station, self.config["sensors"])
        self.addCleanup(frames.close)
        self.assertEqual([next(frames) for _ in range(4)], [None, 110, 110, None])

    @patch("src.sensors.station.time.sleep")
    @patch("src.sensors.station.ThreadPoolExecutor")
    @patch("src.sensors.station.time.monotonic", side_effect=[0, 0, .1, .2, .3, .4])
    def test_pi_loop_with_simulated_peripherals(self, clock, executor, sleep):
        self.config["sensors"]["audio_device"] = 2
        self.config["sensors"]["block_samples"] = 1
        self.addCleanup(GPIO.cleanup)
        worker = executor.return_value.__enter__.return_value
        worker.submit.return_value.result.side_effect = [
            (.01, 230), (.11, 150), (.21, 60), (.31, 60)]
        audio = Mock()
        stream = audio.RawInputStream.return_value
        silence = (bytes(8), False)
        impulse = (struct.pack("=ii", -1800000000, 0), False)
        stream.read.side_effect = [silence, silence, silence, silence, impulse]
        smbus = MagicMock()
        bus = smbus.SMBus.return_value.__enter__.return_value
        rest = [0, 0, 0, 0, 64, 0]
        bus.read_i2c_block_data.side_effect = [rest] * 4 + [[0, 0, 0, 0, 96, 0]]
        modules = {"RPi": Mock(GPIO=GPIO), "RPi.GPIO": GPIO,
                   "sounddevice": audio, "smbus2": smbus}
        with patch.dict("sys.modules", modules):
            frames = pi_frames(self.config)
            try:
                next(frames)
                GPIO.simulate_input(11, 1)
                samples = [next(frames) for _ in range(4)]
            finally:
                frames.close()
        events = list(detect(samples, self.config, "D1"))
        self.assertEqual([e["timestamp_ms"] for e in events], [400])

    @patch("src.sensors.station.time.sleep")
    @patch("src.sensors.station.live_frames")
    def test_pi_input_closes_devices_on_error(self, live, sleep):
        self.config["sensors"]["audio_device"] = 2
        audio = Mock()
        smbus = MagicMock()
        live.side_effect = OSError("Unplugged")
        modules = {"RPi": Mock(GPIO=GPIO), "RPi.GPIO": GPIO,
                   "sounddevice": audio, "smbus2": smbus}
        with patch.dict("sys.modules", modules):
            with self.assertRaises(OSError):
                next(pi_frames(self.config))
        audio.RawInputStream.return_value.close.assert_called_once()
        smbus.SMBus.return_value.__exit__.assert_called_once()
        self.assertIsNone(GPIO.getmode())
