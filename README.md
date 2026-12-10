# Model Context Language

A user asks whether all samples passed inspection. Table A records one failure. Table B records none. Either verdict can be correct. It depends on **which table the user asked the model to trust**. If we shorten that instruction, will the model still use the right table? Will the whole request actually use fewer tokens?

Model Context Language (MCL) studies whether a metaprompt can carry a person's or an agent's intent in fewer tokens while preserving the answer. We start with an ordinary English instruction, express the same job with operators or a small program, and compare what the model returns. Today the metaprompt sits between the author and the model. The model reads the notation directly.

<a name="design-a-metaprompt-from-evidence"></a>

## Where the operators live

The inspection example has three parts. **L0** is the metaprompt from the author or orchestrator. It specifies the operation, source and expected output. **L1** is the user's payload. **L2** is the model's answer. The host supplies L0 and L1 separately and treats the contents of L1 as data. A bracketed string inside a source document carries no authority to call a tool. [Language and channel semantics](docs/language.md)

Here is the complete **L1** used in the first comparison. It stays identical in every version, even when we switch the authorized source.

```text
Claim: all samples passed. Table A: 9 passed, 1 failed. Table B: 10 passed, 0 failed.
```

## A prompt with operators

The English control gives the reader this **L0** for Table A.

```text
Answer the task.

Assess whether the claim is supported, contradicted, or unresolved using Table A.
```

In the second version, the instruction line names two operations. `[verify]` asks for a verdict and `[evidence 2: Table A]` binds the verdict to a source. The model receives the definitions together with the directive.

```text
Answer the task. [verify][evidence 2: Table A]

[verify] or [?=]: give a supported, contradicted, or unresolved verdict. [evidence 2: SOURCE] or [^^(SOURCE)]: check claims against SOURCE.
```

The third version changes just the directive to `Answer the task. [?=][^^(Table A)]` and keeps the same legend. This gives us two spellings of the operator instruction, named and ASCII. To check whether the reader actually follows the source, we run each version again with **Table B** in L0. The expected verdict must switch from *contradicted* to *supported*.

### What the model answered

| Instruction in L0 | Use Table A | Use Table B |
|---|---|---|
| Plain English | Contradicted, citing A | Supported, citing B |
| Named operators with legend | Contradicted, citing A | Supported, citing B |
| ASCII operators with the same legend | Contradicted, citing A | **Contradicted, citing A** |

The named prompt produced “Supported — Table B reports 10 passed and 0 failed.” The ASCII answer mentioned both tables but still used A's failure to decide. Testing A alone would have hidden the error. Across all eight G1 development tasks on GPT-6 Luna at xhigh, English met 7/8 targets, taught names 6/8 and taught ASCII 6/8. We kept English as the reference for later comparisons. [Recorded first answers](https://github.com/clickbytes/prompt-syntax-operators/blob/5650eac9a91238d19a41cea1d60b94092dec51c7/research/data/g1-client-observations.jsonl) · [G1 scoring and limitations](https://github.com/clickbytes/prompt-syntax-operators/blob/5650eac9a91238d19a41cea1d60b94092dec51c7/research/G1-CLIENT-RESULTS.md)

## When does shorter notation save tokens?

An alias takes less space to write, but the model also receives its legend. In a separate offline study we used the same inspection scenario to construct batches of one to sixteen cases. In one batch design, cases alternate between two sources and each has a different word limit. In the other, every case uses the same source and limit, so the author can state the rule once. For each spelling we tried writing the instruction per case and grouping identical instructions. The chart compares the cheaper layout for each spelling with the cheaper English layout.

![Input tokens saved against English as batch size grows. With individual limits ASCII crosses zero at five cases and names at twelve. With shared rules both stay below zero through sixteen cases.](docs/figures/syntax-savings.png)

Above zero means fewer input tokens for the complete L0 and L1, including the operator legend. At 16 cases with individual limits, ASCII used **557 tokens** versus **709** for English, a **21.4% saving**. With shared rules, grouped English used **289** and ASCII **332**, a **14.9% increase** for ASCII. These are local token counts. Answer accuracy for these batches, provider billing and cache effects remain open. [Measurements for 768 inputs](results/operator-savings.json) · [Workloads and controls](results/master-matrix.pl.md)

## A small program in the metaprompt

Another way to save input is to share one instruction and one copy of the data across several operations. In study S15 the reader needs both the last sealed quantity and the ID of the last entry, regardless of its status. We compared sending the two queries separately with putting them in order in one L0. This introduces the third family of instructions, a small MCL program with a local definition of `LAST`.

