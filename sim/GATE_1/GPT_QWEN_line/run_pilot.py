"""Small exploratory batch from the public Gate 1 generator. Run from the repository."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import evaluator
import generator
from run_blind import run_detector


def main():
    config = json.loads((HERE / "configs/cfg_v04_start.json").read_text())
    rows = []
    for system in generator.CONDITIONS:
        for role in ("control", "transition"):
            observations, truth = generator.make_batch(system, role, 8, 20261109)
            for noise, obs in observations.items():
                preds = run_detector(str(HERE / "detektor_v04.py"), obs, config)
                row = dict(system=system, role=role, noise=noise, predictions=preds)
                if role == "transition":
                    row["t_true"] = truth["t_true"].tolist()
                    row["t_det"] = truth["t_det"][noise].tolist()
                    metrics = evaluator.eval_transition(preds, truth, noise, generator.SPT)
                else:
                    metrics = evaluator.eval_control(preds)
                row["metrics"] = metrics
                rows.append(row)
    # A median over zero detections is undefined. Serialize it as JSON null.
    def finite(obj):
        if isinstance(obj, dict):
            return {k: finite(v) for k, v in obj.items()}
        if isinstance(obj, float) and not np.isfinite(obj):
            return None
        return obj

    for row in rows:
        row["metrics"] = finite(row["metrics"])
    print(json.dumps(dict(seed=20261109, n_per_batch=8, rows=rows), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
