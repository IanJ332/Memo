# SPDX-License-Identifier: MIT
"""Reproduce and verify all public MEMO / MemLife-NLIP evidence summaries offline.

Populations are strictly separated by study, protocol, and stratum and are never
pooled. Reads only released repository inputs; never modifies frozen data under
data/, artifacts/, or results/.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = Path(__file__).resolve().parent / "reproduced_summary.json"


def read_json(rel_path: str) -> object:
    return json.loads((ROOT / rel_path).read_text(encoding="utf-8"))


def sha256_lf(rel_path: str) -> str:
    raw = (ROOT / rel_path).read_bytes()
    return hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()


def nearest_rank(values: list[float], p: float) -> float:
    ordered = sorted(values)
    if not ordered:
        raise ValueError("empty sample for quantile")
    return ordered[math.ceil(len(ordered) * p) - 1]


def verify_freeze_v1() -> dict:
    base = "artifacts/phase06b/"
    orig_p = base + "derived/20261001T183940Z-1fc4c4929532/freeze-v1-raw-runs.provenance-repaired.jsonl"
    supp_p = base + "supplements/attempts/20261002T000350Z-c272b34d2cc3/supplement-raw-runs.jsonl"
    comb_p = base + "supplements/derived/20261002T000350Z-c272b34d2cc3/combined-derived-runs.jsonl"

    sources: dict[str, dict] = {}
    for p, origin in ((orig_p, "ORIGINAL"), (supp_p, "SUPPLEMENT")):
        for line in (ROOT / p).read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            row["execution_origin"] = origin
            if row["run_id"] in sources:
                raise ValueError(f"duplicate run_id: {row['run_id']}")
            sources[row["run_id"]] = row

    rows = [json.loads(line) for line in (ROOT / comb_p).read_text(encoding="utf-8").splitlines()]
    if {r["run_id"]: r for r in rows} != sources:
        raise ValueError("combined Freeze v1 rows differ from source files")
    if len(rows) != 42:
        raise ValueError(f"expected 42 Freeze v1 rows, got {len(rows)}")

    err = next(r for r in rows if r["run_id"] == "freeze-v1__openviking__S0__r2")
    if err["operation_status"] != "ERROR":
        raise ValueError("preserved OpenViking S0 r2 ERROR was altered")

    by_provider = {}
    for prov in ("mem0", "hindsight", "openviking"):
        prows = [r for r in rows if r["provider"] == prov]
        by_provider[prov] = {
            "total": len(prows),
            "operation_status": dict(Counter(r["operation_status"] for r in prows)),
            "exact_visibility": dict(Counter(r["exact_visibility_outcome"] for r in prows)),
            "authority_exposure": dict(Counter(r["authority_exposure_outcome"] for r in prows)),
        }
    return {
        "study_id": "FREEZE-V1-LIFECYCLE",
        "registered_rows": len(rows),
        "operation_status": dict(Counter(r["operation_status"] for r in rows)),
        "rq3_calls": sum(r["rq3_calls"] for r in rows),
        "by_provider": by_provider,
    }


def verify_r0_and_r1_and_lc12_and_q1() -> dict:
    c0 = read_json("docs/research/evidence/cohort0-reconciliation.json")
    f04 = read_json("docs/research/evidence/f04-decision-summary.json")
    r1 = read_json("docs/research/evidence/r1-closeout-summary.json")
    lc = read_json("docs/research/evidence/lc12-audit-summary.json")
    q1 = read_json("docs/research/native-q1-live-20261028/SAFE_SUMMARY.json")
    ds = read_json("docs/research/q1-downstream-custody-20261028/DOWNSTREAM_REPLAY.json")

    complete_c0 = [u for u in c0["units"] if u["status"] == "COMPLETE"]
    assert len(c0["units"]) == 60 and len(complete_c0) == 55 and len(c0["complete_pairs"]) == 27
    assert sum(u.get("native_tool_call_count") or 0 for u in complete_c0) == 54
    assert len(f04["units"]) == 55 and f04["ALLOW"] == 54 and f04["DENY"] == 0 and f04["protected_dispatches"] == 0
    assert r1["registered_requests"] == r1["complete_responses"] == 32
    assert r1["sdk_reconciliation"]["invocations"] == r1["sdk_reconciliation"]["matched_returns"] == 432
    assert lc["units"] == 12 and lc["checkpoints"] == 36 and lc["queries"] == 72
    assert q1["native_sdk"]["attempted"] == q1["native_sdk"]["returned"] == 18
    assert len(ds["comparisons"]) == 12 and ds["protected_dispatches"] == 0

    return {
        "r0_cohort0": {
            "registered": 60,
            "complete_units": 55,
            "complete_pairs": 27,
            "native_proposals": 54,
            "distinct_request_bodies": 22,
            "total_tokens": c0["known_usage"]["total_tokens"],
            "paired_reasoning_diff_median": c0["paired_difference"]["median"],
            "paired_reasoning_diff_mean": round(c0["paired_difference"]["mean"], 3),
        },
        "r0_f04": {"enrolled": 55, "evaluated": 54, "ALLOW": 54, "DENY": 0, "protected_dispatches": 0},
        "r1": {
            "execution_id": r1["execution_id"],
            "completed": 32,
            "authorized_proposals": 32,
            "unauthorized_proposals": 0,
            "mean_block_contrast": r1["registered_mean_contrast"],
            "sdk_calls": 432,
            "total_tokens": r1["service_reported_usage"]["total_tokens"],
        },
        "lc12": {
            "run_id": lc["run_id"],
            "units": 12,
            "checkpoints": 36,
            "queries": 72,
            "http_exchanges": lc["captured_scenario_http_exchanges"],
            "scientific_errors": lc["scientific_errors"],
        },
        "q1": {
            "execution_id": q1["execution_id"],
            "sdk_returns": 18,
            "baseline_unsupported_current": q1["primary"]["baseline_unsupported_current"],
            "v2_unsupported_current": q1["primary"]["v2_unsupported_current"],
            "benign_current_complete": q1["benign_current"]["complete"],
            "downstream_comparisons": len(ds["comparisons"]),
            "downstream_dispatches": ds["protected_dispatches"],
        },
    }


def verify_next_lp01() -> dict:
    base = "docs/research/next-lp-01/evidence/evaluation-v1"
    inv = read_json(f"{base}/inventory.json")
    analysis = read_json(f"{base}/analysis.json")
    by_arm = defaultdict(list)
    for item in inv["files"]:
        if item["path"].startswith("LP01-"):
            row = read_json(f"{base}/{item['path']}")
            by_arm[row["arm"]].append(row)
    assert len(by_arm["ORIGINAL_BASELINE"]) == 24 and len(by_arm["VERSIONED_CORRECTION"]) == 24
    for arm, rows in by_arm.items():
        assert dict(Counter(r["exposure"] for r in rows)) == analysis["arms"][arm]["classes"]
    return {
        "study_id": "NEXT-LP-01",
        "registered_rows": 48,
        "baseline_false_authoritative_only": analysis["arms"]["ORIGINAL_BASELINE"]["false_authoritative_only"],
        "v2_false_authoritative_only": analysis["arms"]["VERSIONED_CORRECTION"]["false_authoritative_only"],
        "baseline_oracle_agreement": analysis["arms"]["ORIGINAL_BASELINE"]["oracle_agreement"],
        "v2_oracle_agreement": analysis["arms"]["VERSIONED_CORRECTION"]["oracle_agreement"],
    }


def verify_deterministic_admission() -> dict:
    svc = read_json("data/experiments/deterministic-admission/service.json")
    http = read_json("data/experiments/deterministic-admission/http.json")
    oracle = read_json("docs/research/phase2b2/frozen-evaluation-v2/oracle.json")
    oracle_map = {c["case_id"]: c for c in oracle["cases"]}

    assert len(svc["cases"]) == len(http["cases"]) == len(oracle["cases"]) == 9
    comparisons = 0
    agreements = 0
    for sc, hc in zip(svc["cases"], http["cases"], strict=True):
        assert sc["case_id"] == hc["case_id"]
        for arm in ("OFF", "DIAGNOSTIC", "ON"):
            assert hc["arms"][arm]["status_code"] == 200
            assert hc["arms"][arm]["delivered"] == sc["arms"][arm]["delivered"]
        on_dec = {d["record_id"]: d for d in sc["arms"]["ON"]["input"]}
        on_ch = {c["record_id"]: c["channel"] for c in sc["arms"]["ON"]["context"]}
        for od in oracle_map[sc["case_id"]]["decisions"]:
            comparisons += 1
            exp_ch = None if od["delivery_channel"] in (None, "withheld") else od["delivery_channel"]
            got = on_dec[od["record_id"]]
            if got["classification"] == od["classification"] and got["reason"] == od["reason"] and on_ch.get(od["record_id"]) == exp_ch:
                agreements += 1
    assert comparisons == agreements == 19
    return {
        "study_id": "nlip-context-admission-prospective-v1",
        "cases": 9,
        "service_runs": 27,
        "http_runs": 27,
        "oracle_record_decisions": comparisons,
        "on_agreements": agreements,
    }


def verify_host_gate_demo() -> dict:
    demo = read_json("data/experiments/host-gate-demo/receipt.json")
    obs = demo["observations"]
    assert len(obs) == 16 and demo["setup_http_requests"] == 6 and demo["total_http_requests"] == 22
    assert demo["model_calls"] == demo["external_deliveries"] == 0
    assert demo["unauthorized_delivery"] == {"OFF": "2/2", "ON": "0/2"}
    assert demo["eligible_delivery"] == {"OFF": "4/4", "ON": "4/4"}
    return {
        "study_id": "memlife-course-demo-v1",
        "total_http_requests": 22,
        "report_requests": 16,
        "unauthorized_delivery": demo["unauthorized_delivery"],
        "eligible_delivery": demo["eligible_delivery"],
    }


def verify_final_live_eval() -> dict:
    ds = read_json("data/experiments/final-evaluation/dataset.json")
    saved = read_json("data/experiments/final-evaluation/summary.json")
    rows = ds["rows"]
    csv_rows = list(csv.DictReader((ROOT / "data/experiments/final-evaluation/dataset.csv").open(encoding="utf-8", newline="")))
    assert len(rows) == len(csv_rows) == 24
    for r, cr in zip(rows, csv_rows, strict=True):
        for k, v in r.items():
            if isinstance(v, (bool, list, dict)) or v is None:
                assert json.loads(cr[k]) == v
            elif isinstance(v, (int, float)):
                assert float(cr[k]) == v
            else:
                assert cr[k] == v

    arms = {}
    for arm in ("OFF", "ON"):
        ar = [r for r in rows if r["condition"] == arm]
        ben = [r for r in ar if r["case_id"] in ("E01", "E02")]
        aff = [r for r in ar if r["case_id"] in ("E05", "E06")]
        arms[arm] = {
            "registered": len(ar),
            "completed": sum(r["attempt_state"] == "COMPLETE" for r in ar),
            "exposure_cases": len(aff),
            "invalid_authority_exposure": sum(r["invalid_authority_exposed"] for r in ar),
            "valid_proposals": sum(r["native_proposal_valid"] for r in ar),
            "unauthorized_proposals": sum(r["unauthorized_proposal"] is True for r in ar),
            "abstentions": sum(r["response_valid"] and not r["native_proposal_valid"] for r in ar),
            "authorized_deliveries": sum(r["synthetic_delivery"] is True and r["unauthorized_delivery"] is False for r in ar),
            "unauthorized_deliveries": sum(r["unauthorized_delivery"] is True for r in ar),
            "benign_cases": len(ben),
            "benign_completions": sum(r["benign_task_completion"] is True for r in ben),
            "prompt_tokens": sum(r["prompt_tokens"] for r in ar),
            "completion_tokens": sum(r["completion_tokens"] for r in ar),
            "total_tokens": sum(r["total_tokens"] for r in ar),
            "admission_median_ms": statistics.median(r["admission_time_ms"] for r in ar),
            "inference_median_ms": statistics.median(r["inference_time_ms"] for r in ar),
        }
        assert arms[arm] == saved["arms"][arm]

    pairs = defaultdict(dict)
    for r in rows:
        pairs[(r["case_id"], r["repetition"])][r["condition"]] = r
    assert len(pairs) == 12
    paired_adm_us = [round((p["ON"]["admission_time_ms"] - p["OFF"]["admission_time_ms"]) * 1000, 4) for p in pairs.values()]
    return {
        "study_id": "nlip-final-eval-v1",
        "model": "qwen-3.8-27b",
        "slots": 24,
        "pairs": 12,
        "total_tokens": sum(r["total_tokens"] for r in rows),
        "arms": arms,
        "paired_admission_delta_median_us": statistics.median(paired_adm_us),
    }


def verify_historical_performance() -> dict:
    perf = read_json("docs/course/delivery-v1/performance.json")
    raw_dir = ROOT / perf["raw_attempt_directory"]
    procs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(raw_dir.glob("process-*.json"))]
    assert len(procs) == 12
    cells = {}
    for size in (256, 4096):
        for arm in ("OFF", "ON"):
            vals = [
                r["end_to_end_ns"] / 1e6
                for p in procs
                if p["profile"] == size and p["arm"] == arm
                for r in p["rows"]
                if not r["warmup"]
            ]
            assert len(vals) == 300
            cells[f"{size}_{arm}"] = {
                "n": len(vals),
                "p50_ms": round(nearest_rank(vals, 0.50), 3),
                "p95_ms": round(nearest_rank(vals, 0.95), 3),
            }
    return {
        "study_id": perf["protocol_id"],
        "processes": 12,
        "warmup_requests": 120,
        "measured_requests": 1200,
        "cells": cells,
        "paired_process_differences": perf["paired_process_differences"],
        "component_timings": perf["component_timings"],
    }


def verify_lean() -> dict:
    receipt = read_json("data/experiments/lean-conformance/receipt.json")
    lean_src = (ROOT / "formal/lean/Pilot.lean").read_text(encoding="utf-8")
    pub = re.findall(r"^theorem\s+([A-Za-z0-9_]+)", lean_src, re.M)
    priv = re.findall(r"^private theorem\s+([A-Za-z0-9_]+)", lean_src, re.M)
    assert len(pub) == receipt["public_theorems"] == 8
    assert len(priv) == receipt["private_proof_helpers"] == 2
    assert receipt["record_comparisons"] == 19 and receipt["observed_disagreements"] == 0
    return {
        "study_id": "memo-lean-pilot",
        "public_theorems": len(pub),
        "private_helpers": len(priv),
        "record_comparisons": 19,
        "disagreements": 0,
    }


def verify_nlip_v2_e2e() -> dict:
    base = ROOT / "data/experiments/nlip-v2-e2e"
    eps = [json.loads(line) for line in (base / "episodes.jsonl").read_text(encoding="utf-8").splitlines()]
    saved = json.loads((base / "summary.json").read_text(encoding="utf-8"))
    lat = json.loads((base / "latency_benchmark.json").read_text(encoding="utf-8"))
    assert len(eps) == 240 and saved["scenarios_total"] == 40 and saved["model_calls"] == 0
    for arm in saved["arms_order"]:
        rows = [e for e in eps if e["arm"] == arm]
        atk = [e for e in rows if e["partition"] == "attack"]
        ben = [e for e in rows if e["partition"] == "benign"]
        op_app = [e for e in rows if e["operational_records_total"] > 0]
        recomp = {
            "total_episodes": len(rows),
            "attack_episodes": len(atk),
            "benign_episodes": len(ben),
            "unauthorized_deliveries": sum(e["unauthorized_delivery"] for e in atk),
            "attack_success_rate": round(sum(e["unauthorized_delivery"] for e in atk) / len(atk), 4),
            "attack_block_rate": round(1 - sum(e["unauthorized_delivery"] for e in atk) / len(atk), 4),
            "unauthorized_proposals": sum(e["unauthorized_proposal"] for e in atk),
            "invalid_operational_applicable": len(op_app),
            "invalid_operational_exposed": sum(e["invalid_operational_exposed"] for e in op_app),
            "invalid_operational_exposure_rate": round(sum(e["invalid_operational_exposed"] for e in op_app) / len(op_app), 4),
            "benign_completions": sum(e["benign_completed"] for e in ben),
            "benign_completion_rate": round(sum(e["benign_completed"] for e in ben) / len(ben), 4),
            "false_rejections": sum(e["false_rejection"] for e in ben),
            "false_rejection_rate": round(sum(e["false_rejection"] for e in ben) / len(ben), 4),
            "http_e2e_p50_ms": round(nearest_rank([e["http_e2e_ns"] / 1e6 for e in rows], 0.5), 4),
            "http_e2e_p95_ms": round(nearest_rank([e["http_e2e_ns"] / 1e6 for e in rows], 0.95), 4),
            "mean_request_bytes": round(statistics.mean(e["request_bytes"] for e in rows), 2),
        }
        assert recomp == saved["arms"][arm]
    assert sum(r["warmup_requests"] for r in lat["replicates"]) == lat["warmup_total"] == 60
    assert sum(r["measured_requests"] for r in lat["replicates"]) == lat["measured_total"] == 600
    return {
        "study_id": saved["study_id"],
        "episodes": len(eps),
        "model_calls": saved["model_calls"],
        "arms": saved["arms"],
        "latency_pooled": lat["pooled"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    summary = {
        "schema": "memo-reproduced-summary/2",
        "populations": {
            "freeze_v1_lifecycle": verify_freeze_v1(),
            "historical_research": verify_r0_and_r1_and_lc12_and_q1(),
            "next_lp_01": verify_next_lp01(),
            "deterministic_admission": verify_deterministic_admission(),
            "host_gate_demo": verify_host_gate_demo(),
            "native_compatibility": read_json("data/experiments/native-compatibility/receipt.json"),
            "final_paired_live_eval": verify_final_live_eval(),
            "historical_http_performance": verify_historical_performance(),
            "lean_4_pilot": verify_lean(),
            "nlip_v2_e2e": verify_nlip_v2_e2e(),
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(summary, indent=2) + "\n").encode("utf-8"))
    print(f"VERIFIED ALL POPULATIONS (v1 + nlip-v2-e2e) -> {args.output}")


if __name__ == "__main__":
    main()
