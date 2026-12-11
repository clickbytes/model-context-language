# Abstract

Compact instructions and replies can reduce the text exchanged with a language
model, but their effect on complete-task cost depends on whether a model preserves
the decision and output contract. We present Model Context Language (MCL), an
experimental framework for paired comparisons of metaprompt renderings,
instruction order and host-decoded record references. This working paper
synthesizes four local studies comprising 560 episodes and 699 model calls on two
quantized checkpoints. The latest study compares English, named operators, ASCII
operators and locally defined programs on eight tasks and a reserved fixture
shift. All operator and program renderings consumed more total tokens than their
English control in each checkpoint/split aggregate, while some increased exact
answer counts. A separate five-domain record-selection study found that ID
replies reduced input-plus-output tokens by 6.0% on Qwen3.5-4B and 15.0% on
Gemma-4-E2B. Gemma exact answers increased from 4/40 to 30/40, whereas Qwen
remained at 10/40. A retry analysis found that third submissions cost 16,214 tokens
for one additional exact episode. These small synthetic studies support
task-specific diagnosis and complete-cost accounting. They provide no
population-level estimate of generalization or monetary savings.

# 1. Introduction

An application asks a model whether all samples passed an inspection. One table
records a failure and another records none. The requested source determines the
correct verdict. A prompt representation succeeds only if the model follows that
source choice when it changes. Counting the characters in a directive cannot
establish that property.

The same issue appears at the output boundary. A model can return all fields of a
selected record, a row number, or an identifier that a host application resolves.
A shorter reply lowers generated-token volume, but it can also change the
selection or refer to the wrong table version. Any setup, repeated instructions,
failed calls and decoder operations belong to the resulting system.

MCL studies this boundary through concrete programs and locally defined
operators. The host supplies an instruction channel L0, literal task data L1, and
receives a model answer L2. A complete experimental condition fixes all three
contracts and records the exact input that reached the participant. The
application retains control over lookup and tool execution.

This paper asks three questions. First, how do different renderings of the same
rule change exact answers and complete token counts? Second, does rearranging
declarative clauses or retrying failed answers improve the cost per solved
episode? Third, can an application reconstruct a model-selected record from a
compact reply while preserving the original task answer?

The contribution is a reproducible diagnostic collection. It includes
counterfactual task pairs, first-attempt archives, independent answer solvers,
complete metaprompt examples, a row-reference codec and native input-token
checks. The measurements describe specific checkpoint, prompt and fixture
combinations. The examples expose failures that would be hidden by reporting
only output length or a favorable individual response.

# 2. Related work

LLMLingua compresses prompts using a budget controller and iterative token-level
selection, with distribution alignment between models [1]. That work motivates
measuring the cost of the whole request and the behavior retained after
compression. Our current controlled rendering study keeps the complete rule in
every condition. It measures the effect of a local operator or program prefix,
including the overhead of its definition.

Language Model Programming and LMQL combine prompting with scripting,
constraints and an optimizing inference procedure [2]. MCL's local program
strings are interpreted directly by the participant model. The row codec
implements a narrower host operation: it resolves an emitted identifier against
a fixed snapshot and returns the specified fields.

SAMMO represents prompt programs symbolically and searches transformations of
their structure [3]. MCL's broader repository includes adaptive prompt studies,
but the new S46 comparison freezes all renderings before collection and applies
them without tuning between its development and transfer fixtures.

MetaGlyph studies symbolic instruction shortcuts and evaluates semantic
equivalence and operator fidelity [4]. MCL likewise measures whether a
representation preserves the requested decision. Our paired examples emphasize
source changes, changed conditions, row reordering and costs of failures. We have
not run a common-dataset comparison with these systems, so the results below
cannot establish a performance ranking against them.

# 3. Experimental framework

## 3.1 Channels and the host boundary

L0 contains the full instruction, local legend, decision rule and output
contract. L1 contains the task records or observations. L2 is the proposed answer
or next action. Notation inside task data has no execution authority. The host
decides which tools are available and which table snapshot a response refers to.

