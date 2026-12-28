"""Add D2 tests here. Run with python -m unittest test.test_d2."""

import unittest

from src.detection.d2 import Detector
from main import load_config


class TestD2(unittest.TestCase):
    def setUp(self):
        self.detector = Detector(load_config()["D2"])

    # TODO: Add positive, negative and boundary cases for sitting down at the station.
