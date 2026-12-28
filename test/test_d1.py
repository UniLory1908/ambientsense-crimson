"""Add D1 tests here. Run with python -m unittest test.test_d1."""

import unittest

from src.detection.d1 import Detector
from main import load_config


class TestD1(unittest.TestCase):
    def setUp(self):
        self.detector = Detector(load_config()["D1"])

    # TODO: Add positive, negative and boundary cases for approach and knock.