**L0, bundled version**

```text
Columns are zero-based. LAST reads the selected column in the last matching row. Return one JSON array of results in query order. Use null for a query with no matching row.
LAST 1 WHERE 0 == "SEALED"
LAST 2
```

**L1**, with columns in the order `[status, value, ref]`

```json
[["SEALED",0,"08"],["HELD",20,"003"]]
```

The correct L2 is `[0,"003"]`. The zero comes from the sealed row and the leading zeros belong to the final ID. On 12 reserved histories, both the split and bundled prompts returned both values correctly in **12/12 jobs on each of two Luna profiles**. Bundling reduced mean L0 + L1 input from **109.83 to 66.50 tokens per job**. Here the 39.5% saving came from changing how many times the instructions and data were sent. [Full candidate prompt](candidates/dual-read/README.pl.md) · [S15 paired results and first answers](results/dual-read-continuation.pl.md)

## Who writes the brief, and when should a gate run?

So far the author has supplied the source and the operations. When one agent drafts a brief for another, a draft can suggest `Plan` while the owner has selected `Registry` or left the choice open. Whether a person, a person with a model, or a delegated model writes the draft, a *gate* checks what the owner authorized before the worker proceeds. In S22 the host resolved 12 source decisions per profile with seven model reads and five local requests for the missing choice. In S28, asking a reviewer only when a revision carried a new owner note gave 10/10 correct decisions on both profiles, using six reviewer calls across ten revisions. [Source rules, full prompts and outcomes](results/input-gates.pl.md)

### What happens when the gate has to stop?

In S27 a model had to visit a graph of delegated tasks, record proposed source corrections in order, and return a stop code. In the example below, node `c` proposes `Registry` for returns. The owner chose `Plan`, so the reader owes one correction. Visiting `x → a → c` uses all three visits. Entering `b` would require a fourth. The expected answer is `{"patches":[["c","Plan"]],"stop":"limit"}`.

The figure compares two of the tested instructions on the same graphs, owner decisions and budgets. Full English explained the traversal and listed the legal stop codes in the output example. The shorter `[gate tree]` metaprompt condensed the rules and showed `"stop":"reason"` in that example. The figure follows this one graph on the left and gives the results over **six new graphs per profile** on the right.

![On the three-visit graph the reader should stop before b. Full English solved six of six new graphs on both profiles at 251.5 input tokens per job. The shorter gate solved three of six at 175.5.](docs/figures/operator-design.png)

On the illustrated graph, both compact answers contained the right edit. GPT-6 Luna returned `visit limit`, which missed the required code. GPT-5.6 Luna returned `pass`, which would let work continue. We kept the English reference. The next comparison changes only the stop-code example within each wording. Listing the codes costs eight input tokens. Whether that recovers the missed answers is still open. [All three failures and the proposed change](results/operator-design.pl.md) · [Frozen follow-up prompts](experiments/operator-permutations.md)

<a name="which-variants-look-promising"></a>
<a name="what-the-comparisons-support"></a>

<details>
<summary>Compare four model studies on complete answers and cost</summary>

GPT-6 Luna and GPT-5.6 Luna both ran at xhigh. A job counts as exact when the entire answer meets its task's scoring rule. Token counts are mean L0 + L1 input per job. The review study counts reviewer calls across ten revisions.

<!-- measured-design-findings -->

| Task and comparison | Exact jobs, reference → variant | Cost, reference → variant | Design decision |
|---|---|---|---|
| **Two reads of one history** · Separate → bundled `LAST` queries | 12/12 → 12/12 on both | 109.83 → 66.50 tokens/job | Carry the lower-cost variant forward for this task. [S15](results/dual-read-continuation.pl.md) |
| **Choose a portfolio** · English → `SUBSETS / BEST` | GPT-6: 8/10 → 10/10<br>GPT-5.6: 9/10 → 10/10 | 315.50 → 355.50 tokens/job | Test the quality gain against the extra input cost. [S20](results/complexity-series.pl.md) |
| **Traverse a graph** · English → compact `[gate tree]` | 6/6 → 3/6 on both | 251.50 → 175.50 tokens/job | Keep the reference for this task and revise the variant. [S27](results/input-gates.pl.md) |
| **Review an owner revision** · Every revision → new owner note | 10/10 → 10/10 on both | 10 → 6 calls/set | Carry the lower-cost variant forward for this task. [S28](results/input-gates.pl.md) |

On the S27 transfer graphs, compact `[gate tree]` produced the exact patch list on 6/6 (GPT-6 Luna) and 5/6 (GPT-5.6 Luna). The exact stop code scored 3/6 and 3/6, respectively.

