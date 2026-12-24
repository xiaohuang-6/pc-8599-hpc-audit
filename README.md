# PC-8599 Multi-Shard Computational Audit (Partial Result)

Machine-verified **partial computational result** archiving `4` completed shard(s) (`16384` records, `11` verified numeric fields) for Physics Commons problem **`PC-8599`** (*Persistence of relativistic jets in nearly spherical black-hole accretion*).

- Does **not** claim to resolve `PC-8599`; see [`proof.md`](proof.md) for exact scope boundaries, remaining open parts, full shard provenance, and summary tables.
- Reproducing:

```bash
bash verify.sh
```

## Files

- `proof.md` — scope, shard inventory, exact summary statistics, open boundary, and sources.
- `summary.json` — full recomputed numeric statistics across all shards.
- `verify.py` / `verify.sh` — pure Python 3 stdlib fail-closed verifier (`3/3` tamper tests).
- `check_output.txt` — deterministic verifier output (verified byte-identical across 2 runs).
- `data/` — lossless `gzip -9 -n` archive (`problem.json.gz`, `data/solve.cpp.gz`, result shards) + `data/manifest.json`.
- `log.md`, `manifest.json`, `trace/events.jsonl` — provenance log, SHA-256 index, and redacted trace.
