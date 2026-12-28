"""Build D1 frames with the same sensor drivers on the Pi and in tests."""

import time
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor

from src.frame import Frame
from src.sensors.gpio import Presence
from src.sensors.inmp441 import Microphone
from src.sensors.mpu6050 import Accelerometer


class Station:
    def __init__(self, gpio, bus, stream, config, clock=time):
        self.presence = Presence(gpio, config, clock)
        self.accelerometer = Accelerometer(bus, config["sensors"])
        self.microphone = Microphone(stream, config["sensors"])

    def read_frame(self, ms, cm):
        audio = self.microphone.peak()
        vibration = self.accelerometer.vibration()
        motion = self.presence.motion()
        # D1 does not consume light. Never route these frames to C5.
        return Frame(ms, motion, cm, audio, vibration, 0)


def measure_range(sensor):
    cm = sensor.distance()
    return time.monotonic(), cm


def live_frames(station, settings):
    # Audio reads pace the loop. Echo polling runs separately to avoid
    # blocking the microphone and the accelerometer during a timeout.
    start = time.monotonic()
    next_ping = start
    pending = None
    measured = start
    cm = None
    previous_ms = -1
    with ThreadPoolExecutor(max_workers=1) as worker:
        while True:
            now = time.monotonic()
            if pending is not None and pending.done():
                measured, cm = pending.result()
                pending = None
                next_ping = measured + settings["range_interval_ms"] / 1000
            if pending is None and now >= next_ping:
                pending = worker.submit(measure_range, station.presence)
            if (now - measured) * 1000 > settings["range_max_age_ms"]:
                cm = None

            ms = max(previous_ms + 1, int((now - start) * 1000))
            previous_ms = ms
            yield station.read_frame(ms, cm)


def pi_frames(config):
    settings = config["sensors"]
    if settings["audio_device"] is None:
        raise ValueError("Select the INMP441 input device in config.json first")
    if settings["range_interval_ms"] < 60:
        raise ValueError("Allow at least 60 ms between ultrasonic measurements")

    # Pi libraries are optional for offline development.
    import RPi.GPIO as GPIO
    import sounddevice
    from smbus2 import SMBus

    try:
        with SMBus(settings["i2c_bus"]) as bus:
            stream = sounddevice.RawInputStream(
                device=settings["audio_device"], samplerate=settings["sample_rate"],
                channels=2, dtype="int32", blocksize=settings["block_samples"],
                latency="low"
            )
            with closing(stream):
                station = Station(GPIO, bus, stream, config)
                time.sleep(0.1)  # Let the MPU wake before starting the audio clock.
                stream.start()
                yield from live_frames(station, settings)
    finally:
        GPIO.cleanup()
