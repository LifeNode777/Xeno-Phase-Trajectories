#!/usr/bin/env python3
"""
Unit tests for XPT-Onset-v0.4 (Grok line).

These tests verify the critical behavioural contracts that were broken in v0.1–v0.3:
1. CUSUM really accumulates (multi-point sub-threshold path must alarm).
2. Single point below h does NOT alarm.
3. Compact feature series + index mapping is correct.
4. Output schema matches the Gate 1 contract.
"""
from __future__ import annotations
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

# Make detector importable when tests are run from repo root or from this folder
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from detector_v04 import (
    detect,
    detect_one,
    magnitude_cusum,
    compute_feature_series_compact,
)


CFG = {
    "m": 4,
    "tau": 1,
    "W": 64,
    "stride": 4,
    "warmup": 128,
    "k": 0.5,
    "h": 3.0,
    "lag_comp": 4,
    "knn_k": 3,
    "min_std": 1e-8,
    "min_cloud_points": 20,
}


def test_magnitude_cusum_accumulates():
    """Many small increments that individually stay below h must eventually alarm."""
    # Each step contributes 0.6; k=0.5 → net +0.1 per step. Need >30 steps to exceed h=3.
    u = np.full(40, 0.6)
    alarm, start = magnitude_cusum(u, k=0.5, h=3.0)
    assert alarm >= 0, "CUSUM failed to accumulate sub-threshold increments"
    assert start >= 0
    assert alarm > start


def test_magnitude_cusum_single_spike_no_alarm():
    """A single large spike that is immediately followed by zeros should not be treated as sustained change if we reset properly, but more importantly a single point just below h must not fire."""
    u = np.zeros(20)
    u[10] = 2.9  # just below h=3.0
    alarm, _ = magnitude_cusum(u, k=0.5, h=3.0)
    assert alarm < 0, "Single sub-threshold point must not alarm"


def test_magnitude_cusum_clear_crossing():
    """Obvious sustained elevation must alarm."""
    u = np.concatenate([np.zeros(10), np.full(20, 2.0)])
    alarm, start = magnitude_cusum(u, k=0.5, h=3.0)
    assert alarm >= 0
    assert start >= 0


def test_compact_feature_no_internal_nans():
    """Feature series returned to CUSUM must contain no NaNs."""
    rng = np.random.default_rng(0)
    x = rng.normal(size=400)
    feat, idx = compute_feature_series_compact(x, CFG)
    assert len(feat) == len(idx)
    assert np.all(np.isfinite(feat)), "Compact feature series must be free of NaNs"
    assert np.all(np.diff(idx) > 0), "Indices must be strictly increasing"


def test_schema_and_status_values():
    """Output must obey the Gate 1 contract."""
    rng = np.random.default_rng(42)
    # Pure noise → expect NO_TRANSITION or NO_VERDICT
    x = rng.normal(size=500)
    out = detect_one(x, CFG)
    assert set(out.keys()) == {"status", "t_hat"}
    assert out["status"] in {"ONSET", "NO_TRANSITION", "NO_VERDICT"}
    if out["status"] == "ONSET":
        assert isinstance(out["t_hat"], int)
        assert 0 <= out["t_hat"] < len(x)
    else:
        assert out["t_hat"] is None


def test_batch_interface():
    """detect() must accept 2-D observations and return a list of the same length."""
    rng = np.random.default_rng(1)
    obs = rng.normal(size=(5, 400))
    preds = detect(obs, CFG)
    assert len(preds) == 5
    for p in preds:
        assert p["status"] in {"ONSET", "NO_TRANSITION", "NO_VERDICT"}


def test_cli_contract(tmp_path: Path | None = None):
    """End-to-end CLI smoke: write obs + cfg, run, check output schema."""
    if tmp_path is None:
        tmp_path = Path(tempfile.mkdtemp())
    obs_path = tmp_path / "obs.npy"
    cfg_path = tmp_path / "cfg.json"
    out_path = tmp_path / "pred.json"

    rng = np.random.default_rng(7)
    np.save(obs_path, rng.normal(size=(3, 400)))
    with open(cfg_path, "w") as f:
        json.dump(CFG, f)

    # Import and call the main logic directly (avoid subprocess for unit speed)
    from detector_v04 import detect as _detect
    obs = np.load(obs_path)
    with open(cfg_path) as f:
        cfg = json.load(f)
    preds = _detect(obs, cfg)
    with open(out_path, "w") as f:
        json.dump(preds, f)

    loaded = json.loads(out_path.read_text())
    assert len(loaded) == 3
    for p in loaded:
        assert p["status"] in {"ONSET", "NO_TRANSITION", "NO_VERDICT"}


if __name__ == "__main__":
    # Minimal runner without pytest dependency
    tests = [
        test_magnitude_cusum_accumulates,
        test_magnitude_cusum_single_spike_no_alarm,
        test_magnitude_cusum_clear_crossing,
        test_compact_feature_no_internal_nans,
        test_schema_and_status_values,
        test_batch_interface,
        test_cli_contract,
    ]
    failed = 0
    for t in tests:
        try:
            t()
            print(f"PASS  {t.__name__}")
        except Exception as e:
            print(f"FAIL  {t.__name__}: {e}")
            failed += 1
    if failed:
        sys.exit(1)
    print("\nAll unit tests passed.")