For example, the expression below is supplied with its complete definition.
The host computes the answer independently for scoring, while the model remains
the participant in the measured call.

```text
stock[selected] - demand[selected]
Local definition of this program: Look up the selected lot
in both stock and demand. Return stock minus demand as an integer.
Return only the JSON value of the answer, without Markdown.
```

## 3.2 Participants and runtime

The four focal studies use the repository's Qwen3.5-4B Q4_K_M and
Gemma-4-E2B-it Q4_K_M GGUF checkpoints. We identify the artifacts by filename and
SHA-256 in the captures; model labels here refer to those local artifacts.
The runtime is llama-cpp-python 0.3.38 with Vulkan, four CPU threads, a 3,072-token
context and greedy decoding. Each independent episode starts from a reset
context. Output limits are 64 tokens in S43-S45 and 160 in S46.

The input counter records tokens actually evaluated after the native chat
template is applied. Output counts include a sampled end marker when present.
The new S46 audit loads the original GGUF tokenizer in vocabulary-only mode,
verifies each model-file hash and independently recounts all 256 inputs. It
matches 13,408 Qwen input tokens and 12,968 Gemma input tokens. This audit does
not make generation calls.

## 3.3 Scoring and cost

An exact answer must satisfy the study's output contract and match its independent
key. S46 compares canonical JSON values and preserves the distinction between
booleans and numbers. It reports invalid JSON as a format failure and valid but
incorrect JSON as a decision failure. Record-reference studies validate a
reference before comparing its decoded projection with the same full-answer key.

A pair passes only when both constituent answers pass. In S43, a pair changes a
task fact. In S44-S45, a pair reorders identical records. In S46, a pair changes a
condition with a different required result. These pair definitions measure
different invariants and are reported separately.

For a condition, total tokens T are the sum of input tokens and output tokens
over every assigned call, including failures. Tokens per exact episode equal T
divided by the number of exact episodes and are undefined at zero successes.
This accounting weights an input token and output token equally. It measures
token volume, with no price, latency or energy conversion.

## 3.4 Scope of the four focal studies

| Study | Episodes | Calls | Task scope |
|---|---|---|---|
| S43 | 84 | 223 | 3 changed-fact pairs; English + 6 orders |
| S44 | 60 | 60 | Timetable; full, index, then ID |
| S45 | 160 | 160 | 5 record types; full or ID |
| S46 | 256 | 256 | 8 pairs, 4 renderings, 2 splits |
| Total | 560 | 699 | Separate experiments |

S43 precedes the codec studies. S44 tests one timetable and adds an ID diagnostic
after the initial comparison. S45 tests twenty new selection situations across
five record types. S46 tests eight small task families in four renderings with
development and reserved transfer fixtures fixed together. These studies share a
research question but have different tasks and conditions. Their aggregate call
count is an inventory of observations, not a pooled accuracy denominator.

# 4. Study designs

## 4.1 S43: clause order and rejected-answer retries

Three task pairs concern a railway transfer, posted inventory changes and the
earliest shared calendar slot. Changing one input changes each known answer.
The control gives three English clauses in source-decision-return order.
The six MCL renderings attach SOURCE, DECIDE and RETURN labels and permute the
same clauses. The permutations are declarative and retain the same task meaning.

Each condition receives up to three submissions. A verifier stops at the first
exact answer. After a failure, the next call resends the full original task,
previous answers and a fixed rejection message. It supplies no field-specific
hint or target answer. Unsolved episodes spend all three calls.

## 4.2 S44-S45: complete fields, positions and record IDs

S44 uses a four-train timetable and five feeder arrivals, including a no-connection
case. Each arrival appears in two row orders. Initial conditions request a full
JSON answer or a zero-based row index. The subsequent diagnostic asks for the
visible train ID and resolves it with the same host table.

S45 tests deliveries, inventory batches, booking slots, support tickets and
payments. Each family has four situations of four records each. Each situation
appears in two row orders and under full-field versus ID output. A host decodes
the reference into the same field projection expected from the full-answer arm.
Both arms see the same task data and rule, with different output instructions.
All conditions have exactly one model call.

