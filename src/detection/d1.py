from collections import deque

from src.frame import Frame


class ApproachKnock:
    def __init__(self, config):
        self.c = config
        self.path = deque()
        self.arrival = None

    def update(self, frame: Frame) -> bool:
        c = self.c
        if frame.cm is None:
            self.path.clear()
            self.arrival = None
            return False

        if self.arrival is not None:
            elapsed = frame.ms - self.arrival
            if elapsed > c["knock_ms"] or frame.cm > c["near_cm"]:
                self.arrival = None
            elif (elapsed > 0 and frame.audio >= c["audio_min"]
                  and frame.vibration_g >= c["vibration_min_g"]):
                self.arrival = None
                return True
            else:
                return False

        while self.path and frame.ms - self.path[0].ms > c["approach_ms"]:
            self.path.popleft()
        if self.path and frame.cm > self.path[-1].cm:
            self.path.clear()
        if not self.path or frame.cm < self.path[-1].cm:
            self.path.append(frame)
        if (len(self.path) >= 3 and frame.cm <= c["near_cm"]
                and self.path[0].cm - frame.cm >= c["drop_cm"]
                and (frame.motion or any(f.motion for f in self.path))):
            self.arrival = frame.ms
            self.path.clear()
        return False
