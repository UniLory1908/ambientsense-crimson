from dataclasses import dataclass


@dataclass(frozen=True)
class Frame:
    ms: int
    motion: bool
    cm: float | None
    audio: float
    vibration_g: float
    lux: float
