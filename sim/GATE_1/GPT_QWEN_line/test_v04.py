"""Regression tests for timing, causality and the blind subprocess interface."""
import json
import sys
import unittest
from pathlib import Path

import numpy as np

from detektor_v04 import DEFAULTS, detect

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from run_blind import run_detector

CFG = json.loads((HERE / "configs/cfg_v04_start.json").read_text())


def trace(onset=None, n=1280):
    t = np.arange(n)
    phase = np.zeros(n)
    if onset is not None:
        phase[onset:] = 1.3
    return np.sin(2 * np.pi * t / 32 + phase) + np.random.default_rng(7).normal(0, 0.02, n)


class Regression(unittest.TestCase):
    def test_start_config(self):
        self.assertEqual(DEFAULTS, CFG)

    def test_boundaries_and_prefix(self):
        for onset in (256, 384, 600, 896):
            with self.subTest(onset=onset):
                x = trace(onset)[None, :]
                predictions, details = detect(x, CFG)
                self.assertEqual(predictions, [{"status": "ONSET", "t_hat": onset}])
                end = details[0]["decision_sample"] + 1
                self.assertEqual(detect(x[:, :end], CFG)[0], predictions)

    def test_original_v03_fixtures(self):
        t = np.arange(1024)
        rng = np.random.default_rng(7)
        base = np.sin(2 * np.pi * t / 32)
        shifted = np.sin(2 * np.pi * t / 32 + 1.3)
        late = np.where(t >= 600, shifted, base) + rng.normal(0, 0.02, t.size)
        control = base + rng.normal(0, 0.02, t.size)
        spike = control.copy()
        spike[700] += 5
        early = np.where(t >= 100, shifted, base) + rng.normal(0, 0.02, t.size)
        actual = run_detector(str(HERE / "detektor_v04.py"),
                              np.stack([late, control, spike, early, np.zeros(1024)]), CFG)
        expected = [("ONSET", 600), ("NO_TRANSITION", None), ("NO_TRANSITION", None),
                    ("NO_TRANSITION", None), ("NO_VERDICT", None)]
        self.assertEqual(actual, [dict(status=s, t_hat=t) for s, t in expected])
        self.assertEqual(detect(np.zeros((1, 64)), CFG)[0][0]["status"], "NO_VERDICT")

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            detect(trace()[None, :], {"method": "qwen_gpt_v03"})
        with self.assertRaises(ValueError):
            detect(trace()[None, :], {"required_errors": 0})
        x = trace()
        x[300] = np.nan
        self.assertEqual(detect(x[None, :], CFG)[0][0]["status"], "NO_VERDICT")


if __name__ == "__main__":
    unittest.main(verbosity=2)
