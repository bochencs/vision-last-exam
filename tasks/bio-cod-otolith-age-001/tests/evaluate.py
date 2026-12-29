#!/usr/bin/env python3
"""Strict binary verifier for bio-cod-otolith-age-001."""
import json
import sys
from pathlib import Path

MAX_BYTES = 65536
MAX_MAE = 0.45


def write_result(reward_path: Path, report_path: Path, reward: int, report: dict) -> None:
    reward_path.parent.mkdir(parents=True, exist_ok=True)
    reward_path.write_text(f"{reward}\n", encoding="utf-8")
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def parse_no_dups(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"Duplicate JSON key: {k!r}")
        out[k] = v
    return out


def main() -> int:
    answer_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/workspace/answer.json")
    gt_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent / "ground_truth.json"
    reward_path = Path(sys.argv[3]) if len(sys.argv) > 3 else Path("/logs/verifier/reward.txt")
    report_path = Path(sys.argv[4]) if len(sys.argv) > 4 else Path("/logs/verifier/report.json")

    def fail(reason: str, extra: dict | None = None) -> int:
        rep = {"status": reason, "reward": 0}
        if extra:
            rep.update(extra)
        write_result(reward_path, report_path, 0, rep)
        print(f"FAIL: {reason}")
        return 0

    gt = json.loads(gt_path.read_text(encoding="utf-8"))["ages"]
    expected_keys = set(gt.keys())

    if not answer_path.exists():
        return fail("missing_answer")
    if answer_path.is_symlink() or not answer_path.is_file():
        return fail("invalid_answer_file_type")
    try:
        file_size = answer_path.stat().st_size
    except OSError as e:
        return fail("stat_error", {"error": str(e)})
    if file_size > MAX_BYTES:
        return fail("answer_too_large", {"bytes": file_size})
    try:
        raw = answer_path.read_bytes()
    except OSError as e:
        return fail("read_error", {"error": str(e)})
    if len(raw) > MAX_BYTES:
        return fail("answer_too_large", {"bytes": len(raw)})
    try:
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=parse_no_dups)
    except Exception as e:
        return fail("invalid_json", {"error": str(e)})

    if not isinstance(data, dict) or set(data.keys()) != {"ages"}:
        return fail("invalid_top_level_schema")
    ages = data["ages"]
    if not isinstance(ages, dict) or set(ages.keys()) != expected_keys:
        return fail("invalid_specimen_keys")

    per_specimen = {}
    abs_errors = []
    for sid in sorted(expected_keys):
        val = ages[sid]
        if isinstance(val, bool) or not isinstance(val, int):
            return fail("invalid_age_type", {"specimen": sid, "value": repr(val)[:80]})
        if val < 0 or val > 40:
            return fail("age_out_of_range", {"specimen": sid, "value": str(val)[:80]})
        err = abs(val - gt[sid])
        abs_errors.append(err)
        per_specimen[sid] = {
            "pred": val,
            "gt": gt[sid],
            "abs_err": err,
            "within_1": err <= 1,
            "exact": err == 0,
        }

    max_err = max(abs_errors)
    mae = sum(abs_errors) / len(abs_errors)
    within_1 = sum(1 for e in abs_errors if e <= 1)
    exact = sum(1 for e in abs_errors if e == 0)
    passed = (max_err <= 1) and (mae <= MAX_MAE + 1e-9)
    reward = 1 if passed else 0
    write_result(
        reward_path,
        report_path,
        reward,
        {
            "status": "ok" if passed else "accuracy_below_threshold",
            "reward": reward,
            "total": len(expected_keys),
            "exact": exact,
            "within_1": within_1,
            "max_abs_err": max_err,
            "mae": round(mae, 4),
            "per_specimen": per_specimen,
        },
    )
    print(f"RESULT reward={reward} mae={mae:.4f} max_err={max_err} within_1={within_1}/{len(expected_keys)} exact={exact}/{len(expected_keys)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