## 4.3 S46: paired metaprompt renderings

Eight tasks cover verification, last-qualified-row extraction, eligible-offer
selection, subset optimization, two-source reconciliation, graph traversal,
explicit-goal grouping and resuming confirmed state after a proposal.
Every task has two payloads with distinct answer keys. English provides the
complete rule directly. The named and ASCII conditions prepend an operator with
its local definition. The program condition adds a procedure, pipeline or
function expression and defines it with the same complete rule.

The same JSON contract applies to all four renderings. Thus the rendering
comparison includes extra instruction tokens for the operator or program
definition. It does not isolate a shortened equivalent rule. The transfer split
changes names and quantities and lengthens the traversal graph. It was fixed
before collecting development responses, and no prompt was selected or tuned
between splits. Each condition has one call.

Grouping uses explicit goal fields, so it tests execution of a grouping rule.
The repository's earlier S41 semantic discovery study supplies unlabelled message
text and asks the model to infer intent. Similarly, S46 presents a complete graph,
whereas earlier evidence-thread studies require sequential record reads.

# 5. Results

## 5.1 Clause order changed outcomes without reducing whole-set token volume

| Order | Q exact / 6 | Q calls | Q tokens | G exact / 6 | G calls | G tokens |
|---|---|---|---|---|---|---|
| english | 2 | 14 | 2732 | 2 | 14 | 2897 |
| SDR | 0 | 18 | 3824 | 2 | 14 | 3017 |
| SRD | 0 | 18 | 3884 | 1 | 17 | 3773 |
| DSR | 1 | 16 | 3427 | 1 | 17 | 3708 |
| DRS | 2 | 15 | 3180 | 1 | 18 | 4039 |
| RSD | 1 | 16 | 3367 | 2 | 15 | 3289 |
| RDS | 0 | 18 | 3756 | 3 | 13 | 2978 |

Each row contains six episodes. Every labeled condition used more total tokens
than its checkpoint's English control. Adding labels cost ten input tokens on
each first prompt. On Gemma, return-decision-source solved three tasks in 13 calls
and 2,978 tokens. English solved two tasks in 14 calls and 2,897 tokens. The cost
per exact episode was therefore approximately 993 versus 1,449 tokens, a 31.5%
reduction, while whole-set tokens increased by 2.8%. On Qwen, the same ordering
solved no tasks in 18 calls.

Across all S43 conditions, first submissions yielded 12 exact episodes. Second
submissions recovered five more out of 72 remaining episodes. Third submissions
recovered one out of 67 remaining episodes. The third round consumed 16,214 tokens.
Retrospectively truncating these recorded trajectories at two calls would retain
17 of 18 exact episodes and save 33.9% of the recorded 47,871 tokens. This is a
trace-based budget comparison under rejection-only feedback.

## 5.2 References reduced reply volume but could change the decision

| Checkpoint | Reply | Exact | Pairs | Input | Output | Total |
|---|---|---|---|---|---|---|
| qwen35 | full | 0/10 | 0 | 1880 | 110 | 1990 |
| qwen35 | index | 1/10 | 0 | 1880 | 20 | 1900 |
| qwen35 | id | 4/10 | 1 | 1830 | 30 | 1860 |
| gemma4 | full | 4/10 | 1 | 1840 | 150 | 1990 |
| gemma4 | index | 2/10 | 0 | 1850 | 20 | 1870 |
| gemma4 | id | 2/10 | 0 | 1790 | 28 | 1818 |

On the timetable, Gemma emitted the same index, 1, in all ten index conditions.
Reordering rows changed which train that position named. Qwen emitted the
out-of-range index 4 in eight of ten index conditions. Asking for an existing ID
gave an encodable reply in all twenty follow-up calls. Compared with full JSON,
ID output changed Qwen exact answers from 0/10 to 4/10 and Gemma from 4/10 to 2/10.
Its complete token volume fell by 6.5% and 8.6%, respectively.

