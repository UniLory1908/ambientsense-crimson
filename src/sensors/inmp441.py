"""INMP441 via a stereo signed 32-bit PCM input stream."""

from array import array


class Microphone:
    def __init__(self, stream, config):
        self.stream = stream
        self.config = config

    def peak(self):
        count = self.config["block_samples"]
        channel = self.config["audio_channel"]
        if channel not in (0, 1) or count <= 0:
            raise ValueError("Expected channel 0 or 1 and a positive block size")
        data, overflow = self.stream.read(count)
        if overflow:
            raise OSError("Audio input overflow. Check device latency and CPU load.")
        if len(data) != count * 8:
            raise OSError("Incomplete stereo int32 block")

        samples = array("i")
        samples.frombytes(data)
        return max(abs(value) for value in samples[channel::2]) / 2**31
