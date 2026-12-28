"""Replay echo durations, signed sensor counts and stereo impulses."""

import csv
import struct
from unittest.mock import Mock, patch

from mock import GPIO
from src.sensors.station import Station


def echo_distance(sensor, clock, duration_us):
    # Sample Echo before Trigger, at the rising edge and at the falling edge.
    if duration_us:
        levels = [GPIO.LOW, GPIO.HIGH, GPIO.LOW]
        clock.monotonic.side_effect = [0, 0.0001, 0.0001 + int(duration_us) / 1000000]
    else:
        levels = [GPIO.LOW, GPIO.LOW]
        clock.monotonic.side_effect = [0, sensor.timeout + 0.001]

    with patch.object(GPIO, "input", side_effect=levels):
        return sensor.distance()


def raw_frames(path, config):
    clock = Mock()
    stream = Mock()
    bus = Mock()
    count = config["sensors"]["block_samples"]
    previous = -1
    try:
        station = Station(GPIO, bus, stream, config, clock)
        with open(path, newline="", encoding="utf-8-sig") as file:
            for row in csv.DictReader(file):
                ms = int(row["ms"])
                if ms <= previous:
                    raise ValueError("Expected increasing nonnegative timestamps")
                previous = ms
                GPIO.simulate_input(config["pir_board_pin"], int(row["pir"]))
                cm = echo_distance(station.presence, clock, row["echo_us"])

                axes = struct.pack(">hhh", int(row["ax"]), int(row["ay"]), int(row["az"]))
                bus.read_i2c_block_data.return_value = list(axes)
                impulse = struct.pack("=ii", int(row["left_pcm"]), int(row["right_pcm"]))
                stream.read.return_value = (impulse + bytes(8 * (count - 1)), False)
                yield station.read_frame(ms, cm)
    finally:
        GPIO.cleanup()
