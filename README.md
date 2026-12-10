# Model Context Language

**Model Context Language (MCL) explores a buffer between the person or agent that specifies a task and the model that carries it out. Today that buffer is a metaprompt.** The author or orchestrator chooses how to express the task in text. It can be an ordinary English instruction, a directive with a few named operators, or a small program the model can read. We test which forms preserve meaning and when they save enough tokens to pay for their legend.

```mermaid
flowchart LR
    author["Author or orchestrator"] --> brief["L0 · Metaprompt buffer<br/>Instructions, local legend, output format"]
    source["User or source documents"] --> packet["L1 · Payload<br/>Task data and evidence"]
    brief --> model["Language model"]
    packet --> model
    model --> answer["L2 · Answer or handoff"]
```

The host sends L0 in the instruction channel and L1 in the user channel. The model interprets L0 directly. Operators qualify a directive in L0, and a program can combine several operations in a specified order. A quoted `[execute]` in L1 stays source text. The host controls tool permissions and supplies each child agent’s instructions explicitly. [Language and channel semantics](docs/language.md)

## A prompt with operators

Two tables disagree about a claim. The author wants a verdict grounded in **Table A**. Here is the full task-specific L0 from the named-operator trial, including the legend the reader received.

```text
Answer the task. [verify][evidence 2: Table A]

[verify] or [?=]: give a supported, contradicted, or unresolved verdict. [evidence 2: SOURCE] or [^^(SOURCE)]: check claims against SOURCE.
```

The ASCII variant used `Answer the task. [?=][^^(Table A)]` with the same legend. The ordinary English control asked, “Assess whether the claim is supported, contradicted, or unresolved using Table A.” All received the same **L1**.

```text
Claim: all samples passed. Table A: 9 passed, 1 failed. Table B: 10 passed, 0 failed.
```