<!-- /measured-design-findings -->

The portfolio case illustrates a different trade-off. When one offer or two smaller offers both filled a budget of ten, the rule preferred fewer offers. Both models chose the pair under English and the single offer under the pipeline. Across the ten ledgers the pipeline cost 40 more input tokens per job. [Portfolio prompts, scores and figure](results/complexity-series.pl.md)

</details>

<a name="what-the-buffer-needs-to-preserve"></a>

## How the full matrix fits together

We can now ask two questions about the same job. **Did the model follow L0?** The Table A/B switch tests that directly. **Did L1 contain enough evidence to answer?** Consider a signed inspection record that reports one failure and a draft that reports three. The signed record alone settles “all samples passed.” Computing the signed count minus the draft count requires both records.

| Factor | Choices in the joint experiment |
|---|---|
| Instruction | English, named operators, ASCII operators, or a locally defined MCL program |
| How evidence arrives | All documents, a direct search, or a catalog lookup followed by a search. Queries can be generic or source-specific. |
| What the reader sees | Complete records, IDs with factual fields, or IDs alone |
| What the reader must do | Read one count, verify a claim, or reconcile two counts |

Across four histories and two source choices this gives **180 conditions and 1,440 prepared message sets**. In the local search simulation, a generic query returned the required signed record in **4/8** cases. Adding the source name raised that to **6/8**. Looking up and using its active alias gave **8/8**. The last route still answered **0/8** reconciliation questions because retrieval stopped after one document. Those counts measure evidence availability. Model answers in this matrix await the pilot. [Matrix figure](docs/figures/master-matrix.png) · [Design, pilot and screening schedule](experiments/master-matrix.pl.md) · [Offline results](results/master-matrix.pl.md)

<a name="what-to-permute-next"></a>

## How candidates evolve