| Checkpoint | Reply | Exact | Pairs | Input | Output | Total |
|---|---|---|---|---|---|---|
| qwen35 | full | 10/40 | 5 | 6374 | 576 | 6950 |
| qwen35 | id | 10/40 | 5 | 6214 | 321 | 6535 |
| gemma4 | full | 4/40 | 2 | 6258 | 1124 | 7382 |
| gemma4 | id | 30/40 | 14 | 6098 | 177 | 6275 |

In the five-domain S45 comparison, Gemma reached 30/40 exact ID answers and
14/20 correct row-order pairs, compared with 4/40 and 2/20 for full JSON.
The total token volume fell from 7,382 to 6,275. Qwen achieved 10/40 exact
answers and 5/20 pairs in both formats, with total tokens falling from 6,950
to 6,535. Formatting failures were common in the full-field arm. Gemma full
JSON had 36/40 rejected-format responses, compared with one in the ID arm.

![Figure 1. S45 accuracy and complete token volume. Each arm contains forty first calls per checkpoint.](../docs/figures/rowref-general.png)

The difference between S44 and S45 shows why both task and checkpoint belong
in the claim. The shorter output contract reduced recorded tokens in these
comparisons, but its effect on exact selections varied.

## 5.3 Rendering effects did not pay back their input overhead

**qwen35/development**



| Rendering | Exact / 16 | Pairs / 8 | Input | Output | Total |
|---|---|---|---|---|---|
| english | 7 | 3 | 1482 | 100 | 1582 |
| named | 6 | 3 | 1690 | 121 | 1811 |
| ascii | 9 | 4 | 1642 | 72 | 1714 |
| program | 9 | 3 | 1738 | 125 | 1863 |

**qwen35/transfer**



| Rendering | Exact / 16 | Pairs / 8 | Input | Output | Total |
|---|---|---|---|---|---|
| english | 6 | 2 | 1558 | 102 | 1660 |
| named | 7 | 3 | 1766 | 122 | 1888 |
| ascii | 7 | 3 | 1718 | 95 | 1813 |
| program | 7 | 3 | 1814 | 90 | 1904 |

**gemma4/development**



| Rendering | Exact / 16 | Pairs / 8 | Input | Output | Total |
|---|---|---|---|---|---|
| english | 0 | 0 | 1420 | 131 | 1551 |
| named | 1 | 0 | 1624 | 139 | 1763 |
| ascii | 1 | 0 | 1580 | 140 | 1720 |
| program | 3 | 1 | 1704 | 138 | 1842 |

**gemma4/transfer**



| Rendering | Exact / 16 | Pairs / 8 | Input | Output | Total |
|---|---|---|---|---|---|
| english | 0 | 0 | 1498 | 148 | 1646 |
| named | 3 | 1 | 1702 | 131 | 1833 |
| ascii | 1 | 0 | 1658 | 125 | 1783 |
| program | 3 | 1 | 1782 | 171 | 1953 |

Every operator or program condition increased complete token volume relative
to English within the same checkpoint and split. Qwen's ASCII condition passed
4/8 development pairs and 3/8 transfer pairs, versus English's 3/8 and 2/8.
Gemma's program condition passed 1/8 in both splits. Its English condition
passed no exact episodes in either split. This low baseline makes a relative
improvement an especially weak indicator of general usefulness.

![Figure 2. S46 complete paired-task accuracy and token volume. Each group contains sixteen calls and eight counterfactual pairs.](../docs/figures/syntax-showcase.png)

An individual result explains the diagnostic purpose. With offers A=10, B=6
and C=4 and a budget of ten, the tie rule prefers fewer offers, so the answer is
the single offer A. Qwen returned all three IDs under English, exceeding the
budget. The locally defined program returned A. At a budget of nine, the correct
answer changes to B. The catalogue retains both cases, every rendering and both
checkpoints rather than only the favorable response.

# 6. The row-reference codec

The prototype accepts either a zero-based decimal index or an exact record ID.
In ID mode, it verifies that the field contains unique nonempty strings, resolves
the selected ID to the current row index and serializes that index. Values 0-254
identify rows; 255 represents an explicit no-match answer. A table therefore
holds at most 255 rows in this version.

