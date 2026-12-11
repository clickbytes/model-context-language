# Complete metaprompts, tasks and observed answers

Start with a task below. Each measured card shows the full instruction (L0), complete
payload (L1), independent expected answer and the archived model reply (L2).
The cards include errors, token counts, model identity and links to the original archive lines.
S46 cards contain every trial in the new comparison, with no examples removed by outcome.

## Find an action

| Action | Paired examples and syntaxes | Evidence |
|---|---|---|
| Verify a claim | [Change the authorized source](verify.md) and [original source operators](source-operators.md) | S46 and G1, raw outputs |
| Extract from history | [Zero versus the last newly sealed value](history.md) and [bundled LAST queries](last-program.md) | S46 and S15, raw outputs |
| Choose one option | [Eligibility changes the cheapest offer](select.md) and [full answer, index or ID](record-references.md) | S46 and S44, raw outputs |
| Optimize a selection | [Budget and tie-breaking](optimize.md) and [authorized offer pipeline](portfolio-pipeline.md) | S46 and S20, raw outputs |
| Combine evidence | [Selected lot in two reports](reconcile.md) and [two evidence threads](evidence-threads.md) | S46 and S38, raw outputs and observations |
| Execute a graph | [Terminal versus cycle](traverse.md) and [repair graph under a visit budget](gate-tree.md) | S46 and S27, raw outputs |
| Group and reuse meaning | [Explicit-goal grouping](topics.md) and [semantic topic discovery](semantic-topics.md) | S46 raw outputs; S41 parsed outputs with raw hashes |
| Resume or delegate work | [Confirmed versus proposed state](handoff.md) and [sender plus two fresh readers](agent-handoff.md) | S46 and H7, raw outputs |
| Change clause order | [All six orders and their retries](clause-orders.md) | S43, raw outputs |

Every S46 task has a development pair and a reserved fixture-shift pair. Four complete
renderings and two checkpoints give 32 observed replies per task page. A changed answer
key can be checked against its Python solver. The older semantic discovery study asks
the model to infer goals from message text. S46 grouping supplies the goals explicitly.

## Find a syntax

| Family | Actual example | Full definition and observations |
|---|---|---|
| English | `Return stock minus demand as an integer.` | [Reconciliation](reconcile.md) |
| Named operator | `[verify][evidence 2: Table A]` | [Original source operators](source-operators.md) |
| ASCII operator | `[?=][^^(Table A)]` or locally defined `[@]` | [Original spellings](source-operators.md) · [S46](verify.md) |
| Row procedure | `LAST 1 WHERE 0 == "SEALED"` | [Original LAST programs](last-program.md) |
| Pipeline | `PREFIX(through) ... SUBSETS ... BEST(...)` | [Original portfolio pipeline](portfolio-pipeline.md) |
| Clauses | `[SOURCE] ... [DECIDE] ... [RETURN] ...` | [Six orders and retry inputs](clause-orders.md) |
| Function | `discover(thread_1, topics)` | [Semantic topic discovery](semantic-topics.md) |
| Program expression | `stock[selected] - demand[selected]` | [Reconciliation](reconcile.md) |
| JSON action | `{"read":"ID"}` followed by `{"cite":...}` | [Full multi-call trajectories](evidence-threads.md) |
| Record reference | `E7` or `1` | [ID and index comparison](record-references.md) |
| Compact handoff | `confirmed=18:20 proposed=18:55 open dependencies=sound` | [Sender and fresh readers](agent-handoff.md) |

An operator name in these examples has a definition local to its study. Sending the
complete definition enters the input cost. The four S46 renderings share the same rule,
so they compare adding a wrapper and spelling a local operation. The older pipeline,
query and codec experiments change other parts of execution and have their own controls.

## Read a card

1. Read the expected answer and the complete payload.
2. Compare the full L0 instructions, including definitions and output contracts.
3. Inspect the literal model reply and its score.
4. Compare both members of the pair and both model checkpoints.
5. Add all call costs. For a live read loop, count the whole trajectory. For a handoff,
   count the sender and every downstream reader.

The local model archives count native input fragments and sampled output tokens,
including stops. Older client captures report their actual client usage, including
system-wrapper overhead and reasoning output. Those accounting boundaries must be
preserved when comparing costs.

## Rebuild the catalogue

From the repository root, with Python 3.12 or later:

```sh
python experiments/build_syntax_catalogue.py --check
python experiments/build_archived_examples.py --check
```

Omit `--check` to regenerate pages and aggregate tables from the committed captures.
Neither builder starts inference. The builders reconstruct prompts and validate their
assignment or hash before displaying an answer.

The [native input audit](../../results/s46-native-input-audit.json) verifies all 256
new input counts against the two original GGUF tokenizers and checkpoint hashes.
To repeat it, run `python experiments/syntax_showcase.py --profile qwen35 --split development --audit-tokenizer PATH_TO_GGUF`
in the local inference environment, then repeat for `gemma4`. The audit checks both
splits for the specified checkpoint and makes no generation calls.

[S46 aggregate comparison](../../results/syntax-showcase.md) ·
[Protocol](../../experiments/syntax-showcase-protocol.md) ·
[Experiment and decision graph](../research-plan.md) ·
[Earlier proposed development cases](../worked-examples.md)
