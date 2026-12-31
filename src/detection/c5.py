"""C5 — Light left on in an empty room."""

from src.frame import Frame

REQUIRED = {
    "lux_on",
    "lux_off",
    "light_stable_ms",
    "baseline_cm",
    "baseline_tolerance_cm",
    "empty_ms",
    "max_unknown_ms",
}


class Detector:
    def __init__(self, config):
        missing = REQUIRED - config.keys()
        if missing:
            raise KeyError(f"Missing C5 parameters: {', '.join(sorted(missing))}")
        if config["lux_off"] >= config["lux_on"]:
            raise ValueError("C5 lux_off must be lower than lux_on")
        self.config = config
        self.light_since = None
        self.empty_since = None
        self.last_clear_ms = None
        self.unknown = False
        self.armed = True

    def update(self, frame: Frame) -> bool:
        self.update_light(frame)
        self.update_occupancy(frame)

        if not self.armed or self.light_since is None or self.empty_since is None:
            return False
        if frame.ms - self.light_since < self.config["light_stable_ms"]:
            return False
        if frame.ms - self.empty_since < self.config["empty_ms"]:
            return False

        self.armed = False
        return True

    def update_light(self, frame: Frame):
        # Between the two thresholds the light keeps its previous state.
        if frame.lux <= self.config["lux_off"]:
            self.light_since = None
            self.armed = True
        elif frame.lux >= self.config["lux_on"] and self.light_since is None:
            self.light_since = frame.ms

    def update_occupancy(self, frame: Frame):
        nearest_clear = self.config["baseline_cm"] - self.config["baseline_tolerance_cm"]
        if frame.motion or (frame.cm is not None and frame.cm < nearest_clear):
            self.empty_since = None
            self.armed = True
            return

        # A long dropout proves nothing about the room. Restart the interval, but do
        # not re-arm because nobody was seen.
        dropout = frame.cm is None or self.unknown
        if (dropout and self.empty_since is not None
                and frame.ms - self.last_clear_ms > self.config["max_unknown_ms"]):
            self.empty_since = None

        self.unknown = frame.cm is None
        if self.unknown:
            return
        self.last_clear_ms = frame.ms
        if self.empty_since is None:
            self.empty_since = frame.ms
