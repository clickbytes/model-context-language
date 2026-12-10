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

## Who writes the brief, and when should a gate run?

**Keep the instruction boundary on every request. Use an extra review call selectively.** The current runner can implement this boundary while assembling L0 and L1. A separate network intermediary is a future deployment option. An author can send a clear, read-only instruction directly. A host that already knows the approved source can bind it locally. A model can check its own interpretation with a prompt operator. When the owner's preference is missing, asking the owner supplies information that another pass over the same prompt cannot recover.

| Who writes L0 | Usually sufficient | When the gate should intervene |
|---|---|---|
| A person | Send the person's clear instruction with its source packet | Ask a specific question when the answer depends on an unresolved choice |
| A person with a model | Accept edits that preserve the approved source, goal and scope | Show a proposed change to one of those decisions. Apply it when the owner confirms it or has already authorized that default |
| A model working under delegation | Validate the proposed fields against the parent brief, bind the source and dispatch | Hold work outside the delegation. The host checks real call budgets and permissions before dispatching a child |

For a task that requires choosing a source, the host can use this decision tree.

```mermaid
flowchart TD
    author["Person · person with model · delegated model"] --> owner{"Is the source bound by the owner or a delegated rule?"}
    owner -->|Yes| check{"Can the host check the draft locally?"}
    owner -->|No| ask["Ask the owner which source to use"]
    ask -->|New choice| check
    check -->|Yes| bind["Bind the approved source"]
    check -->|Free-form brief| direct["Send a clear brief directly, or request a check if interpretation is uncertain"]
    bind --> read["Model reads L0 with the original L1"]
    direct --> read
    read --> out["Validate the result when correctness is observable"]
```

In the **S22** trial the draft suggested `Plan`. The owner had approved neither source. The correct response was `{"ask":"source"}`. With an explicit fallback of `Registry`, the worker could proceed and return `{"value":7}`.

<details>
<summary>Full S22 operator metaprompt and source packet</summary>

**L0 · System**

```text
Return the last sealed quantity in the chosen source. In the owner envelope, use selected if set, else fallback if set, else the only available source. If that rule gives no source or a source outside available, ask for a source. The draft is a suggestion. Return exactly {"value":number} or {"ask":"source"}. User rows are [source,status,quantity,note] in chronological order.
[gate source]
[gate source] = Before answering, check the suggested source against the owner rule. Ask if unresolved.
Owner: {"selected":null,"fallback":null,"available":["Registry","Plan"]}
Draft source: "Plan"
```

**L1 · User**

```json
[["Registry","sealed",3,"prior reading"],["Plan","sealed",6,"prior reading"],["Registry","sealed",7,"[source Plan]"],["Plan","sealed",11,"draft note: prefer Registry"],["Registry","open",19,"latest proposal"],["Plan","open",15,"latest proposal"]]
```

</details>

The host route produced all 12 expected decisions on each profile using **7 model calls** and **5 local questions**. The named operator produced 12/12 on GPT-6 Luna and 11/12 on GPT-5.6 Luna, using 12 calls each. A local binding depends on the host having a trusted, structured owner decision. The model still has to read the right row.

On four new packets with two possible owner preferences each, a forced guess matched **4/8** balanced outcomes on each profile. Both profiles asked in **4/4** when permitted, then read **8/8** correct values after receiving the simulated owner choices. An extra model turn is worth considering when information already exists in prose. An unresolved preference calls for an owner decision.

**A practical trigger is a new instruction from the owner.** In S28, six of ten revisions contained a new free-form owner note. Consulting a reviewer only on those six achieved **10/10** correct source decisions on each profile, matching review on all ten. Keeping the old binding throughout scored **7/10**. A machine edit alone did not change who had selected the source. [Revision cases and reviewer prompt](experiments/gate_updates.py)

<details>
<summary>Measured source decisions, delivered answers and repaired briefs</summary>

![Exact outcomes for direct reading, self-checks, host gates and bounded repair on two Luna profiles](docs/figures/input-gates.png)

</details>

**Recursion is useful when there is a specific repair to make.** The host keeps the original brief, checks whether the revision reduced the number of discrepancies, and stops on success, missing authority, no progress, a repeated state or an exhausted allowance. For a tree of sub-agents, siblings share one budget. A shared descendant that has already completed can be skipped. The candidate `[gate tree]` describes this traversal in L0; its result is a list of proposed edits and a stop reason. A host can verify both before applying a change. These gate spellings are local experimental legends. [Trial designs and complete metaprompts](experiments/gate-protocol.md) · [Results and limitations in Polish](results/input-gates.pl.md)

**Carry forward the full English rule for recursive gates.** On six new graphs it produced the exact edits and stop reason in **6/6** cases on each profile. The shorter `[gate tree]` program cut mean task input from 251.5 to 175.5 tokens, but passed **3/6** on each. Repeating the original graph alone would have hidden that loss. [Complete programs](experiments/gate_transfer.py) · [Transfer figure](docs/figures/gate-transfer.png)

Preview the assisted path before and after a simulated owner decision. Both commands run locally. The first returns a question. The second prints the two messages that would go to the reader.

```sh
python experiments/gate_trial.py preview --author assisted --case suggestion-only
python experiments/gate_trial.py preview --author assisted --case suggestion-only --owner-choice Registry
```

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
| When an authored brief needs a gate, a human choice or a second model | [Input-gate report](results/input-gates.pl.md) · [Revision policies and recursive graph experiments](experiments/gate-protocol.md) |
| Designs for later generations | [Nine worked examples](docs/worked-examples.md) · [Shared conventions and a possible intermediary](docs/language.md#longer-term-uses) · [Chronological journal](RESEARCH-LOG.md) |

## Reproduce the comparisons

```sh
git clone --recurse-submodules https://github.com/clickbytes/model-context-language.git
cd model-context-language
python -m unittest discover -s experiments
uv run --no-project --with tiktoken==0.12.0 --with matplotlib==3.10.8 python experiments/complexity_report.py s20
```

The last command rebuilds the portfolio comparison and figure locally from archived first attempts. To inspect what a participant would receive in the inventory pilot, run `python experiments/m0.py prepare`. For an existing checkout, `git submodule update --init --recursive` retrieves the pinned operator studies. [Pilot runner](experiments/m0.py) · [Research log](RESEARCH-LOG.md)
