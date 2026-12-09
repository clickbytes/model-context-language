# Research log

## Chronology

| Month | Work recorded |
|---|---|
| [December 2026](journal/2026-12.md) | Initial metaprompt measurements, H1–H8 handoff series, exact-ID projection, second-family transport attempt, shorter inventory instructions, reporting, R1 handoffs and the expanded R2/S2 matrices |

## Intermediate representations and syntax

![R2 counts source histories with uniquely determined answers. S2 counts complete instruction tokens for each spelling and operation.](docs/figures/expanded-matrices.png)

R2 compares 16 deterministic representations on 256 synthetic histories. S2 counts complete L0 tokens under o200k_base for eight spellings of four operations. The two panels report offline measurements. [Tables, method and reproduction](experiments/expanded-matrices.pl.md) · [Packets, programs and keys](experiments/expanded-matrices.json)

## What survives a handoff?

![R1 correct first answers on two counterfactual histories for eight strategies and four questions.](docs/figures/r1-matrix.png)

R1 changes one proposed event into a confirmation. Closed anchors identified the latest source twice and abstained on the other fields. Providing their three referenced entries per case let a fresh reader recover the full sequence and its consequences. Full history and relation triples also passed both cases. Lowercase action labels explain three exact-match errors elsewhere. [Study report](results/r1.md) · [Measured matrix](results/r1-matrix.json) · [First attempts](results/r1-first-attempts.jsonl)

## Shortening the instruction

![M1s: original English used 67 tokens, terse English 40 and compact arithmetic 35. Each passed all eight Luna cases.](docs/figures/journal-m1s.png)

M1s counts the complete instruction (L0) using o200k_base. Each bar is a different instruction tested on the same eight inventory packets. The 24 first answers establish the displayed scores on this development set. [Study report](results/m1s.md) · [First attempts](results/m1s-first-attempts.jsonl) · [Candidate instructions](experiments/metaprompt_short.py)

## Selecting data before dispatch

![H9: as batch size grows from one to eight records, full JSON input grows to 218 tokens while selecting one row gives a mean of 65.75.](docs/figures/journal-h9.png)

H9 is an offline measurement under o200k_base. At each batch size, every ID is requested once. Both curves include instruction and payload (L0 + L1). At eight records, row selection saved 69.8% of the mean JSON input. [Study report](results/h9.md) · [Input records](experiments/handoff_tables.py) · [Measurement](experiments/handoff_projection.py)

## Charging for both ends of a handoff

![H3 and H4 application input, broken down by encoder input, receiver instructions and receiver data.](docs/figures/handoff-input.png)

Each bar sums application input across the jobs named in its panel. H3 compared four jobs per method; H4 compared three. In H4, writing the selected dialect required more encoder input than writing labeled English, while the two methods used the same total receiver input. [H3 first attempts](results/h3-first-attempts.jsonl) · [H4 first attempts](results/h4-live-first-attempts.jsonl) · [Accounting and decisions](results/handoff-series.md)

## Reproduce the figures

From a recursive checkout, run:

```sh
uv run --no-project --with tiktoken==0.12.0 --with matplotlib==3.10.8 python experiments/plot_journal.py
```

The [renderer](experiments/plot_journal.py) uses the archived answers and the original offline measurement code. It makes no participant calls. The [December entry](journal/2026-12.md) also records H10, where no second-family task answer was obtained.
