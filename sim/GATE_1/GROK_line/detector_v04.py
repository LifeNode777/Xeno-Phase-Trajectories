#!/usr/bin/env python3
"""
XPT-Onset-v0.4  (Grok developmental line)

Normalized mean k-NN distance in Takens space + magnitude-CUSUM.

Design decisions (frozen for this candidate):
- Feature = normalized mean k-NN distance (scale-invariant local geometry)
- Embedding: m=4, tau=1 (causal, no MI search at detection time)
- Window normalization by local amplitude before embedding
- Compact feature series (only stride positions) → no NaN pollution of CUSUM
- Magnitude-CUSUM on |z-score| (honest name; no fake two-sided claim)
- Causal: no retrospective peak/relax search
- Health gates force NO_VERDICT instead of guessing

Contract (non-negotiable):
  CLI: --obs obs.npy --cfg cfg.json --out pred.json
  pred.json = list of {"status": "ONSET"|"NO_TRANSITION"|"NO_VERDICT", "t_hat": int|null}
  Zero imports of generator / evaluator / truth / seeds.
"""
from __future__ import annotations
import argparse
import json
from typing import Any

import numpy as np


def takens_embed(x: np.ndarray, m: int, tau: int) -> np.ndarray:
    T = len(x)
    n = T - (m - 1) * tau
    if n < 1:
        return np.empty((0, m))
    return np.column_stack([x[i * tau : i * tau + n] for i in range(m)])


def mean_nn_distance(cloud: np.ndarray, k: int = 3) -> float:
    n = cloud.shape[0]
    if n < k + 2:
        return np.nan
    diff = cloud[:, None, :] - cloud[None, :, :]
    d2 = np.sum(diff * diff, axis=-1)
    np.fill_diagonal(d2, np.inf)
    knn = np.partition(d2, k, axis=1)[:, :k]
    return float(np.mean(np.sqrt(np.maximum(knn, 0.0))))


def compute_feature_series_compact(
    x: np.ndarray, cfg: dict
) -> tuple[np.ndarray, np.ndarray]:
    """Return (feat_compact, indices) — only valid stride positions, no internal NaNs."""
    m = int(cfg.get("m", 4))
    tau = int(cfg.get("tau", 1))
    W = int(cfg.get("W", 96))
    stride = int(cfg.get("stride", 4))
    knn_k = int(cfg.get("knn_k", 3))
    min_pts = int(cfg.get("min_cloud_points", 40))

    T = len(x)
    feats: list[float] = []
    indices: list[int] = []

    for i in range(W - 1, T, stride):
        window = x[i - W + 1 : i + 1]
        amp = float(np.std(window)) + 1e-12
        window = (window - np.mean(window)) / amp
        cloud = takens_embed(window, m, tau)
        if cloud.shape[0] < min_pts:
            continue
        val = mean_nn_distance(cloud, k=knn_k)
        if np.isfinite(val):
            feats.append(val)
            indices.append(i)

    return np.asarray(feats, dtype=float), np.asarray(indices, dtype=int)


def magnitude_cusum(
    u: np.ndarray, k: float, h: float
) -> tuple[int, int]:
    """
    Magnitude-CUSUM: accumulate |u| - k.
    Single point below h does not alarm.
    Sustained accumulation of sub-threshold increments does alarm.
    Returns (alarm_idx, start_idx) in the compact series, or (-1, -1).
    """
    S = 0.0
    last_zero = 0
    alarm = -1
    start = -1
    for i in range(len(u)):
        if not np.isfinite(u[i]):
            S = 0.0
            last_zero = i
            continue
        S = max(0.0, S + abs(u[i]) - k)
        if S == 0.0:
            last_zero = i
        if S > h and alarm < 0:
            alarm = i
            start = last_zero
            break
    return alarm, start


def detect_one(x: np.ndarray, cfg: dict) -> dict[str, Any]:
    warmup = int(cfg.get("warmup", 256))
    W = int(cfg.get("W", 96))
    min_std = float(cfg.get("min_std", 1e-8))

    if not np.isfinite(x).all() or len(x) < warmup + W + 32:
        return {"status": "NO_VERDICT", "t_hat": None}
    if float(np.std(x[:warmup])) < min_std:
        return {"status": "NO_VERDICT", "t_hat": None}

    feat_c, indices = compute_feature_series_compact(x, cfg)
    if len(feat_c) < 12:
        return {"status": "NO_VERDICT", "t_hat": None}

    # Robust location/scale from warmup region (in original time)
    warmup_mask = indices < warmup
    if int(warmup_mask.sum()) >= 8:
        ref = feat_c[warmup_mask]
    else:
        n_warm = max(8, len(feat_c) // 3)
        ref = feat_c[:n_warm]

    med = float(np.median(ref))
    mad = float(np.median(np.abs(ref - med))) + 1e-12
    scale = mad * 1.4826
    if scale < 1e-9:
        return {"status": "NO_VERDICT", "t_hat": None}

    u = (feat_c - med) / scale

    # CUSUM only on post-warmup points
    post_mask = indices >= warmup
    if int(post_mask.sum()) < 4:
        return {"status": "NO_TRANSITION", "t_hat": None}

    u_post = u[post_mask]
    idx_post = indices[post_mask]

    alarm_c, start_c = magnitude_cusum(
        u_post,
        k=float(cfg.get("k", 0.55)),
        h=float(cfg.get("h", 6.0)),
    )
    if alarm_c < 0:
        return {"status": "NO_TRANSITION", "t_hat": None}

    t_start = int(idx_post[start_c])
    lag = int(cfg.get("lag_comp", 6))
    t_hat = int(np.clip(t_start + lag, 0, len(x) - 1))
    return {"status": "ONSET", "t_hat": t_hat}


def detect(obs: np.ndarray, cfg: dict) -> list[dict[str, Any]]:
    obs = np.asarray(obs, dtype=float)
    if obs.ndim == 1:
        return [detect_one(obs, cfg)]
    return [detect_one(obs[i], cfg) for i in range(obs.shape[0])]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="XPT-Onset-v0.4 (Grok line)")
    ap.add_argument("--obs", required=True, help="Path to observations.npy")
    ap.add_argument("--cfg", required=True, help="Path to config JSON")
    ap.add_argument("--out", required=True, help="Path to write pred.json")
    args = ap.parse_args()

    with open(args.cfg) as f:
        cfg = json.load(f)

    obs = np.load(args.obs)
    preds = detect(obs, cfg)

    with open(args.out, "w") as f:
        json.dump(preds, f, indent=None)
