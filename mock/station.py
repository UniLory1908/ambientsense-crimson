import csv
from math import isfinite

from mock import GPIO
from src.frame import Frame


def replay(path, config):
    """Drive the PIR pin and supply synchronized features from the other sensors."""
    pin = config["pir_board_pin"]
    GPIO.setmode(GPIO.BOARD)
    GPIO.setup(pin, GPIO.IN)
    previous = -1
    try:
        with open(path, newline="", encoding="utf-8-sig") as file:
            for row in csv.DictReader(file):
                ms = int(row["ms"])
                if ms <= previous:
                    raise ValueError("Expected increasing nonnegative timestamps")
                previous = ms
                GPIO.simulate_input(pin, int(row["pir"]))
                cm = float(row["cm"]) if row["cm"] else None
                if cm is not None and not 2 <= cm <= 400:
                    cm = None
                audio, vibration, lux = (float(row[k]) for k in ("audio", "vibration_g", "lux"))
                if not all(isfinite(x) and x >= 0 for x in (audio, vibration, lux)) or audio > 1:
                    raise ValueError(f"Invalid features at {ms} ms")
                yield Frame(ms, bool(GPIO.input(pin)), cm, audio, vibration, lux)
    finally:
        GPIO.cleanup()


class MockOLED:
    def __init__(self):
        self.messages = []

    def show(self, label, ms):
        self.messages.append((label, ms))
        print(f"[OLED {ms:6} ms] {label}")
