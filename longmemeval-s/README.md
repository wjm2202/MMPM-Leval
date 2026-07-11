# MMPM × LongMemEval-S — reproducible results bundle

Benchmark: LongMemEval-S (cleaned, Sept 2025 release), arXiv:2410.10813. Input: `longmemeval_s_cleaned.json` from `xiaowu0162/longmemeval-cleaned` (sha256 in dataset.md). All 500 instances — including the `_abs` abstention questions — are graded.

Each `runs/<id>/` holds `hypotheses.jsonl` (the gradable `{question_id, hypothesis}` file), `manifest.json` (provenance: git SHA, dataset hash, reader/judge, k, granularity, per-type metrics, Merkle root), `judge-official.txt` (the official grader's output), `extractor_prompt.txt` (typed/hybrid arms only), and `SHA256SUMS`.

Re-grade any arm with the official judge (pins snapshot gpt-4o-2024-08-06):

    cd <longmemeval-repo>/src/evaluation
    python3 evaluate_qa.py gpt-4o <runs/ID/hypotheses.jsonl> <path/to/longmemeval_s_cleaned.json>

**Verify any run in 60 seconds, nothing to install:** `cd runs/<id> && python3 verify.py` (stdlib only, fail-closed — any alteration prints TAMPERED and exits 1; see each run's `VERIFY.md`). The verifier is byte-identical in every run; its sha256 is `ddd8d6f1a09c54f35129b7efffff9097d2104e0782d82b742d5a4d80d0e9c542`.

`SHA256SUMS` covers exactly the files in each folder — `sha256sum -c SHA256SUMS` works too. Each published folder is a lean, verifiable SUBSET of the sealed run bundle; the complete Merkle-rooted file set (including `results.json`) is attested by `manifest.json` (`files` map + `merkle_root`).

Disclosures: reader + judge models, k, granularity, and reading method are in each manifest; per-question fresh substrate (isolation gate: `src/__tests__/longmemeval_adapter_gate.test.ts`). Numbers are on the CLEANED dataset and are not directly comparable to pre-2025-09 numbers on the original release.
