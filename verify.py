#!/usr/bin/env python3
"""Pure Python 3 stdlib fail-closed verifier for archived HPC multi-shard audit."""
import gzip
import hashlib
import json
import math
import os
import re
import sys

def sha256_hex(b):
    return hashlib.sha256(b).hexdigest()

def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)

def check_no_nan(obj, path=""):
    if isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            raise AssertionError(f"Non-finite float at {path}: {obj}")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            check_no_nan(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            check_no_nan(v, f"{path}[{i}]")

def extract_records(obj):
    if isinstance(obj, dict):
        if "rows" in obj and isinstance(obj["rows"], list) and obj["rows"] and isinstance(obj["rows"][0], list):
            cols_str = str(obj.get("columns", ""))
            ncols = len(obj["rows"][0])
            if "spinorbit" in cols_str and ncols == 19:
                cols = ["Z","N","r0","a","depth","spinorbit","q","n_Fermi","n_gap","n_l","n_2j","n_sumE","n_resp","p_Fermi","p_gap","p_l","p_2j","p_sumE","p_resp"]
            else:
                toks = re.findall(r'[A-Za-z0-9_]+', cols_str)
                cols = toks[:ncols] if len(toks) >= ncols else [f"c{i}" for i in range(ncols)]
            recs = [dict(zip(cols, row)) for row in obj["rows"] if isinstance(row, list) and len(row) == ncols]
            return "rows", recs
        for k in ("cases", "replicas", "runs", "results", "grid", "ensembles"):
            if k in obj and isinstance(obj[k], list) and obj[k] and isinstance(obj[k][0], dict):
                return k, obj[k]
        if "samples" in obj and isinstance(obj["samples"], dict):
            recs = [v for _, v in sorted(obj["samples"].items(), key=lambda kv: str(kv[0])) if isinstance(v, dict)]
            return "samples", recs
    if isinstance(obj, list) and obj and isinstance(obj[0], dict):
        return "list", obj
    return "scalar_dict", [obj] if isinstance(obj, dict) else []

def verify_once(data_dir, manifest, summary, tamper=None):
    # 1. Manifest SHA-256 and byte-length checks
    for idx, (fn, meta) in enumerate(sorted(manifest["files"].items())):
        fp = os.path.join(data_dir, fn)
        gz = open(fp, "rb").read()
        gz_sha = sha256_hex(gz)
        if tamper == "bad_manifest_sha" and idx == 0:
            gz_sha = "0" * 64
        assert gz_sha == meta["gz_sha256"], f"gz SHA mismatch for {fn}"
        assert len(gz) == meta["gz_bytes"], f"gz bytes mismatch for {fn}"
        raw = gzip.decompress(gz)
        assert sha256_hex(raw) == meta["raw_sha256"], f"raw SHA mismatch for {fn}"
        assert len(raw) == meta["raw_bytes"], f"raw bytes mismatch for {fn}"

    # 2. Recompute all summary statistics from compressed result shards
    total_records = 0
    col_stats = {}
    failed_sum = 0
    seeds = set()
    seed_total = 0
    for sh in summary["shards"]:
        fn = sh["file"]
        raw = gzip.decompress(open(os.path.join(data_dir, fn), "rb").read())
        obj = json.loads(raw.decode("utf-8"))
        check_no_nan(obj, fn)
        kind, recs = extract_records(obj)
        assert kind == sh["schema"], f"schema mismatch {fn}: {kind} != {sh['schema']}"
        assert len(recs) == sh["records"], f"record count mismatch {fn}"
        total_records += len(recs)
        if isinstance(obj, dict) and isinstance(obj.get("failed"), int):
            failed_sum += obj["failed"]
        for rec in recs:
            if not isinstance(rec, dict):
                continue
            if "seed" in rec and isinstance(rec["seed"], (int, str)):
                seed_total += 1
                seeds.add(str(rec["seed"]))
            for k, v in rec.items():
                if is_num(v):
                    fv = float(v)
                    st = col_stats.get(k)
                    if st is None:
                        col_stats[k] = [1, fv, fv * fv, fv, fv]
                    else:
                        st[0] += 1; st[1] += fv; st[2] += fv * fv
                        if fv < st[3]: st[3] = fv
                        if fv > st[4]: st[4] = fv

    exp_total = summary["total_records"] + (1 if tamper == "perturbed_count" else 0)
    assert total_records == exp_total, f"total_records mismatch: {total_records} != {exp_total}"
    if summary["has_failed_field"]:
        assert failed_sum == summary["failed_total"], "failed_total mismatch"
    assert seed_total == summary["seed_total"] and len(seeds) == summary["unique_seeds"], "seed count mismatch"

    checked_cols = 0
    for k, exp in sorted(summary["numeric_stats"].items()):
        assert k in col_stats, f"missing numeric col {k}"
        n, s, s2, mn, mx = col_stats[k]
        mean = s / n
        std = math.sqrt(max(0.0, s2 / n - mean * mean))
        exp_mean = exp["mean"] + (1.0 if tamper == "perturbed_stat" and checked_cols == 0 else 0.0)
        assert n == exp["count"], f"count mismatch {k}"
        assert abs(mn - exp["min"]) <= 1e-9 * max(1.0, abs(exp["min"])), f"min mismatch {k}"
        assert abs(mx - exp["max"]) <= 1e-9 * max(1.0, abs(exp["max"])), f"max mismatch {k}"
        assert abs(mean - exp_mean) <= 1e-9 * max(1.0, abs(exp_mean)), f"mean mismatch {k}"
        assert abs(std - exp["std"]) <= 1e-9 * max(1.0, abs(exp["std"])), f"std mismatch {k}"
        checked_cols += 1
    return total_records, checked_cols

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(here, "data")
    manifest = json.load(open(os.path.join(data_dir, "manifest.json"), "r", encoding="utf-8"))
    summary = json.load(open(os.path.join(here, "summary.json"), "r", encoding="utf-8"))
    n_rec, n_col = verify_once(data_dir, manifest, summary, tamper=None)
    tamper_res = {}
    for tm in ("bad_manifest_sha", "perturbed_count", "perturbed_stat"):
        try:
            verify_once(data_dir, manifest, summary, tamper=tm)
            raise RuntimeError(f"Tamper test {tm} unexpectedly passed")
        except AssertionError:
            tamper_res[tm] = "REJECTED"
    print(f"AUDIT VERIFICATION: PASS")
    print(f"shards={summary['shard_count']} total_records={n_rec} numeric_fields_verified={n_col} failed_total={summary['failed_total']}")
    print(f"seeds={summary['unique_seeds']}/{summary['seed_total']}")
    print(f"manifest_files={len(manifest['files'])}")
    print(f"tamper_tests={tamper_res}")

if __name__ == "__main__":
    main()
