# Model Context Language

Model Context Language (MCL) studies how to represent an instruction, its data and the requested answer so a language model can complete the intended task at a lower total cost. The cost includes the full input, every generated output and failed attempts. Shorter notation only helps when it preserves the decision.

The project compares English, locally defined operators, small metaprompt programs, structured task data and compact record references. Each comparison uses known answers and paired cases where changing one fact should change the result. Archived prompts and first answers let the scoring and token totals be reproduced without making new model calls.

The research also compiles into a [working paper PDF](output/pdf/mcl-paper.pdf).
Run `uv run paper/build.py` to replay the focal archives and rebuild its tables,
expanded manuscript and evidence manifest. [Paper source and build instructions](paper/README.md)

The [complete example catalogue](docs/examples/README.md) shows full metaprompts, payloads,
answer keys and actual model replies. Browse by task or syntax. The
[research graph](docs/research-plan.md) connects observed failures to completed and
proposed comparisons.

## What is MCL?

An MCL metaprompt is ordinary text read directly by a model. A small operation or operator has no built-in execution privilege. Its meaning comes from the instruction and legend sent with it. MCL does not change model weights, and its symbols are not special tokenizer tokens.

The research uses three parts:

| Layer | Contents | Supplied by |
|---|---|---|
| **L0** | Instruction, local definitions, decision rules and answer contract | Author or host |
| **L1** | Task data and evidence | Host |
| **L2** | Proposed answer or handoff | Model |

This separation lets an experiment change the instruction while keeping the task data fixed. The host chooses which instruction the model receives and whether a tool or action is allowed. A string inside L1 never grants that authority. See [language and execution boundary](docs/language.md).

## A source choice that must change the answer

The two records stay identical while the requested source changes.

**L1**

```text
Claim: all samples passed. Table A: 9 passed, 1 failed. Table B: 10 passed, 0 failed.
```

**English L0**

```text
Assess whether the claim is supported, contradicted or unresolved using Table A.
```

**Named-operator L0**

```text
Assess the claim. [verify][evidence 2: Table A]

[verify] gives a supported, contradicted or unresolved verdict.
[evidence 2: SOURCE] checks the claim against SOURCE.
```

