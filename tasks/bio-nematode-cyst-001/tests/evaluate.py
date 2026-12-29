#!/usr/bin/env python3
"""Offline deterministic verifier for bio-nematode-cyst-001."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import linear_sum_assignment

MAX_BYTES = 1048576
IMG_W = 2056.0
IMG_H = 1504.0
MATCH_RADIUS_PX = 30.0
POOLED_F1_MIN = 0.84
COUNT_MAE_MAX = 2.3
PLATE_F1_MIN = 0.72
PLATE_PASS_FRAC = 0.85
MAX_PREDS_PER_PLATE = 500


def write_result(log_dir: Path, reward: int, report: dict[str, Any]) -> None:
    log_dir.mkdir(parents=True, exist_ok=True)
    (log_dir / "reward.txt").write_text(f"{reward}\n", encoding="utf-8")
    (log_dir / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def parse_json_no_duplicates(text: str) -> Any:
    def hook(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for k, v in pairs:
            if k in out:
                raise ValueError(f"duplicate JSON key: {k!r}")
            out[k] = v
        return out

    return json.loads(text, object_pairs_hook=hook)


def match_centroids(pred_pts: list[tuple[float, float]], gt_pts: list[tuple[float, float]]) -> tuple[int, int, int]:
    if not pred_pts:
        return 0, 0, len(gt_pts)
    if not gt_pts:
        return 0, len(pred_pts), 0
    p_arr = np.asarray(pred_pts, dtype=np.float64)
    g_arr = np.asarray(gt_pts, dtype=np.float64)
    diff = p_arr[:, None, :] - g_arr[None, :, :]
    dist = np.hypot(diff[:, :, 0], diff[:, :, 1])
    big = 1e6
    radius_tol = MATCH_RADIUS_PX + 1e-9
    cost = np.where(dist <= radius_tol, dist, big + dist)
    ri, ci = linear_sum_assignment(cost)
    tp = int(sum(1 for r, c in zip(ri, ci) if dist[r, c] <= radius_tol))
    fp = len(pred_pts) - tp
    fn = len(gt_pts) - tp
    return tp, fp, fn


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--gt", required=True)
    parser.add_argument("--log-dir", required=True)
    args = parser.parse_args()

    workspace = Path(args.workspace)
    log_dir = Path(args.log_dir)
    gt_plates: dict[str, dict[str, Any]] = json.loads(Path(args.gt).read_text(encoding="utf-8"))["plates"]

    ans_path = workspace / "answer.json"
    if not ans_path.exists():
        write_result(log_dir, 0, {"status": "missing_answer", "reward": 0})
        return 0
    if ans_path.is_symlink() or not ans_path.is_file():
        write_result(log_dir, 0, {"status": "invalid_answer_file_type", "reward": 0})
        return 0
    try:
        file_size = ans_path.stat().st_size
    except OSError as exc:
        write_result(log_dir, 0, {"status": "stat_error", "error": str(exc), "reward": 0})
        return 0
    if file_size > MAX_BYTES:
        write_result(log_dir, 0, {"status": "answer_too_large", "bytes": file_size, "reward": 0})
        return 0

    try:
        raw = ans_path.read_bytes()
    except OSError as exc:
        write_result(log_dir, 0, {"status": "read_error", "error": str(exc), "reward": 0})
        return 0
    if len(raw) > MAX_BYTES:
        write_result(log_dir, 0, {"status": "answer_too_large", "bytes": len(raw), "reward": 0})
        return 0

    try:
        payload = parse_json_no_duplicates(raw.decode("utf-8"))
    except Exception as exc:
        write_result(log_dir, 0, {"status": "invalid_json", "error": str(exc), "reward": 0})
        return 0

    if not isinstance(payload, dict) or set(payload.keys()) != {"plates"}:
        write_result(
            log_dir,
            0,
            {"status": "schema_error", "error": "top-level object must contain only key 'plates'", "reward": 0},
        )
        return 0

    pred_plates = payload["plates"]
    expected_ids = set(gt_plates.keys())
    if not isinstance(pred_plates, dict) or set(pred_plates.keys()) != expected_ids:
        write_result(
            log_dir,
            0,
            {"status": "schema_error", "error": "plates keys must match P01..P20 exactly", "reward": 0},
        )
        return 0

    total_tp = 0
    total_fp = 0
    total_fn = 0
    count_errs: list[int] = []
    plates_passed = 0
    per_plate: dict[str, dict[str, Any]] = {}

    for pid in sorted(expected_ids):
        entry = pred_plates[pid]
        if not isinstance(entry, dict) or set(entry.keys()) != {"centroids"}:
            write_result(
                log_dir,
                0,
                {"status": "schema_error", "plate_id": pid, "error": "entry must contain only key 'centroids'", "reward": 0},
            )
            return 0
        raw_pts = entry["centroids"]
        if not isinstance(raw_pts, list) or len(raw_pts) > MAX_PREDS_PER_PLATE:
            write_result(
                log_dir,
                0,
                {"status": "schema_error", "plate_id": pid, "error": "centroids must be a list of <= 500 pairs", "reward": 0},
            )
            return 0
        pred_pts: list[tuple[float, float]] = []
        for pt in raw_pts:
            if not isinstance(pt, list) or len(pt) != 2:
                write_result(
                    log_dir,
                    0,
                    {"status": "schema_error", "plate_id": pid, "error": "each centroid must be [x, y]", "reward": 0},
                )
                return 0
            x_v, y_v = pt[0], pt[1]
            if isinstance(x_v, bool) or isinstance(y_v, bool) or not isinstance(x_v, (int, float)) or not isinstance(y_v, (int, float)):
                write_result(
                    log_dir,
                    0,
                    {"status": "schema_error", "plate_id": pid, "error": "coordinates must be finite numbers", "reward": 0},
                )
                return 0
            if isinstance(x_v, float) and not math.isfinite(x_v):
                write_result(
                    log_dir,
                    0,
                    {"status": "schema_error", "plate_id": pid, "error": "non-finite x coordinate", "reward": 0},
                )
                return 0
            if isinstance(y_v, float) and not math.isfinite(y_v):
                write_result(
                    log_dir,
                    0,
                    {"status": "schema_error", "plate_id": pid, "error": "non-finite y coordinate", "reward": 0},
                )
                return 0
            if x_v < 0 or x_v >= IMG_W or y_v < 0 or y_v >= IMG_H:
                write_result(
                    log_dir,
                    0,
                    {"status": "schema_error", "plate_id": pid, "error": "coordinate out of bounds", "reward": 0},
                )
                return 0
            try:
                xf, yf = float(x_v), float(y_v)
            except OverflowError:
                write_result(
                    log_dir,
                    0,
                    {"status": "schema_error", "plate_id": pid, "error": "coordinate overflow", "reward": 0},
                )
                return 0
            if not (math.isfinite(xf) and math.isfinite(yf)) or not (0.0 <= xf < IMG_W and 0.0 <= yf < IMG_H):
                write_result(
                    log_dir,
                    0,
                    {"status": "schema_error", "plate_id": pid, "error": f"coordinate out of bounds: [{xf}, {yf}]", "reward": 0},
                )
                return 0
            pred_pts.append((xf, yf))

        gt_pts = [(float(p[0]), float(p[1])) for p in gt_plates[pid]["cyst_centroids"]]
        tp, fp, fn = match_centroids(pred_pts, gt_pts)
        total_tp += tp
        total_fp += fp
        total_fn += fn
        cerr = abs(len(pred_pts) - len(gt_pts))
        count_errs.append(cerr)
        denom = 2 * tp + fp + fn
        f1 = (2.0 * tp / denom) if denom > 0 else 1.0
        ok = f1 >= PLATE_F1_MIN
        if ok:
            plates_passed += 1
        per_plate[pid] = {
            "pred_count": len(pred_pts),
            "gt_count": len(gt_pts),
            "abs_count_err": cerr,
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "f1": round(f1, 4),
            "passed_plate": ok,
        }

    p_denom = 2 * total_tp + total_fp + total_fn
    pooled_f1 = (2.0 * total_tp / p_denom) if p_denom > 0 else 0.0
    pooled_prec = (total_tp / (total_tp + total_fp)) if (total_tp + total_fp) > 0 else 0.0
    pooled_rec = (total_tp / (total_tp + total_fn)) if (total_tp + total_fn) > 0 else 0.0
    count_mae = sum(count_errs) / len(count_errs)
    min_plates_req = math.ceil(PLATE_PASS_FRAC * len(expected_ids))

    passed = (
        pooled_f1 >= POOLED_F1_MIN
        and count_mae <= COUNT_MAE_MAX
        and plates_passed >= min_plates_req
    )
    reward = 1 if passed else 0
    write_result(
        log_dir,
        reward,
        {
            "status": "ok",
            "reward": reward,
            "pooled_f1": round(pooled_f1, 4),
            "pooled_precision": round(pooled_prec, 4),
            "pooled_recall": round(pooled_rec, 4),
            "total_tp": total_tp,
            "total_fp": total_fp,
            "total_fn": total_fn,
            "count_mae": round(count_mae, 4),
            "plates_passed": plates_passed,
            "plates_total": len(expected_ids),
            "plates_required": min_plates_req,
            "per_plate": per_plate,
        },
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
