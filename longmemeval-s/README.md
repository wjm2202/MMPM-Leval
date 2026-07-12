# MMPM × LongMemEval-S — reproducible results bundle

Benchmark: LongMemEval-S (cleaned, Sept 2025 release), arXiv:2410.10813. Input: `longmemeval_s_cleaned.json` from `xiaowu0162/longmemeval-cleaned` (sha256 in dataset.md). All 500 instances — including the `_abs` abstention questions — are graded.

Each `runs/<id>/` holds `hypotheses.jsonl` (the gradable `{question_id, hypothesis}` file), `manifest.json` (provenance: git SHA, dataset hash, reader/judge, k, granularity, per-type metrics, Merkle root), `judge-official.txt` (the official grader's output), `extractor_prompt.txt` (typed/hybrid arms only), and `SHA256SUMS`.

Re-grade any arm with the official judge (pins snapshot gpt-4o-2024-08-06):

    cd <longmemeval-repo>/src/evaluation
    python3 evaluate_qa.py gpt-4o <runs/ID/hypotheses.jsonl> <path/to/longmemeval_s_cleaned.json>

**Verify any run in 60 seconds, nothing to install:** `cd runs/<id> && python3 verify.py` (stdlib only, fail-closed — any alteration prints TAMPERED and exits 1; see each run's `VERIFY.md`). The verifier is byte-identical in every run; its sha256 is `ddd8d6f1a09c54f35129b7efffff9097d2104e0782d82b742d5a4d80d0e9c542`.

`SHA256SUMS` covers exactly the files in each folder — `sha256sum -c SHA256SUMS` works too. Each published folder is a lean, verifiable SUBSET of the sealed run bundle; the complete Merkle-rooted file set (including `results.json`) is attested by `manifest.json` (`files` map + `merkle_root`).

Disclosures: reader + judge models, k, granularity, and reading method are in each manifest; per-question fresh substrate (isolation gate: `src/__tests__/longmemeval_adapter_gate.test.ts`). Numbers are on the CLEANED dataset and are not directly comparable to pre-2025-09 numbers on the original release.

## The runs — what each folder is and how it was produced

All arms share the same dataset, the same reader and judge models, the same retrieval parameters, and per-question throwaway substrates — **the only variable between them is the ingest condition** described below. Accuracy figures are deliberately NOT repeated here: see `RESULTS.md`, and verify any number via that run's `verify.py`.

### `runs/20260709_raw_full-500_0c034b0`

Zero-LLM ingest: session transcripts stored as untyped event chunks — no extractor, no typing, no graph. The substrate-only baseline; every other arm is measured against it.

Conditions: 500 questions · reader `claude-sonnet-5` (chain-of-note) · retrieval k=10 at session granularity, 30000-token reader context · fresh per-question substrate. Sealed 2026-07-09 at git `26ebcdb` (clean) · Merkle root `9d46f2e8129d…`.

### `runs/20260710_typed_full-500_d53ca3f`

Typed ingest: each session converted to typed, named, edge-linked atoms by a `claude-haiku-4-5` extractor running prompt **v1** (verbatim in this folder's `extractor_prompt.txt`, sha256 `d6f2e5bd6dcc…`). The original extraction prompt: user-side focus, 2–8 atoms per session.

Conditions: 500 questions · reader `claude-sonnet-5` (chain-of-note) · retrieval k=10 at session granularity, 30000-token reader context · fresh per-question substrate. Sealed 2026-07-10 at git `00843c2` (clean) · Merkle root `7e240b3fc651…`.

### `runs/20260711_typed_full-500_bd6759f`

Typed ingest: each session converted to typed, named, edge-linked atoms by a `claude-haiku-4-5` extractor running prompt **v3** (verbatim in this folder's `extractor_prompt.txt`, sha256 `2b5c8967e10a…`). The skill-guided prompt: both conversation sides are extracted (assistant contributions are first-class memory) plus the atom-encoding laws (one askable per atom, vocabulary preservation, sibling-stem hygiene), 2–12 atoms per session.

Conditions: 500 questions · reader `claude-sonnet-5` (chain-of-note) · retrieval k=10 at session granularity, 30000-token reader context · fresh per-question substrate. Sealed 2026-07-11 at git `fe8c13d` (clean) · Merkle root `e8f6ee4245b1…`.
