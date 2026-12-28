from src.frame import Frame


class LightLeftOn:
    def __init__(self, config):
        self.c = config
        self.previous = None
        self.start = None
        self.reported = False

    def update(self, frame: Frame) -> bool:
        c = self.c
        stale = self.previous is not None and frame.ms - self.previous > c["max_gap_ms"]
        self.previous = frame.ms
        empty_and_lit = (not frame.motion and frame.cm is not None
                         and abs(frame.cm - c["background_cm"]) <= c["tolerance_cm"]
                         and frame.lux >= c["min_lux"])
        if stale or not empty_and_lit:
            self.start = None
            self.reported = False
        if not empty_and_lit:
            return False
        if self.start is None:
            self.start = frame.ms
        if not self.reported and frame.ms - self.start >= c["hold_ms"]:
            self.reported = True
            return True
        return False