The expected verdict is **contradicted** because Table A records one failure. Changing just the reference to Table B changes the verdict to **supported**. The named variant followed that switch. The taught ASCII variant still based its verdict on Table A. Across all eight G1 tasks, English met 7/8 targets, taught names 6/8 and taught ASCII 6/8. [G1 results](https://github.com/clickbytes/prompt-syntax-operators/blob/5650eac9a91238d19a41cea1d60b94092dec51c7/research/G1-CLIENT-RESULTS.md) · [Operator families, aliases and scope](https://github.com/clickbytes/prompt-syntax-operators/blob/5650eac9a91238d19a41cea1d60b94092dec51c7/OPERATOR_TREE.md)

| What the author specifies | Named operator | ASCII alias |
|---|---|---|
| Give a supported, contradicted or unresolved verdict | `[verify]` | `[?=]` |
| Check the claim against Table A | `[evidence 2: Table A]` | `[^^(Table A)]` |
| Keep the conclusion and decisive support within 12 words | `[brief 2: 12 words]` | `[..12]` |
| Compare two distinct options | `[explore 2: 2 options]` | `[~~2]` |

## A small program in the metaprompt

A reader needs **the last sealed quantity** and **the ID of the last entry**. These can come from different rows. In this S15 example the host knows the column layout `[status, value, ref]`. It sends one instruction and one packet.

**L0 · Complete task metaprompt**

```text
Columns are zero-based. LAST reads the selected column in the last matching row. Return one JSON array of results in query order. Use null for a query with no matching row.
LAST 1 WHERE 0 == "SEALED"
LAST 2
```

**L1 · User payload**

```json
[["SEALED",0,"08"],["HELD",20,"003"]]
```

**L2 · Model answer**

```json
[0,"003"]
```

The first query keeps the numeric zero from the sealed row. The second keeps the leading zeros in the final row’s ID. On **12 reserved histories**, both one bundled call and two separate calls gave both correct values in 12/12 jobs on each Luna profile. Bundling reduced mean instruction-plus-payload input from **109.83 to 66.50 tokens per job**, a **39.5% saving** including the legend. [Candidate guide in Polish](candidates/dual-read/README.pl.md) · [Paired study and first attempts](results/dual-read-continuation.pl.md)

## Which variants look promising?

| Task | Candidate to carry forward | Result on the tested cases |
|---|---|---|
| Reconcile stock and demand | Compact English with arithmetic and explicit outcomes | The complete instruction used 35 tokens. Terse English used 40 and the original used 67. All three passed 8/8 on GPT-6 Luna. [Prompt](candidates/m1s/compact.txt) · [M1s results](results/m1s.md) |
| Read one field of the last qualifying row | `0-based. last([0]=="CONFIRMED")[1]. JSON scalar/null.` | Passed 16/16 historical and 8/8 fresh cases on each profile. Mean full input on the historical packets fell from 42.875 to 36.875 tokens. [S17 results](results/dual-read-continuation.pl.md) |
| Find an offer still active after releases and withdrawals | A conventional English paragraph defining eligible reviewers and the order of decisions | In S19, English scored 12/12 on each profile at 267.1 mean input tokens. The pipeline scored 11/12 on each at 298.1. [Complexity comparison](results/complexity-series.pl.md) |
| Select active offers under one budget and break ties in a specified order | A pipeline that filters offers, enumerates subsets and ranks the feasible choices | In S20, notation scored 10/10 on each profile at 355.5 mean input tokens. English scored 8/10 and 9/10 at 315.5. [Full prompts, packets and costs](results/complexity-series.pl.md) |

The portfolio task shows why an author might spend those extra 40 input tokens. Two offers, P and Q, together filled a budget of 10. Offer R filled it alone. Both English-prompted models returned P and Q. Both pipeline-prompted models returned R, satisfying the second criterion of using fewer offers. This is the ranking excerpt from the tested program. Its full metaprompt also defines the schema, eligibility, legend and JSON output.

```text
| SUBSETS | WHERE sum(quantity)<=budget
| BEST(max sum(quantity), min count, lexicographic min sorted original offer positions)
```

![S20 first-answer scores for English and the pipeline on both Luna profiles, with mean instruction-plus-payload tokens for the same ten ledgers.](docs/figures/s20-portfolio.png)

The two-profile comparisons use GPT-6 Luna and GPT-5.6 Luna at xhigh. The examples come from separate studies. Their spellings can evolve independently. Transfer to another model family remains open. [Research log and figures](RESEARCH-LOG.md)

## What the buffer needs to preserve

The instruction determines how to read a packet. The packet must still contain the facts needed for the question. Across **341 enumerated histories**, the two most recent rows made both the latest value and the latest confirmed value recoverable in **257/341** histories. Keeping the latest row and the latest confirmed row in source order made both recoverable in **341/341**, at **8.04 mean payload tokens**. This assumes the host knows the question when preparing the packet. When the reader could later ask about either of two statuses, keeping the last row of each status covered all three reads at **10.09** tokens. [R3 representation matrix](results/dual-read-retention.pl.md)

In a live follow-up on eight fresh histories, both English and `LAST/WHERE` read the selected rows correctly in 8/8 cases on each profile. English used 56 mean full input tokens and notation used 64. In an agent handoff, the sender chooses what survives in L1 and the receiver gets its reading instructions in L0. [S18 live comparison](results/dual-read-continuation.pl.md) · [Objects, relations, anchors and histories](experiments/expanded-matrices.pl.md) · [Agent handoff trials](results/handoff-series.md)

## How candidates evolve

The longer-term proposal is a shared language for people, orchestrators and model readers. A future intermediary between a client and an LLM server could assemble the brief, select a versioned legend and pass the source packet alongside it. Today an author or runner supplies those messages. The metaprompt trials give us a baseline for testing the cost of a separate service, transfer to another model family, and eventually a model trained to read the language directly. [Research branches](docs/language.md#longer-term-uses)

Each generation freezes the wording, legend, payloads and answer keys before running fresh model sessions. We compare first answers on matched inputs, count the full instruction and payload, and calculate input per correct result. Client usage records cached input, uncached input and output separately. Changed facts, held-back tasks and repeat trials test whether an apparent gain survives. S21 retested the simple English offer prompt with one clarifying sentence. Client failures limited that transfer comparison. [Experiment protocol](experiments/protocol.md) · [S19–S21 tables and limitations](results/complexity-series.pl.md)

| Research trail | Where to start |
|---|---|
| From bracket operators to complete task programs | [Pinned operator research](docs/evidence.md) · [First inventory comparison and legend costs](results/m0.md) |
| Choosing what to retain and how to spell a query | [Coordinator metaprompt](candidates/r1/metaprompt.pl.md) · [Field and source-order permutations](results/permutation-series.pl.md) · [Confirmation in rows and prose](results/dual-read-series.pl.md) |
| When a model needs another source or another agent | [Handoff experiments](results/handoff-series.md) · [Exact-ID projection](results/h9.md) · [Second-family transport trial](results/h10.md) |
| Designs for later generations | [Nine worked examples](docs/worked-examples.md) · [Shared conventions and a possible intermediary](docs/language.md#longer-term-uses) · [Chronological journal](RESEARCH-LOG.md) |

## Reproduce the comparisons

```sh
git clone --recurse-submodules https://github.com/clickbytes/model-context-language.git
cd model-context-language
python -m unittest discover -s experiments
uv run --no-project --with tiktoken==0.12.0 --with matplotlib==3.10.8 python experiments/complexity_report.py s20
```

The last command rebuilds the portfolio comparison and figure locally from archived first attempts. To inspect what a participant would receive in the inventory pilot, run `python experiments/m0.py prepare`. For an existing checkout, `git submodule update --init --recursive` retrieves the pinned operator studies. [Pilot runner](experiments/m0.py) · [Research log](RESEARCH-LOG.md)
