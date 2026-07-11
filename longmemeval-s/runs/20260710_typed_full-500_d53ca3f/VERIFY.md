# Verify this bundle — 60 seconds, nothing to install

Run 20260710_typed_full-500_d53ca3f — official accuracy 76.6% (gpt-4o judge)

```
python3 verify.py        # Windows: py -3 verify.py
```

`VERIFIED` + exit code 0 means every shipped file is byte-identical to what was
sealed (Merkle root `7e240b3fc651250e…`). Any alteration —
a flipped byte, a missing file, a planted file, an edited manifest — prints
`TAMPERED` and exits 1. The verifier is ~140 readable lines of Python stdlib;
reading it IS the audit.

**What this does NOT prove:** that the run was honest — only that nothing
changed after sealing. To reproduce the score yourself, use the benchmark
author's own grader (no MMPM code involved):

```
git clone https://github.com/xiaowu0162/longmemeval
cd longmemeval && python3 -m venv .venv && .venv/bin/pip install -r requirements-lite.txt 'httpx<0.28'
cd src/evaluation && ../../.venv/bin/python evaluate_qa.py gpt-4o <this-dir>/hypotheses.jsonl <dataset>
```

The dataset is not redistributed; fetch `longmemeval_s_cleaned.json` from
HF `xiaowu0162/longmemeval-cleaned` and compare its sha256 to `manifest.json`.

**Merkle spec** (reimplement in any language): leaf strings are `<name>:<sha256>`
for every entry in `manifest.files`, sorted; each leaf hashes as
`sha256("leaf:" + leafString)`; parents as `sha256("node:" + left + right)`;
an odd node pairs with itself; the final hex digest must equal
`manifest.merkle_root`.

**Known limitation:** `verify.py` cannot vouch for itself. It is byte-identical
across every published run (diff any two), and its sha256 is published in the
repo root README and release notes.
