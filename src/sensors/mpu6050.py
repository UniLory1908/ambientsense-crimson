"""Read acceleration in g and subtract the slowly changing gravity vector."""

import math
import struct


class Accelerometer:
    def __init__(self, bus, config):
        self.bus = bus
        self.address = config["mpu_address"]
        self.alpha = config["gravity_alpha"]
        self.gravity = None
        bus.write_byte_data(self.address, 0x6B, 0)  # Wake up
        bus.write_byte_data(self.address, 0x1C, 0)  # +/- 2 g

    def axes(self):
        data = self.bus.read_i2c_block_data(self.address, 0x3B, 6)
        if len(data) != 6:
            raise OSError("Incomplete MPU-6050 reading")
        x, y, z = struct.unpack(">hhh", bytes(data))
        return x / 16384, y / 16384, z / 16384

    def vibration(self):
        axes = self.axes()
        if self.gravity is None:
            self.gravity = list(axes)

        vibration = math.dist(axes, self.gravity)
        for i in range(3):
            self.gravity[i] += self.alpha * (axes[i] - self.gravity[i])
        return vibration
