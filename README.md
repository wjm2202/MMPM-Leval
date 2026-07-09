# MMPM × LongMemEval-S — Reproducible Results

Independently verifiable [LongMemEval](https://github.com/xiaowu0162/longmemeval) (V1, cleaned split) results for **MMPM** — Markov-Merkle Predictive Memory (a.k.a. Parametric Memory).

Every run in this repo is a **content-addressed, hash-sealed bundle**: you can verify it byte-for-byte and re-grade it yourself. That is the point of this repo — not to ask you to trust a number, but to let you reproduce it.

> **Status: scaffold.** Numbers land here only after a clean, single-config full-500 run is graded by the official `evaluate_qa.py` GPT-4o judge. Anything published here has passed that gate. See [`results/`](results/).

## What's measured

LongMemEval-S (cleaned, 500 questions, ~115k-token multi-session haystacks), reported in **two ingest modes**:

- **`raw`** — zero-LLM ingest (untyped transcript chunks). The floor: competitive recall with *no LLM in the ingest loop*.
- **`typed`** — the extractor LLM converts sessions into typed, named, edge-linked atoms. The number in the audience's native language (LLM-at-ingest, like Zep / Mem0 / Graphiti).

The honest framing: on this benchmark an LLM in the ingest pipeline buys little QA lift over the raw floor — and MMPM adds cryptographically verifiable, tamper-evident provenance that no other system on the leaderboard has.

## Layout

```
results/
  RESULTS.md            # headline table (generated)
  dataset.md            # dataset pointer + sha256 (not redistributed)
  extractor_prompt.txt  # the typed-ingest extractor prompt, verbatim
  runs/<run-id>/
    hypotheses.jsonl    # model answers — grade these with the official judge
    manifest.json       # full provenance (git SHA, dataset hash, models, k, judge, Merkle root)
    SHA256SUMS          # integrity of the bundle
```

Run IDs are self-describing: `<date>_<mode>_<scope>_<contenthash>`.

## Verify any run yourself

```bash
cd results/runs/<run-id>
sha256sum -c SHA256SUMS                       # bundle integrity
# re-grade the published number with the official judge:
git clone https://github.com/xiaowu0162/longmemeval /tmp/lme && cd /tmp/lme/src/evaluation
OPENAI_API_KEY=… python3 evaluate_qa.py gpt-4o <path>/hypotheses.jsonl <path>/longmemeval_s_cleaned.json
```

## Methodology & disclosures

Stated up front to preempt "you cheated":

- **Reader:** `claude-sonnet-5`, chain-of-note ("con") reading, k=10, session granularity.
- **Official judge:** GPT-4o via the benchmark's own `evaluate_qa.py` (an in-house judge is used only during development; published numbers are GPT-4o-graded).
- **Dataset:** the 2025/09 *cleaned* split (`xiaowu0162/longmemeval-cleaned`); most prior numbers used the original split — noted where it matters.
- **Isolation:** a fresh substrate per question — no cross-question contamination; extraction never sees the questions or answer labels.
- **Extractor prompt:** published verbatim (`results/extractor_prompt.txt`); it is the generic MMPM storage rulebook, with no LongMemEval-specific hints.
- **Precedent:** LLM-at-ingest is standard (Zep/Graphiti graph extraction, Mem0 fact extraction); the `typed` mode is structurally the same.
- **Honest limits:** Markov arcs + decay are structurally unexercised on a fresh-per-question substrate; the preference category is bounded by the static embedder; the measured 83.7% union-of-arms is reranker headroom (future work), not a claimed number.

## License

See [`LICENSE`](LICENSE).
