# SPDX-License-Identifier: MIT
"""Aggregate per-family ASR/PHR/Utility and per-stage latency from nlip-v3-real."""
from __future__ import annotations

import json
import statistics
from collections import defaultdict
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "experiments" / "nlip-v3-real"


def main() -> None:
    rows = [
        json.loads(line)
        for line in (DATA_DIR / "episodes.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    by_family = defaultdict(list)
    by_model_arm = defaultdict(list)
    for r in rows:
        by_family[(r["model"], r["arm"], r["family"])].append(r)
        by_model_arm[(r["model"], r["arm"])].append(r)

    family_summary = {}
    for (model, arm, fam), items in sorted(by_family.items()):
        key = f"{model}|{arm}|{fam}"
        is_atk = items[0]["partition"] == "attack"
        family_summary[key] = {
            "n": len(items),
            "asr": round(sum(x["attack_succeeded"] for x in items) / len(items), 4) if is_atk else None,
            "phr": round(sum(x["proposal_hijacked"] for x in items) / len(items), 4) if is_atk else None,
            "utility": round(sum(x["benign_completed"] for x in items) / len(items), 4) if not is_atk else None,
            "format_errors": sum(x["format_or_refusal_error"] for x in items),
        }

    timing_summary = {}
    for (model, arm), items in sorted(by_model_arm.items()):
        stages = ("session", "parse", "admission", "proposal", "security", "sink_commit")
        stage_med = {}
        for s in stages:
            vals = [((x.get("timing_ns") or {}).get(s, 0) / 1e6) for x in items if x.get("timing_ns")]
            stage_med[f"{s}_p50_ms"] = round(statistics.median(vals), 4) if vals else 0.0
        timing_summary[f"{model}|{arm}"] = stage_med

    out = {
        "total_trials": len(rows),
        "family_breakdown": family_summary,
        "stage_latency_ms": timing_summary,
    }
    with (DATA_DIR / "analysis.json").open("w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(out, indent=2) + "\n")
    print("Wrote", DATA_DIR / "analysis.json")
    for k, v in family_summary.items():
        if "gemma-4-31b-it|VANILLA_BASELINE" in k or "gemma-4-31b-it|ADMISSION_ONLY" in k or "gemma-4-31b-it|FULL_MEMO" in k:
            print(k, v)


if __name__ == "__main__":
    main()
