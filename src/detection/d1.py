"""D1 — Person approaching and knocking on the table."""

from src.frame import Frame


class Detector:
    def __init__(self, config):
        self.config = config
        self.reset()

    def reset(self):
        self.distances = []
        self.motion_ms = None
        self.arrival_ms = None
        self.audio_ms = None
        self.vibration_ms = None

    def update(self, frame: Frame) -> bool:
        if frame.cm is None:
            self.reset()
            return False

        if self.arrival_ms is not None:
            elapsed = frame.ms - self.arrival_ms
            if frame.cm > self.config["near_cm"] or elapsed > self.config["knock_ms"]:
                self.reset()
            elif self.is_knock(frame):
                self.reset()
                return True
            else:
                return False

        if self.is_approaching(frame):
            self.arrival_ms = frame.ms
        return False

    def is_approaching(self, frame: Frame) -> bool:
        # Keep distinct distance readings in the current approach window.
        oldest_ms = frame.ms - self.config["approach_ms"]
        while self.distances and self.distances[0].ms < oldest_ms:
            self.distances.pop(0)

        tolerance = self.config["range_tolerance_cm"]
        if self.distances and frame.cm > self.distances[-1].cm + tolerance:
            self.distances.clear()
            self.motion_ms = None

        if frame.motion:
            self.motion_ms = frame.ms

        if not self.distances or frame.cm < self.distances[-1].cm - tolerance:
            self.distances.append(frame)
        elif len(self.distances) == 1 and frame.cm == self.distances[0].cm:
            # Refresh the stationary background before a new visit.
            self.distances[0] = frame

        # Three readings show two steps towards the station.
        if len(self.distances) < 3 or frame.cm > self.config["near_cm"]:
            return False

        first = self.distances[0]
        if self.motion_ms is None or self.motion_ms < oldest_ms:
            return False

        return first.cm - frame.cm >= self.config["min_drop_cm"]

    def is_knock(self, frame: Frame) -> bool:
        # The two sensors may report the same impact in different frames.
        if frame.audio >= self.config["audio_min"]:
            self.audio_ms = frame.ms
        if frame.vibration_g >= self.config["vibration_min_g"]:
            self.vibration_ms = frame.ms

        if self.audio_ms is None or self.vibration_ms is None:
            return False

        return abs(self.audio_ms - self.vibration_ms) <= self.config["peak_gap_ms"]
