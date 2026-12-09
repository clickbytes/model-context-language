# Handoff research: correction, coverage and cost

These synthetic first-attempt trials investigate how to compress a **state passed between agents**. The original M0 study measures a complete instruction program. In these handoff studies the receiver's rules remain in L0; the actual encoded state arrives as L1 data. Every participant ran in a fresh Codex CLI 0.174.0 session with GPT-6 Luna at xhigh through the pinned no-tools client.

| Iteration | Decision made from the evidence | New physical calls |
|---|---|---:|
| [H1: compare four handoffs](h1.md) | JSON had the smallest complete receiver input. Dependency synonyms exposed an underspecified strict output key. | 28 |
| [H1b: name the allowed IDs](h1-vocabulary.md) | A receiver-side vocabulary repaired history and English-summary reads. Structured readers kept copying upstream phrases. | 44 |
| [H1c: teach the producer](h1-vocabulary.md) | With vocabulary at both stages, downstream structured answers passed 8/8. One noncanonical packet was repaired by its reader. | 16 |
| [H2c: ask an unannounced question](h2.md) | Two histories collided in both structured encodings. English summaries happened to preserve the hidden difference. | 11 |
| [H2d: label the missing information](h2.md) | Naming the stored time “confirmed” prompted justified abstention on both twin queries. | 6 |
| [H3: two known questions](h3.md) | An explicitly preserved proposal was recovered across four new jobs in every format. JSON beat the positional dialect on full receiver context. | 44 |
| [H4: evolve a dialect](h4.md) | Three designer calls produced readable conventions. The winner matched labeled English on fresh readers, with a larger encoder prompt. | 3 + 27 |
| [H5: route by coverage](h5-h6.md) | Retrieval repaired out-of-scope queries. A typed scope let the host avoid two speculative model reads. | 9 |
| [H6: host rendering](h5-h6.md) | A deterministic renderer reproduced all 18 H4 receiver inputs from three actual structured extractions. Retrospective reuse. | 0 |
| [H7: transfer the layout](h7.md) | JSON and learned labels each passed 4/4 theater and print jobs with one shared extraction per log. | 20 |
| [H8: batch records](h8.md) | Canonical CSV used 144 tokens for eight records; a positional alternative with a legend used 146. The size gate stopped this live branch. | 0 |

The original H2 and H2b conditional gates never opened. H2c uses the corrected producer cohort. The complete series contains **208 distinct physical calls** with 1,119,137 uncached input tokens, 1,380,352 cached input tokens and 33,421 output tokens. Every call returned usage. Summed request durations were 1,416.59 seconds; multiple workers ran concurrently. These totals count each capture once across the studies and exclude tooling and authoring overhead. Logical comparisons inside paired studies can reuse a physical call.

![Application inputs across H3 and H4, separating encoder input, receiver instructions and receiver data. In H3 JSON totals 1,192 tokens versus 1,308 for positional MCL. In H4 labeled English totals 789 versus 981 for the learned labels.](../docs/figures/handoff-input.png)

## What to build with this evidence

For a known family of queries, extract typed fields once and validate them. Compare rendering those fields as minimal JSON and as labeled text before adding a separate decoder legend. Preserve an immutable source reference and an explicit coverage declaration for questions beyond the encoded state. A short log with few readers can still be cheaper to send in full. An unknown source, missing evidence and a confirmed empty list should be different states.

For the next generation, freeze the label pattern and output semantics. Pair minimal JSON, labeled English and the learned labels on independently written, reserved tasks and at least one additional model family. Use the same extracted states for the decoding comparison, then run a separate end-to-end comparison including fresh extractions. Predeclare first-attempt exact field recovery, explicit abstention on unanswerable queries, and full receiver token use. Require a worthwhile improvement over the strongest baseline before promoting a language.

The [next-generation design](../experiments/next-generation.md) starts with a cheap multi-record screen and gives a sample-size rationale for a conditional two-family confirmation.

## Sensitivity to the reference tokenizer

Recounting the exact same receiver requests with cl100k_base left the comparisons in the same order. Across H4 the learned layout and labeled English still tied at 285 tokens; JSON used 309 instead of 313. Across H7 the learned layout took 290 tokens in both encodings and JSON took 322 under cl100k_base versus 328 under o200k_base. In H3 the positional dialect grew from 496 to 498 while JSON fell from 420 to 412. These are counts of the same captured text. A second tokenizer is not evidence about another model's behavior. [Offline recount](../experiments/handoff_tokenizers.py)

## Reproduce the series offline

From a recursive checkout:

```sh
python -m unittest discover -s experiments -v
uv run --no-project --with tiktoken==0.12.0 python experiments/replay_handoffs.py --section total
uv run --no-project --with tiktoken==0.12.0 python experiments/replay_handoffs.py --section H5_accounting
uv run --no-project --with tiktoken==0.12.0 --with matplotlib==3.10.8 python experiments/plot_handoffs.py
```

Omit `--section` for all live case scores, selected design and physical/logical accounting. Replay verifies the exact sender-to-receiver messages, recorded wrappers, model profile, first-attempt IDs, study grids and source references. It makes no model calls. Run `uv run --no-project --with tiktoken==0.12.0 python experiments/handoff_tables.py` for the separate H8 screen. Each linked report gives its evidence and method. For an independent live replication use the individual runner's `collect` command with a fresh output filename and an authorized client. A failed or partial collection remains a separate series.
