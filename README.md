# Model Context Language

**Can one compact metaprompt tell different language models how to perform a task while preserving accuracy and saving context tokens?** MCL is a research project on that question. A candidate is a complete instruction program plus everything the model needs to read it. Its spelling can evolve across generations.

The first offline measurement of a complete metaprompt gives concise English **67 tokens**, English with evidence operators **97**, and MCL with its legend **98** under the same reference encoding. The M0 instruction candidate loses this size comparison. [Measurement and reproduction command](results/m0.md)

The follow-up inventory study produced a **35-token complete instruction**. Original English (67 tokens), terse English (40) and the compact candidate (35) each passed **8/8** first attempts on Luna xhigh. [Candidate and behavioral results](results/m1s.md)

The **R1 representation study** asks what a metaprompt should tell an agent to retain. Across 28 calls on one pair of short histories, full history, relation triples and anchors with source access each supported two fully correct reads. Full history cost the fewest end-to-end input tokens here. The next generation can choose a representation and an eligible sender/reader pair for a given task. [Complete coordinator prompt in Polish](candidates/r1/metaprompt.pl.md) · [Pilot results and costs](results/r1.md) · [Matrix in JSON](results/r1-matrix.json)

The **S3–S7 permutation studies** test equivalent spellings, changing source order, every ordered subset of four fields, all six layouts of a three-field handoff, and direct indexed reads. On the tested time and provenance queries, sending two selected fields with a complete English instruction cut mean application input from 194.25 to 93.875 tokens and passed all 16 cases on each of two Luna profiles. [Evidence, decisions and exact candidate prompts](results/permutation-series.pl.md)

Two readings of the same history can have different answers. S8–S13 test the last recorded value and the last qualified value, including ordinary prose confirmations. The indexed status predicate used 42.875 mean application input tokens on 16 historical packets and passed all 16 plus eight new cases on both tested profiles. R3 measures how much history a host can discard while preserving both reads. [Model results](results/dual-read-series.pl.md) · [Eleven intermediate packet representations](results/dual-read-retention.pl.md)

The next generation combines both queries in one metaprompt. It used 39.5% fewer application input tokens than two separate calls and returned both typed answers correctly on all 12 reserved jobs per profile. A shorter single-query instruction subsequently passed 16/16 historical and 8/8 fresh cases on each profile at 36.875 mean input tokens on the historical packets. [S14–S18 results, exact syntax and cross-matrix test](results/dual-read-continuation.pl.md)

**208 real participant calls** explored a separate use: handing a compact state to another agent. A model-designed record with readable labels tied a simple English record on six fresh receiver contexts and saved 28 tokens against JSON across those reads. When a packet omitted a proposed time, only access to evidence retaining that fact could recover it. The experiments include actual corrections, two-reader workflows, conditional source lookup and transfer to theater and print on one model family. [Results, cost figure and offline replay](results/handoff-series.md)

![L0 program and legend and L1 user payload enter a participant model through separate channels. A scorer checks its L2 output.](docs/figures/context.svg)

## A program the model can read

The complexity series compares ordinary English, stepped English and notation on matched histories. Standard English passed every active-offer read in S19 on both profiles. Notation passed every budget-constrained portfolio in S20 at an additional 40 input tokens per job. [Tables, tested prompts and reproducible first attempts](results/complexity-series.pl.md)

The first candidate tells the model how to reconcile inventory for a requested lot. Harbor reports stock, Quay reports demand. Revisions must agree before the quantities can be subtracted. These lines are sent in the instruction channel with their decoding legend:

```text
a,b=harbor[lot],quay[lot]
?a.revision!=b.revision:(AUDIT,null)
d=a.units-b.units
?d<0:(SHORT,d)
(READY,d)
```

With 14 units in stock and demand for 9, matching revisions yield `{"decision":"READY","delta":5}`. Changing only the demand revision yields `{"decision":"AUDIT","delta":null}`. That single-field change exposes a compressed instruction that accidentally drops a decision rule. The input reports stay in a separate user message. [Full candidate including its legend](candidates/m0/mcl.txt) · [Language and channel semantics](docs/language.md)

## How generations work

The [nine worked research examples](docs/worked-examples.md) explore repeated rules, pending evidence, ranking, corrections, multi-agent handoffs, literal payloads, artifact references, shared dictionaries and cross-family transfer. Each supplies a changed input and an expected outcome. An additional offline measurement compares five spellings of a repeated stock-check task, including English that uses regular field names.

![M0 measures the full instruction, M1 tests behavior, M2 selects or revises a candidate, and M3 tests transfer to a second family and new tasks.](docs/figures/generations.svg)

An author proposes a spelling. A runner sends the frozen text and identical payloads to each arm. A scorer measures first-attempt usability and a reviewer checks failures against the original data. The next generation can change the language on development tasks. A transfer test uses the frozen program and legend on an unseen model family. The team can split these jobs among up to six agents. [Experiment protocol, roles and advancement rules](experiments/protocol.md)

We track two outcomes separately. **Context footprint** measures how many tokens the receiver must accommodate, including the legend. **Cost per usable result** includes all attempts, paid cache operations, generation and any repairs. A shorter instruction can still be expensive to produce or difficult to follow. Later experiments can compare machine-to-machine handoffs, host expansion and an intermediary between the user and model. [Longer-term research branches](docs/language.md#longer-term-uses)

## Run the development pilot locally

```sh
git clone --recurse-submodules https://github.com/clickbytes/model-context-language.git
cd model-context-language
python -m unittest discover -s experiments -v
python experiments/m0.py prepare
```

The last command prints 12 paired assignments across three instruction arms and four packets. It makes no model calls. Each assignment carries a recorder ID plus two API-style messages. Send only the messages to a participant. The [protocol](experiments/protocol.md) explains how to tokenize the instructions, preserve first attempts and score observations offline.

## Where the evidence lives

The [research log and figures](RESEARCH-LOG.md) link the monthly chronology to measured results, source data and the command for reproducing the plots.

| Path | Contents |
|---|---|
| [Candidate texts](candidates/m0/) | Exact instructions sent for English, operators and MCL |
| [Pilot runner](experiments/m0.py) | Request preparation, token measurement and semantic scoring |
| [M0 results](results/m0.md) | Measured footprint, scope and generation decision |
| [Handoff studies](results/handoff-series.md) | First-attempt records, model-authored dialects, source lookup, costs and domain transfer |
| [Exact-ID projection](results/h9.md) | Select one structured record before sending a packet, or return the lookup directly |
| [Second-family transport](results/h10.md) | Frozen comparison and first-attempt quota failure; behavioral transfer remains open |
| [Prior evidence](docs/evidence.md) | Findings and limitations from the G1–G15 operator studies |
| [Operator submodule](vendor/prompt-syntax-operators) | Upstream experiments pinned to commit `5650eac` |

For an existing checkout, use `git submodule update --init --recursive` to obtain the pinned evidence and packets.
