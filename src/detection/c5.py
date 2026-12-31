"""C5 — Light left on in an empty room."""

from src.frame import Frame


class Detector:
    def __init__(self, config):
        self.config = config

    def update(self, frame: Frame) -> bool:
        # TODO: Implement C5 with the assigned teammate's tests.
        return False