The receiver projects the fields specified by the snapshot. For the railway
example, E7 occupies row 1 and the projection is identifier plus arrival minute.
The session payload is one byte, hexadecimal 01, and decoding returns
["E7",582]. This output has ten UTF-8 bytes as compact JSON. A textual binary
spelling such as 00000001 still incurs model-token costs and was not used as
the reply protocol in the measured codec studies.

The one-byte mode assumes the application has already associated the request
with the exact table snapshot. The standalone frame uses a version byte, sixteen
bytes from a SHA-256 snapshot fingerprint and a choice byte, for eighteen bytes.
The fingerprint covers record contents, order and projected fields. It identifies
the snapshot and provides no authentication. A raw session byte cannot reveal
that it was accidentally routed into another request's valid session. The
application must preserve that association.

The receiver still needs the actual table. Transporting or retaining that state
has a cost outside the reported model-token totals. Codec round-trip correctness
establishes that a choice can be reconstructed. It does not establish that the
model selected the right record.

# 7. Limitations and threats to validity

The tasks are small, hand-authored synthetic examples. Many conditions share a
template and both members of a pair are dependent. We report counts rather than
treating model calls as independent samples from a population. We have no
confidence interval for a real deployment success rate.

Only two quantized local checkpoints were used in the focal studies. Greedy
decoding provides one deterministic run per independent condition. Results can
change with precision, inference backend, instruction tuning, templates,
reasoning mode and sampling. The captured filenames, hashes and native input
audit support artifact-level reproduction, with no guarantee of exact behavior
under a different runtime or device.

Strict output scoring combines semantic correctness with contract compliance.
Many full-answer failures contain extra structure. A more permissive parser or
constrained decoder could change results. The primary scores preserve the fixed
contracts and expose raw replies so those alternatives can be evaluated in a new,
declared condition.

S44's ID diagnostic was designed after observing index failures. S45 adds new
record tasks, but it is still authored within the same project. S46 fixes both
splits before collection and performs no selection between them. Its transfer
set is a known fixture shift rather than an independently sampled benchmark.

The four S46 renderings preserve the full rule. Their overhead should not be
interpreted as evidence about every possible compressed language. Conversely,
individual correct program replies cannot establish the advantage of that
syntax on unseen tasks.

Token volume treats input and output tokens equally and includes end markers.
We did not measure deployment prices, cache billing, latency, throughput, memory
or energy. The codec's byte counts exclude sending the shared table and request
association. S43's retrospective two-call truncation supplies no evidence about
a different feedback or repair policy.

# 8. Reproducibility and research record

This paper is compiled from an editable Markdown source. Its build program
replays the archived S43-S46 captures, validates keys and prompt assignments,
and inserts tables from the resulting values. It includes a manifest with hashes
of source, metadata, figures and the twelve focal capture archives. The source
and PDF are generated without starting model inference.

The repository contains seventeen complete example pages covering eleven
syntax families. They include original English, named and ASCII operators,
LAST procedures, SUBSETS/BEST pipelines, clause permutations, record references,
sequential evidence actions, actual sender/reader handoffs and semantic topic
discovery. Earlier client-based studies have a different usage boundary from the
local focal studies. Their client overhead and reasoning counts must remain
visible when making cost comparisons.

S41 stored parsed JSON and a digest of raw text. Its catalogue page explicitly
labels that limitation. The S43-S46 focal archives retain raw replies. The
catalogue and journal distinguish observed results, expected keys and proposed
experiments. The research graph links specific failures to a next controlled
change in source binding, output schema, graph traversal or host resolution.

The experiments were designed, implemented and documented with AI assistance.
Human review of the study claims, formal authorship and submission metadata is
required before a venue-specific submission. The current author line names the
project and the artifact is a working preprint.

# 9. Conclusion

MCL's paired examples show that an instruction or output representation can
change both the model's decision and the format of its answer. The focal
rendering comparison increased total token volume despite some task-level
accuracy gains. Record-ID replies reduced token volume in the two selection
studies, with checkpoint- and task-dependent effects on exact answers.
Rejection-only retries added substantial cost for few recovered episodes.
The reproducible contribution is the complete accounting boundary, paired keys,
raw traces and host-decoding prototype. Further work should compare output
contracts independently of task wording and test frozen candidates on external
tasks and additional checkpoints.

