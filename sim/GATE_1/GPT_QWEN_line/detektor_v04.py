"""Blind Gate 1 local prediction-error candidate. Times are original sample indices."""
import argparse
import json
from pathlib import Path

import numpy as np

# Gate 1 declares 256 warm-up samples. A fixed prefix keeps decisions causal
# even when a shorter prefix of the same recording is evaluated independently.
DEFAULTS = {
    "method": "qwen_gpt_v04",
    "train_samples": 160,
    "reference_samples": 256,
    "horizon": 6,
    "required_errors": 4,
    "neighbours": 5,
    "err_k": 6.0,
    "radius_q": 0.95,
    "min_coverage": 0.80,
    "max_lag": 24,
    "min_dim": 2,
    "max_dim": 6,
    "fnn_points": 160,
    "fnn_tol": 10.0,
    "fnn_frac": 0.05,
}
def _mi(y, lag, bins=16):
    h, _, _ = np.histogram2d(y[:-lag], y[lag:], bins=bins)
    p = h / h.sum()
    px, py = p.sum(1), p.sum(0)
    nz = p > 0
    return float(np.sum(p[nz] * np.log(p[nz] / (px[:, None] * py[None, :])[nz])))


def first_tau(y, max_lag):
    vals = [_mi(y, l) for l in range(1, min(max_lag, len(y) // 4) + 1)]
    for i in range(1, len(vals) - 1):
        if vals[i] < vals[i - 1] and vals[i] <= vals[i + 1]:
            return i + 1
    return 1


def _knn(train, queries, k, chunk=256):
    k = min(k, len(train))
    od = np.empty((len(queries), k))
    oi = np.empty((len(queries), k), dtype=int)
    for s in range(0, len(queries), chunk):
        q = queries[s:s + chunk]
        d = np.sqrt(((q[:, None, :] - train[None, :, :]) ** 2).sum(-1))
        idx = np.argpartition(d, k - 1, axis=1)[:, :k]
        od[s:s + chunk] = np.take_along_axis(d, idx, 1)
        oi[s:s + chunk] = idx
    return od, oi


def embed(y, dim, tau, length):
    return np.column_stack([y[i * tau:i * tau + length] for i in range(dim)])


def find_dim(y, tau, cfg, info):
    best, fr = cfg["min_dim"], []
    for dim in range(cfg["min_dim"], cfg["max_dim"] + 1):
        length = len(y) - dim * tau
        if length < 64:
            break
        pts = embed(y, dim, tau, length)
        nxt = y[dim * tau:dim * tau + length]
        sel = np.linspace(0, length - 1, min(cfg["fnn_points"], length)).astype(int)
        d, i = _knn(pts, pts[sel], 2)
        self_hit = i[:, 0] == sel
        nn_i = np.where(self_hit, i[:, 1], i[:, 0])
        nn_d = np.where(self_hit, d[:, 1], d[:, 0])
        ok = nn_d > 1e-9
        if ok.sum() < 10:
            continue
        ratio = np.abs(nxt[sel[ok]] - nxt[nn_i[ok]]) / nn_d[ok]
        frac = float(np.mean(ratio > cfg["fnn_tol"]))
        fr.append([dim, frac])
        best = dim
        if frac < cfg["fnn_frac"]:
            break
    info["fnn"] = fr
    return best


def settings(config):
    if not isinstance(config, dict) or config.keys() - DEFAULTS.keys():
        raise ValueError("unknown configuration fields")
    cfg = DEFAULTS | config
    if cfg["method"] != DEFAULTS["method"]:
        raise ValueError("unknown method")
    for name, default in DEFAULTS.items():
        if type(default) is int and type(cfg[name]) is not int:
            raise ValueError(f"{name} must be an integer")
        if type(default) is float and (type(cfg[name]) not in (float, int)
                                       or not np.isfinite(cfg[name])):
            raise ValueError(f"{name} must be finite")
    train, ref, h = (cfg[key] for key in ("train_samples", "reference_samples", "horizon"))
    if not (64 <= train < ref <= 256 and 2 <= cfg["required_errors"] <= h
            and ref - train - h >= 24 and 1 <= cfg["neighbours"] < train - h
            and 2 <= cfg["min_dim"] <= cfg["max_dim"] <= 8
            and 1 <= cfg["max_lag"] <= train // 4 and cfg["fnn_points"] >= 10
            and cfg["err_k"] > 0 and cfg["fnn_tol"] > 0
            and all(0 < cfg[key] <= 1 for key in
                    ("radius_q", "min_coverage", "fnn_frac"))):
        raise ValueError("invalid v04 configuration")
    return cfg


def local_step(x, cfg):
    train_end, scan, h = (cfg[key] for key in ("train_samples", "reference_samples", "horizon"))
    if len(x) < scan + h:
        return "NO_VERDICT", None, {"reason": "short_record"}
    if not np.isfinite(x).all():
        return "NO_VERDICT", None, {"reason": "invalid_trace"}
    prefix = x[:train_end]
    scale = prefix.std()
    if scale < 1e-9:
        return "NO_VERDICT", None, {"reason": "flat_reference"}
    y = (x - prefix.mean()) / scale
    info = {"scan_start": scan}
    tau = first_tau(y[:train_end], cfg["max_lag"])
    dim = find_dim(y[:train_end], tau, cfg, info)
    offset = (dim - 1) * tau
    info.update(tau=tau, dim=dim)
    if train_end - offset - h < max(32, cfg["neighbours"]):
        return "NO_VERDICT", None, dict(info, reason="short_embedding")
    states = embed(y, dim, tau, len(y) - offset - h)
    # Row j ends at anchor j+offset. Its labels are displacements 1..h
    # samples after that anchor. No training label crosses train_end.
    paths = np.lib.stride_tricks.sliding_window_view(y[offset:], h + 1)
    moves = paths[:, 1:] - paths[:, :1]
    train_n = train_end - h - offset
    train = states[:train_n]

    def forecast_errors(lo, hi):
        distances, indices = _knn(train, states[lo:hi], cfg["neighbours"])
        forecast = np.median(moves[:train_n][indices], axis=1)
        return distances.max(axis=1), np.abs(moves[lo:hi] - forecast)

    # Both slices start at the anchor immediately before the first target.
    # Last calibration target must still be strictly inside the warm-up.
    dist, errors = forecast_errors(train_end - 1 - offset, scan - h - offset)
    radius = np.quantile(dist, cfg["radius_q"])
    reliable = errors[dist <= radius]
    median = np.median(reliable, axis=0)
    mad = np.median(np.abs(reliable - median), axis=0)
    limit = median + cfg["err_k"] * np.maximum(mad, 1e-10)

    dist, errors = forecast_errors(scan - 1 - offset, len(states))
    supported = dist <= radius
    exceeds = errors > limit
    # Require a sustained forecast failure from one supported pre-event state.
    # Later samples confirm the first target; report decision time separately.
    hits = np.flatnonzero(supported & exceeds[:, 0] &
                          (exceeds.sum(axis=1) >= cfg["required_errors"]))
    if hits.size:
        first = int(hits[0])
        onset = scan + first
        return "ONSET", onset, dict(info, reason="forecast_error", decision_sample=onset+h-1)
    coverage = float(supported.mean())
    info["supported_fraction"] = coverage
    if coverage < cfg["min_coverage"]:
        return "NO_VERDICT", None, dict(info, reason="low_coverage")
    return "NO_TRANSITION", None, dict(info, reason="no_sustained_error")


def detect(obs, config):
    cfg = settings(config)
    if obs.ndim != 2:
        raise ValueError("expected trials by samples")
    predictions, diagnostics = [], []
    for row in obs:
        status, sample, info = local_step(np.asarray(row, dtype=float), cfg)
        predictions.append({"status": status, "t_hat": sample})
        diagnostics.append(info)
    return predictions, diagnostics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("obs", "cfg", "out"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--diagnostics", type=Path)
    args = parser.parse_args()
    if args.diagnostics and args.diagnostics.resolve() == args.out.resolve():
        parser.error("use separate output paths")
    predictions, diagnostics = detect(np.load(args.obs, allow_pickle=False),
                                      json.loads(args.cfg.read_text()))
    args.out.write_text(json.dumps(predictions, allow_nan=False))
    if args.diagnostics:
        args.diagnostics.write_text(json.dumps(diagnostics, allow_nan=False))


if __name__ == "__main__":
    main()
