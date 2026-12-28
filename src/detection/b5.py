from collections import deque

from src.frame import Frame


class Typing:
    def __init__(self, config):
        self.c = config
        self.keys = deque()
        self.active = False

    def update(self, frame: Frame) -> bool:
        c = self.c
        if self.keys and frame.ms - self.keys[-1] > c["release_ms"]:
            self.active = False
            self.keys.clear()
        low, high = c["audio_range"]
        weak, strong = c["vibration_range_g"]
        if not (low <= frame.audio <= high and weak <= frame.vibration_g <= strong):
            return False

        # The input stage supplies at most one paired peak per physical press.
        self.keys.append(frame.ms)
        while frame.ms - self.keys[0] > c["window_ms"]:
            self.keys.popleft()
        if len(self.keys) >= c["min_keys"] and not self.active:
            self.active = True
            return True
        return False