# References

[1] Huiqiang Jiang, Qianhui Wu, Chin-Yew Lin, Yuqing Yang, and Lili Qiu. 2023.
LLMLingua: Compressing Prompts for Accelerated Inference of Large Language Models.
EMNLP. https://aclanthology.org/2023.emnlp-main.825/

[2] Luca Beurer-Kellner, Marc Fischer, and Martin Vechev. 2023.
Prompting Is Programming: A Query Language for Large Language Models.
PLDI. https://arxiv.org/abs/2212.06094

[3] Tobias Schnabel and Jennifer Neville. 2024.
Symbolic Prompt Program Search: A Structure-Aware Approach to Efficient
Compile-Time Prompt Optimization. Findings of EMNLP.
https://aclanthology.org/2024.findings-emnlp.37/

[4] Ernst van Gassen. 2026.
Semantic Compression of LLM Instructions via Symbolic Metalanguages.
arXiv preprint. https://arxiv.org/abs/2601.07354

# Appendix A. A complete rendering comparison

The following is the complete S46 development optimization pair. Each rendering contains its local definition. Q denotes Qwen3.5-4B and G denotes Gemma-4-E2B.

## Payload 1

Complete L1

```json
{"budget":10,"offers":[{"id":"A","units":10},{"id":"B","units":6},{"id":"C","units":4}]}
```



Expected JSON

```json
["A"]
```



## Payload 2

Complete L1

```json
{"budget":9,"offers":[{"id":"A","units":10},{"id":"B","units":6},{"id":"C","units":4}]}
```



Expected JSON

```json
["B"]
```



## English L0



```text
Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```



| Checkpoint | Payload | Raw reply | Score | Tokens |
|---|---|---|---|---|
| qwen35 | 1 | ["A","B","C"] | wrong | 107 |
| qwen35 | 2 | ["B","C"] | wrong | 104 |
| gemma4 | 1 | {"A", "B"} | format | 101 |
| gemma4 | 2 | {"A", "B"} | format | 100 |

## Named L0



```text
[optimize]
Local legend: [optimize] means: Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```



| Checkpoint | Payload | Raw reply | Score | Tokens |
|---|---|---|---|---|
| qwen35 | 1 | ["A","B","C"] | wrong | 119 |
| qwen35 | 2 | ["A","B","C"] | wrong | 118 |
| gemma4 | 1 | {"A": 10} | wrong | 114 |
| gemma4 | 2 | {"A","B"} | format | 111 |

## Ascii L0



```text
[@]
Local legend: [@] means: Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```



| Checkpoint | Payload | Raw reply | Score | Tokens |
|---|---|---|---|---|
| qwen35 | 1 | ["A","B","C"] | wrong | 117 |
| qwen35 | 2 | ["A","B","C"] | wrong | 116 |
| gemma4 | 1 | {"A": 10} | wrong | 112 |
| gemma4 | 2 | {"A": 10, "B": 6, "C": 4} | wrong | 123 |

## Program L0



```text
SUBSETS | SUM(units)<=budget | BEST(max sum,min count,lex IDs) | IDs
Local definition of this program: Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```



| Checkpoint | Payload | Raw reply | Score | Tokens |
|---|---|---|---|---|
| qwen35 | 1 | ["A"] | exact | 129 |
| qwen35 | 2 | ["B","C"] | wrong | 130 |
| gemma4 | 1 | {"A", "B"} | format | 131 |
| gemma4 | 2 | {"A", "B"} | format | 130 |

# Appendix B. Build and replay commands

```sh
uv run paper/build.py
uv run paper/build.py --check
python experiments/build_syntax_catalogue.py --check
python experiments/build_archived_examples.py --check
```

The first command produces the PDF, expanded manuscript and evidence manifest.
The check command builds temporary outputs, verifies their contents and compares
them with the published artifacts. Catalogue commands independently reconstruct
the complete examples from their original assignments.
