import struct
import unittest
from unittest.mock import Mock, call, patch

from main import load_config
from mock import GPIO
from src.sensors.gpio import Presence
from src.sensors.mpu6050 import Accelerometer
from src.sensors.inmp441 import Microphone


class TestPresence(unittest.TestCase):
    def setUp(self):
        self.clock = Mock()
        self.sensor = Presence(GPIO, load_config(), self.clock)
        self.addCleanup(GPIO.cleanup)

    def test_motion(self):
        GPIO.simulate_input(11, GPIO.HIGH)
        self.assertTrue(self.sensor.motion())

    @patch("mock.GPIO.input", side_effect=[0, 0, 1, 1, 0])
    def test_two_millisecond_echo(self, read):
        self.clock.monotonic.side_effect = [0, .0001, .001, .002, .003]
        self.assertEqual(self.sensor.distance(), 34.30)

    @patch("mock.GPIO.output")
    @patch("mock.GPIO.input", return_value=0)
    def test_trigger_pulse(self, read, write):
        self.clock.monotonic.side_effect = [0, .031]
        self.sensor.distance()
        self.assertEqual(write.call_args_list, [call(18, GPIO.HIGH), call(18, GPIO.LOW)])

    @patch("mock.GPIO.input", return_value=0)
    def test_no_echo(self, read):
        self.clock.monotonic.side_effect = [0, .031]
        self.assertIsNone(self.sensor.distance())

    @patch("mock.GPIO.input", side_effect=[0, 1, 1])
    def test_echo_never_ends(self, read):
        self.clock.monotonic.side_effect = [0, .001, .032]
        self.assertIsNone(self.sensor.distance())

    def test_echo_already_high(self):
        GPIO.simulate_input(16, GPIO.HIGH)
        self.assertIsNone(self.sensor.distance())

    @patch("mock.GPIO.input", side_effect=[0, 1, 0])
    def test_out_of_range(self, read):
        self.clock.monotonic.side_effect = [0, .001, .026]
        self.assertIsNone(self.sensor.distance())


class TestAccelerometer(unittest.TestCase):
    def setUp(self):
        self.bus = Mock()
        self.sensor = Accelerometer(self.bus, load_config()["sensors"])

    def test_wake_and_select_two_g_range(self):
        self.assertEqual(self.bus.write_byte_data.call_args_list,
                         [call(0x68, 0x6B, 0), call(0x68, 0x1C, 0)])

    def test_signed_axes(self):
        self.bus.read_i2c_block_data.return_value = [0xC0, 0, 0x20, 0, 0, 0]
        self.assertEqual(self.sensor.axes(), (-1, 0.5, 0))

    def test_gravity_at_rest(self):
        self.bus.read_i2c_block_data.return_value = [0, 0, 0x40, 0, 0, 0]
        self.sensor.vibration()
        self.assertEqual(self.sensor.vibration(), 0)

    def test_horizontal_impact(self):
        self.bus.read_i2c_block_data.side_effect = [
            [0, 0, 0, 0, 0x40, 0], [0x20, 0, 0, 0, 0x40, 0]]
        self.sensor.vibration()
        self.assertAlmostEqual(self.sensor.vibration(), 0.5)

    def test_short_read(self):
        self.bus.read_i2c_block_data.return_value = [0, 0]
        with self.assertRaises(OSError):
            self.sensor.axes()


class TestMicrophone(unittest.TestCase):
    def setUp(self):
        self.stream = Mock()
        self.config = load_config()["sensors"]
        self.config["block_samples"] = 2
        self.sensor = Microphone(self.stream, self.config)

    def test_negative_peak_and_other_channel_ignored(self):
        self.stream.read.return_value = (struct.pack("=4i", 0, 0, -2**30, 2**31 - 1), False)
        self.assertEqual(self.sensor.peak(), 0.5)

    def test_right_channel(self):
        self.config["audio_channel"] = 1
        self.stream.read.return_value = (struct.pack("=4i", 0, -2**31, 0, 0), False)
        self.assertEqual(self.sensor.peak(), 1)

    def test_audio_overflow(self):
        self.stream.read.return_value = (b"", True)
        with self.assertRaises(OSError):
            self.sensor.peak()

    def test_incomplete_block(self):
        self.stream.read.return_value = (b"", False)
        with self.assertRaises(OSError):
            self.sensor.peak()
