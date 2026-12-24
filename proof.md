# PC-8599: Multi-Shard Computational Audit & Parameter-Sweep Dataset (Partial Result)

**Problem:** `PC-8599` — *Persistence of relativistic jets in nearly spherical black-hole accretion*  
**Field:** `astrophysics`  
**Submission type:** Machine-verified **partial computational result / archive audit** (does **not** claim to resolve `PC-8599`).

---

## 1. Problem Scope and Honest Boundary

> Consider a spinning black hole supplied with hot magnetized gas whose angular momentum is low enough for the outer inflow to be nearly spherical. The flow begins without an equilibrium disk or torus. Magnetic flux that reaches the horizon can power a polar relativistic jet by drawing on the black hole’s rotation. Under what supply conditions does the inflow sustain such a jet over many inflow times? Determine how the angular momentum of the supplied gas and the amount and orientation of its ordered magnetic flux affect horizon flux accumulation, jet persistence, and episodes of weakening or shutdown.

**What this submission establishes:**
1. Lossless, SHA-256-indexed archive of `4` completed simulation/sweep shard(s) (`16384` total records; solver source `data/solve.cpp.gz`; zero non-finite entries; `0` reported failures where tracked; `0/0` unique seeds where recorded).
2. Independent pure Python 3 standard-library recomputation (`verify.py` / `verify.sh`) of exact manifest checksums, byte lengths, schema integrity, record counts, and **all `11` numeric summary fields** (`min`, `max`, `mean`, `std`, `count`), plus `3/3` fail-closed tamper rejections.

**What remains open (not claimed here):**
Under what supply conditions does the inflow sustain such a jet over many inflow times?

*(Important scope note: This archive provides reproducible numerical output and statistical diagnostics from our own standalone solver `data/solve.cpp.gz`. It does not replace full convergence studies, experimental measurements, self-consistent first-principles calculations, or analytical proofs required to close `PC-8599`.)*

---

## 2. Archived Shards and Provenance

| Compressed Shard | Schema | Records |
|---|---|---:|
| `results_0.json.gz` | `cases` | 4096 |
| `results_1.json.gz` | `cases` | 4096 |
| `results_2.json.gz` | `cases` | 4096 |
| `results_3.json.gz` | `cases` | 4096 |

- Total records verified: **`16384`**
- Compressed `data/` footprint: **`551.3 KB`** (lossless `gzip -9 -n`, `mtime = 0`)
- Solver metadata sample: `{"problem": "PC-8599", "task": 0, "requested": 4096, "failed": 0}`

---

## 3. Exact Recomputed Summary Statistics

All entries below are recomputed directly from the compressed JSON shards by `verify.py` (relative tolerance `1e-9`; full field table in `summary.json`).

| Field | Count | Min | Max | Mean | Std |
|---|---:|---:|---:|---:|---:|
| `case` | 16384 | 0 | 7 | 3.5 | 2.29129 |
| `coherence` | 16384 | 0.135819 | 20.0521 | 4.02385 | 4.99727 |
| `duty` | 16384 | 0 | 0.975398 | 0.459258 | 0.347171 |
| `ell` | 16384 | 0 | 1.35 | 0.675 | 0.503115 |
| `jetPower` | 16384 | 3.7338e-04 | 15.8236 | 3.08361 | 3.82748 |
| `maxOff` | 16384 | 0.73 | 1180 | 237.894 | 435.922 |
| `meanFlux` | 16384 | 0.0172097 | 4.33336 | 1.38466 | 1.10072 |
| `rep` | 16384 | 0 | 2047 | 1023.5 | 591.207 |
| `restartCount` | 16384 | 0 | 422 | 114.307 | 95.0151 |
| `supply` | 16384 | 1 | 3 | 2 | 1 |
| `tilt` | 16384 | 7.8289e-04 | 1.56946 | 0.776111 | 0.456672 |

---

## 4. Independent Verification

Run `bash verify.sh` (pure Python 3 standard library, zero external dependencies). It verifies:
1. Exact `gz_sha256`, `gz_bytes`, `raw_sha256`, and `raw_bytes` for every artifact in `data/manifest.json`.
2. Zero `NaN`/`Inf` values, schema consistency, record counts, failure totals, and seed uniqueness across all `4` shards.
3. Exact recomputation of all `11` numeric fields in `summary.json`.
4. Fail-closed rejection of `3/3` tamper tests (`bad_manifest_sha`, `perturbed_count`, `perturbed_stat`).

---

## 5. Sources (from problem definition)

- *GRMHD Simulations and Modeling for Jet Formation and Acceleration Region in AGNs*, Universe, (2022) — https://arxiv.org/abs/2201.12608 [posed]
- *[2211.12726] The Effects of Gas Angular Momentum on the Formation of Magnetically Arrested Disks and the Launching of Powerful Jets*, The Astrophysical Journal Letters, (2023) — https://arxiv.org/abs/2211.12726 [progress]
- *Strongly magnetized accretion with low angular momentum produces a weak jet*, The Astrophysical Journal, (2025) — https://arxiv.org/abs/2409.11486 [restated as open]
