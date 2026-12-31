"""Add C5 tests here. Run with python -m unittest test.test_c5."""

import unittest

from src.detection.c5 import Detector
from main import load_config


class TestC5(unittest.TestCase):
    def setUp(self):
        self.detector = Detector(load_config()["C5"])

    # TODO: Add positive, negative and boundary cases for light left on in an empty room.