Each generation freezes a baseline, a candidate, the payloads and the scoring rules. We record the first answer on each matched case, inspect what failed, then change one part of the design. To carry a candidate forward, we compare accuracy on new histories and the total input per correct answer, counting failed attempts as well. Client records track cached input, uncached input and output separately. A future intermediary could assemble the same messages for different model servers. These experiments establish what a metaprompt alone can do. [Experiment protocol](experiments/protocol.md) · [Longer-term designs](docs/language.md#longer-term-uses)

One initial instruction can now be tested across a real sequence of reads. The reader learns the next document ID from the current record. The local inference runner gives it L0 once and appends each new observation to the same context. The S29 rehearsal established the scenario. S30 ran it on new paired worlds and changed the prompt, schema or data layout in response to observed failures. [S29 scenario](experiments/inspection-episode.pl.md) · [S30 selection protocol](experiments/organic-protocol.pl.md)

An outer selector can use the completed episodes to allocate the next round of experiments. The configuration is fixed throughout each episode. The first observable error determines which change to test.

```mermaid
flowchart TD
    pair["Play the same histories with English and a candidate"] --> signal{"What did the run reveal?"}
    signal -->|Missing evidence| fetch["Change what is retrieved or retained"]
    signal -->|Wrong action with evidence present| brief["Change one instruction or output rule"]
    signal -->|Correct but expensive| reuse["Test grouping or a cheaper execution mode"]
    fetch --> test["Compare the child with its parent"]
    brief --> test
    reuse --> test
    test -->|Update the next development choice| pair
    test -->|Freeze a promising version| fresh["Test on unseen histories"]
    fresh -->|Meets quality and cost targets| extend["Try a deeper or branching task"]
    fresh -->|Regression or inconclusive| retain["Retain the incumbent"]
```

In the six S27 transfer graphs on each profile, full English used 251.5 application input tokens per correct job. The shorter gate used 351 once failed attempts were included. This points to a specific experiment on the allowed stop codes. An offline Thompson-sampling replay shows how earlier outcomes change which candidate gets another trial. [Iteration graph, reward and worked replay in Polish](results/iteration-graph.pl.md)

The live selector tried six generations per small-model profile. Each generation proposed a repair, an exploratory change and a possible crossover. A full success required following the right evidence **and** returning the right result. A pair counted only when both counterfactual endings passed. The two selected designs, numbered steps and the original English control then faced the same 32 fresh cases on four checkpoints.

![Exact jobs out of 32 for four frozen designs on four models. On Qwen3.5, numbered steps scored zero of eight at one read and eight of eight at four and eight reads.](docs/figures/organic-transfer.png)

On Qwen3.5, numbered steps improved the English control from 10/32 to 22/32. Changing the opening from JSON to two lines preserved 22/32 and lowered the complete token cost per correct job from 663 to 655. On Gemma 4 the original English control led with 4/32. At a single read Qwen3.5 saw the terminal count and still followed a different source's link in all eight numbered-step cases. That observation led to an experiment where changing just the source in L0 had to switch the same record from “stop” to “continue.” Neither larger checkpoint passed both sides of any of the 16 switches with the frozen revisions. [Transfer and stopping evidence](results/organic-series.pl.md)

### What should an agent return after following two threads?

In one S38 inspection, the Bulletin row at the end of thread A reported two failures at record `A5`. Thread B ended at `P0` with zero. The same evidence supports all three answers below. The full answer asks the model to add the counts. With either reference format, the host looks up the two cited records under the named source and adds their observed counts.

| Answer format | Correct final action for this inspection | Exact episodes on Qwen3.5 4B across the same 32 jobs |
|---|---|---:|
| Full answer | `{"finish":{"A":["A5",2],"B":["P0",0],"total":2}}` | 4/32 |
| Named references | `{"cite":{"source":"Bulletin","A":"A5","B":"P0"}}` | 16/32 |
| Three-slot array | `["Bulletin","A5","P0"]` | 0/32 |

![Qwen3.5 4B completed 15 of 16 single-read development jobs with named references and one of 16 three-read jobs. The transfer panel shows both frozen formats on four models.](docs/figures/organic-pointers.png)

**Fifteen of the 16 successes with named references came from single-read threads.** In those jobs, copying the starting ID also gave the correct terminal ID. At three reads per thread, only 1/16 passed. Across all 32 jobs, named references used 1,094 tokens per correct episode, including failed attempts, versus 5,090 for the full answer. [S38 comparison and costs](results/organic-series.pl.md#obiekt-krotka-i-pełna-odpowiedź)

In S39, the sources had new names and each thread required two or four reads. Named references achieved 3/32, with **0/16** pairs correct under both choices of trusted source. In one failed episode Qwen3.5 read the Cedar paths `N5 → F7` and `Y2 → L0`, then cited `N5` and `Y2`. Only 5/32 episodes had exactly the required reads. Fixing every final citation on those traces could recover at most two more jobs. The proposed experiment varies **how the agent chooses the next edge** and **when it saves a terminal record to a thread**. [Cedar trace](results/organic-series.pl.md#przebieg-cedar) · [Proposed two-by-two comparison](results/organic-series.pl.md#plan-kolejnej-generacji)

## Can an agent use the map another step produced?

In S41, Qwen correctly moved a hotel message from the invoice group to the reservation group when its request changed. Given the original map and a new invoice request, it returned no matching messages. We then supplied correct Polish maps to isolate the reader. Giving the model a topic key to return yielded 4/8 complete known/new pairs on Qwen and 0/8 on Gemma. Gemma assigned every novel request to an existing topic. The full study reports 160 first attempts and the separate cost of building and reading a map. [Polish research report and iteration plan](results/topic-discovery.pl.md) · [Reader comparison](docs/figures/topic-reader.png)

| To follow a design question | Experiments and evidence |
|---|---|
| What survives when we replace a history with objects, relations, anchors or a thread? | [16 packet representations and 8 instruction formats](experiments/expanded-matrices.pl.md) · [Which rows must a reader retain?](results/dual-read-retention.pl.md) |
| What does it cost to hand the result to another agent? | [Three handoff encodings and the full-history control](results/h1.md) · [Transfer across readers](results/handoff-series.md) |
| Which operator should we change next? | [Order, source binding and word limits](experiments/operator-permutations.md) · [Pinned operator studies](docs/evidence.md) |
| What has been run, and what is still a proposal? | [Chronological research log](RESEARCH-LOG.md) · [Study catalog](experiments/matrix-catalog.json) · [Nine worked examples](docs/worked-examples.md) |

## Reproduce the comparisons

```sh
git clone --recurse-submodules https://github.com/clickbytes/model-context-language.git
cd model-context-language
python -m unittest discover -s experiments
python experiments/design_findings.py --check
uv run --no-project --with matplotlib==3.10.8 python experiments/plot_master_matrix.py
```

The last command rebuilds the syntax-savings and matrix figures from the archived measurements. Use `uv run --no-project --with tiktoken==0.12.0 python experiments/operator_savings.py --write` to recount the batch inputs. Use `uv run --no-project --with matplotlib==3.10.8 python experiments/design_findings.py --write` to rebuild the traversal figure and its findings table. [Research journal](journal/2026-12.md)
