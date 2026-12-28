"""HC-SR501 and HC-SR04 with physical BOARD pin numbers."""

import time


class Presence:
    def __init__(self, gpio, config, clock=time):
        self.gpio = gpio
        self.clock = clock
        settings = config["sensors"]
        self.pir = config["pir_board_pin"]
        self.trigger = settings["trigger_board_pin"]
        self.echo = settings["echo_board_pin"]
        self.timeout = settings["echo_timeout_ms"] / 1000
        if len({self.pir, self.trigger, self.echo}) != 3:
            raise ValueError("PIR, Trigger and Echo need separate pins")

        gpio.setmode(gpio.BOARD)
        gpio.setup(self.pir, gpio.IN)
        gpio.setup(self.echo, gpio.IN)
        gpio.setup(self.trigger, gpio.OUT, initial=gpio.LOW)

    def motion(self):
        return self.gpio.input(self.pir) == self.gpio.HIGH

    def distance(self):
        if self.gpio.input(self.echo) == self.gpio.HIGH:
            return None

        self.gpio.output(self.trigger, self.gpio.HIGH)
        try:
            self.clock.sleep(0.00001)
        finally:
            self.gpio.output(self.trigger, self.gpio.LOW)

        waiting = self.clock.monotonic()
        while self.gpio.input(self.echo) == self.gpio.LOW:
            if self.clock.monotonic() - waiting >= self.timeout:
                return None

        start = self.clock.monotonic()
        if start - waiting >= self.timeout:
            return None
        while self.gpio.input(self.echo) == self.gpio.HIGH:
            if self.clock.monotonic() - start >= self.timeout:
                return None

        duration = self.clock.monotonic() - start
        # The pulse covers the trip to the object and back.
        cm = round(duration * 34300 / 2, 2)
        if duration >= self.timeout or not 2 <= cm <= 400:
            return None
        return cm
