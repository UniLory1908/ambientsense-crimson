"""Small RPi.GPIO test double for digital inputs and outputs."""

BOARD, BCM = 10, 11
OUT, IN = 0, 1
LOW, HIGH = 0, 1
_mode = None
_pin_modes = {}
_pin_states = {}


def setmode(mode):
    global _mode
    _mode = mode


def getmode():
    return _mode


def setup(channel, direction, initial=LOW):
    _pin_modes[channel] = direction
    _pin_states[channel] = initial


def input(channel):
    return _pin_states[channel]


def output(channel, value):
    if _pin_modes[channel] != OUT:
        raise ValueError("Expected output pin")
    _pin_states[channel] = int(bool(value))


def simulate_input(channel, value):
    if _pin_modes[channel] != IN or value not in (LOW, HIGH):
        raise ValueError("Expected a digital input")
    _pin_states[channel] = value


def cleanup():
    global _mode
    _mode = None
    _pin_modes.clear()
    _pin_states.clear()