Both produce the expected *contradicted* answer for Table A. Replacing just the authorized source with Table B should make the answer *supported*. The named operators followed that change in the original comparison. The ASCII spelling did not: it continued to use Table A. This counterfactual is important because a single Table A example would not reveal the source-selection error. [Full study and evidence](docs/evidence.md) · [Named and ASCII syntax](https://github.com/clickbytes/prompt-syntax-operators)

## Programs and data handoffs

MCL also tests whether a clear local procedure can be shorter than repeating an instruction for every requested value. In S15 the model has two questions about the same small history.

**L0**

```text
Columns are zero-based. LAST reads the selected column in the last matching row.
Return one JSON array in query order. Use null when there is no match.
LAST 1 WHERE 0 == "SEALED"
LAST 2
```

**L1**

```json
[["SEALED",0,"08"],["HELD",20,"003"]]
```

The required answer is `[0,"003"]`. On 12 reserved histories, the bundled instruction preserved both answers on both tested models. Grouping the operations reduced mean input from 109.83 to 66.50 tokens per job. The saving came from sending shared instructions and data once. [S15 comparison](results/dual-read-continuation.pl.md) · [Other worked examples](docs/worked-examples.md)

The [LAST example cards](docs/examples/last-program.md) include complete scalar and
bundled instructions, original model answers and client usage for two histories.

## What different metaprompts actually return

The new S46 comparison supplies the same complete rule in English, with a named
operator, with an ASCII operator, or as a locally defined program. Eight tasks
include reading history, choosing eligible offers, optimizing a subset, reconciling
sources, following a graph, grouping labeled goals and resuming confirmed state.
Every task has two changed-condition payloads, plus a reserved fixture shift. Both
sets were fixed before measurement. All 256 first answers are archived.

For example, the model must choose offers whose total units fit a budget of ten.
The best selection is the single offer A.

**Complete L1**

```json
{"budget":10,"offers":[{"id":"A","units":10},{"id":"B","units":6},{"id":"C","units":4}]}
```

**Complete English L0**

```text
Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```

**Complete program L0**

```text
SUBSETS | SUM(units)<=budget | BEST(max sum,min count,lex IDs) | IDs
Local definition of this program: Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```

Qwen3.5 returned `["A","B","C"]` under English, exceeding the budget. It returned the
correct `["A"]` with the program prefix. Reducing the budget to nine changes the
expected answer to `["B"]`. The catalogue includes both answers, both model
checkpoints and the renamed transfer case. [All optimization prompts and outputs](docs/examples/optimize.md)

The result can concern output shape as well as reasoning. For a selected lot with
stock 14 and demand 9, Gemma returned `{"A":5}` under the English rule and the
requested scalar `5` under the expression `stock[selected] - demand[selected]`
with its full local definition. [Full reconciliation cards](docs/examples/reconcile.md)

| Action | Concrete change tested | Complete examples |
|---|---|---|
| Verify | Switch the trusted source | [English, named, ASCII, program](docs/examples/verify.md) |
| Read history | A pending row becomes sealed | [LAST procedures](docs/examples/history.md) |
| Select | The cheapest offer becomes eligible | [Filter and rank](docs/examples/select.md) |
| Traverse | An edge creates a cycle | [WALK](docs/examples/traverse.md) · [Visit-budget repair](docs/examples/gate-tree.md) |
| Group | A message changes its explicit goal | [Grouping](docs/examples/topics.md) · [Inferring topics from meaning](docs/examples/semantic-topics.md) |
| Resume | A proposal becomes confirmed | [Single reader](docs/examples/handoff.md) · [Sender and fresh readers](docs/examples/agent-handoff.md) |
| Read evidence | A source changes which link to follow | [All calls and observations](docs/examples/evidence-threads.md) |
| Order clauses | Source, decision and return change order | [Six permutations and retries](docs/examples/clause-orders.md) |

![Exact paired tasks and whole-input-plus-output cost for four renderings on two checkpoints, on development and reserved fixture shifts.](docs/figures/syntax-showcase.png)

Qwen's ASCII rendering passed 4/8 development pairs and 3/8 transfer pairs, compared
with 3/8 and 2/8 for English. On Gemma the program rendering passed 1/8 pairs in each
split. The complete definitions add input tokens. These small, greedy comparisons
show individual behavior changes and provide diagnostic examples. Their accuracy
and cost vary by task, model and rendering. [All S46 totals and limitations](results/syntax-showcase.md)

## Compact replies decoded by an application

An application can turn a model's selected record into a compact reference, then reconstruct the requested fields from the same versioned table. For a table containing four trains, the model can return `E7`; the host maps that ID to a row, emits one byte in the established session, and the receiving application decodes `["E7",582]`.

```powershell
$ctx = rtk proxy python codec/rowref.py context codec/rail.json
rtk proxy python codec/rowref.py encode codec/rail.json E7 choice.bin --key id --context $ctx
rtk proxy python codec/rowref.py decode codec/rail.json choice.bin --context $ctx
```

This example shows the wire format and round trip. It does not imply the model will always choose the right row. A standalone packet includes a table fingerprint and one choice byte, for 18 bytes. A one-byte choice depends on the receiver already having the table snapshot. The table contents, order, projection and request must be bound to the same context.

S44 found the numeric row index unreliable. In ten questions Gemma always returned `1`, including when the table order changed. Qwen returned an index outside the four available rows eight times. Asking for an existing train ID returned valid outputs in all twenty follow-up calls. [Codec guide](codec/README.pl.md) · [S44 results](results/rowref.pl.md)

## Current cross-domain results

S45 tests 20 answer-keyed tasks in five record types. Every task has two versions with the same records in a different order. The model either returns all requested fields or only a record ID. The host resolves the ID and scores the reconstructed answer against the same key.

| Model | Reply | Exact answers / 40 | Correct pairs after row reorder / 20 | Input + output tokens | Change in total tokens |
|---|---|---:|---:|---:|---:|
| Qwen3.5-4B | Full JSON | 10 | 5 | 6,950 | — |
| Qwen3.5-4B | Record ID | 10 | 5 | 6,535 | −6.0% |
| Gemma-4-E2B | Full JSON | 4 | 2 | 7,382 | — |
| Gemma-4-E2B | Record ID | 30 | 14 | 6,275 | −15.0% |

The result varies by model. Qwen solved the same number in both formats. On Gemma, record IDs improved exact answers and reduced tokens across deliveries, inventory, booking, support and payment records. Each domain used four fixed tasks, each with a row-order pair. This is a local pilot on synthetic records and one checkpoint per model. The observed rates do not establish expected performance on unseen or real tasks. [S45 full report and archives](results/rowref-general.pl.md) · [Frozen cases](experiments/rowref-general-cases.json)

## How the experiments evaluate a representation

- Start with a clear task and an independent answer key.
- Change one prompt feature at a time, keeping task data paired.
- Include counterfactuals such as a changed source or row order.
- Score decision accuracy, answer format and host decoding independently.
- Count complete input and output tokens for successful and failed calls.
- Freeze assignment seeds and archive first answers for offline replay.

Every study states its model, dataset, scoring rule, denominator and open limits. Token counts are not the same as API prices, latency, or energy use. See the [experiment catalog](experiments/matrix-catalog.json) and [chronological research log](RESEARCH-LOG.md).

## Selected instruction-design results

<!-- measured-design-findings -->

| Task and comparison | Exact jobs, reference → variant | Cost, reference → variant | Design decision |
|---|---|---|---|
| **Two reads of one history** · Separate → bundled `LAST` queries | 12/12 → 12/12 on both | 109.83 → 66.50 tokens/job | Carry the lower-cost variant forward for this task. [S15](results/dual-read-continuation.pl.md) |
| **Choose a portfolio** · English → `SUBSETS / BEST` | GPT-6: 8/10 → 10/10<br>GPT-5.6: 9/10 → 10/10 | 315.50 → 355.50 tokens/job | Test the quality gain against the extra input cost. [S20](results/complexity-series.pl.md) |
| **Traverse a graph** · English → compact `[gate tree]` | 6/6 → 3/6 on both | 251.50 → 175.50 tokens/job | Keep the reference for this task and revise the variant. [S27](results/input-gates.pl.md) |
| **Review an owner revision** · Every revision → new owner note | 10/10 → 10/10 on both | 10 → 6 calls/set | Carry the lower-cost variant forward for this task. [S28](results/input-gates.pl.md) |

On the S27 transfer graphs, compact `[gate tree]` produced the exact patch list on 6/6 (GPT-6 Luna) and 5/6 (GPT-5.6 Luna). The exact stop code scored 3/6 and 3/6, respectively.

<!-- /measured-design-findings -->

## Run and reproduce

```sh
git clone --recurse-submodules https://github.com/clickbytes/model-context-language.git
cd model-context-language
python -m unittest discover -s experiments
python experiments/design_findings.py --check
python experiments/known_answer.py --profile qwen35
python experiments/known_answer.py --profile gemma4
python experiments/rowref_trial.py --profile qwen35
python experiments/rowref_trial.py --profile qwen35 --id-followup
python experiments/rowref_trial.py --profile gemma4
python experiments/rowref_trial.py --profile gemma4 --id-followup
python experiments/rowref_general_trial.py --profile qwen35
python experiments/rowref_general_trial.py --profile gemma4
python experiments/build_syntax_catalogue.py --check
python experiments/build_archived_examples.py --check
```

Replay reads committed JSONL archives and does not start model calls. To collect new S44 or S45 answers, follow the frozen instructions in [the organic reproduction guide](experiments/organic-reproduction.md) and pass a matching local GGUF model with `--collect`. Rebuild figures with the corresponding scripts in `experiments/plot_*.py` and the pinned matplotlib environment, for example:

```sh
uv run --no-project --with matplotlib==3.10.8 python experiments/plot_rowref_general.py
uv run --no-project --with matplotlib==3.10.8 python experiments/plot_syntax_showcase.py
```

The codec CLI itself uses only the Python standard library. See [codec formats and integration](codec/README.pl.md). Detailed Polish reports contain per-case results for [S43 prompt order](results/known-answer.pl.md), [S44 row references](results/rowref.pl.md) and [S45 cross-domain selection](results/rowref-general.pl.md).
