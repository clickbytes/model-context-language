# Research log

The [working paper](output/pdf/mcl-paper.pdf) synthesizes S43-S46. Its
[build](paper/README.md) replays the captures and compiles the article with
generated result tables and an evidence manifest.

The [complete example catalogue](docs/examples/README.md) contains full metaprompts,
payloads, expected answers, observed replies and call costs across eleven syntax families.
S46 adds 256 first attempts on eight paired tasks and a reserved fixture shift.
[Aggregate results](results/syntax-showcase.md) · [Research graph](docs/research-plan.md)

## Chronology

| Month | Work recorded |
|---|---|
| [December 2026](journal/2026-12.md) | Initial metaprompts, H1–H10 handoffs, R1–R3 representations, syntax studies, S22–S28 input gates and the joint matrix for search, syntax and task complexity |

## Learning which configuration to try next

S44 tested a standalone binary row codec. Numeric positions produced eight out-of-range Qwen replies and a constant Gemma reply. Asking for an existing train ID yielded an encodable reply in all 20 follow-up calls. Exact selections were 4/10 on Qwen and 2/10 on Gemma. [Codec and standalone example](codec/README.pl.md) · [Costs, controls and archives](results/rowref.pl.md)

S45 compared full projections with row IDs on 20 paired cases across five record types. Gemma solved 30/40 ID tasks and preserved 14 of 20 row-order pairs. Qwen solved 10/40 in both formats. [Cross-domain measurements and archives](results/rowref-general.pl.md)

S43 measured prompts to the first exact answer on rail connections, warehouse ledgers and shared calendars. With up to three submissions per problem, Gemma solved three of six cases in 13 calls under the return–decision–source order. Qwen solved zero in 18 calls with that order. The English control solved two in 14 calls on each model. [Per-case counts and replay](results/known-answer.pl.md)

S41 and S42 collected 160 first attempts on discovering and reusing a topic map. A separate audit regenerated 21 initially undecodable discovery answers and re-tokenized all 96 S41 inputs. The figure counts, within eight families, a correct known query, a correct novel query and both together using a human-authored map. The two arms share each input packet. [Report, economics and proposed iterations](results/topic-discovery.pl.md) · [S41 protocol](experiments/topic-protocol.pl.md) · [S42 protocol](experiments/topic-reader-protocol.pl.md)

![Known, new and paired exact outcomes per eight families for two answer formats on Qwen and Gemma.](docs/figures/topic-reader.png)

Rebuild from the two S42 JSONL archives with `uv run --no-project --with matplotlib==3.10.8 python experiments/plot_topics.py`. [Figure source](experiments/plot_topics.py)

The hour-long S30–S40 series collected 3,376 first attempts across four local checkpoints. It moved from 15 starting forms per small profile through six live generations to two-source switches, joins between evidence threads and host-resolved citations. Each actor received its metaprompt once. The capture includes malformed actions, unfinished paths and failed transfers. [Results and measured decisions in Polish](results/organic-series.pl.md) · [Session chronology](journal/2026-12.md) · [Archive replay and native verification](experiments/organic-reproduction.md)

In the Cedar case, Qwen3.5 read both terminal records and then cited the two starting IDs. Across that transfer cell, a perfect final answer could have recovered two more jobs. The follow-up design varies the choice of evidence edge and the timing of the citation independently. [Archived Cedar example](results/organic-series.pl.md#przebieg-cedar) · [Planned comparison](results/organic-series.pl.md#plan-kolejnej-generacji)

![Exact jobs out of 32 for full answers, named evidence pointers and positional pointers across development and fresh transfer.](docs/figures/organic-pointers.png)

Each cell uses the same 32 paired jobs within its panel and counts an episode only when the full trajectory and joined answer match. The development panel uses one or three reads per thread, the transfer panel two or four with new source names. The figure uses the archived S38/S39 first attempts. Regenerate it with `uv run --no-project --with matplotlib==3.10.8 python experiments/plot_organic.py`. [Figure source](experiments/plot_organic.py) · [Full matrix](results/organic-series.json)

The [iteration graph](results/iteration-graph.pl.md) connects a first observable failure to a change in evidence, wording, output contract or execution cost. A retrospective selector reads S27 outcomes in five blocks per profile. It keeps both visit allowances of the same graph together and reveals the English control plus one candidate on each block. With seed 29 the last block updates the clarified candidate to Beta(4,2) on GPT-6 Luna and Beta(5,1) on GPT-5.6 Luna. The replay uses the original observations and starts no model sessions. [Replay command and code](experiments/iteration_replay.py) · [S27 source data](results/input-gates.json)

## One instruction across N dependent actions

The proposed S29 trial turns the inspection into a sequence of evidence requests. The actor starts with one record ID and learns each next ID from signed source rows. A local director can rehearse four depths in two counterfactual pairs. The 64-episode pilot crosses two depths with four L0 renderings and direct or plan-first action. The case ending and the projected number of calls can be checked locally. A model comparison still needs an audited continuation transport. [Scenario, metrics and branches](experiments/inspection-episode.pl.md) · [Local rehearsal](experiments/inspection_episode.py) · [Session journal](journal/2026-12.md)

## From a changed instruction to a measured result

The [README](README.md) opens with the G1 instruction to use Table A, then changes the source to Table B while holding both tables fixed. Named operators followed the switch. The taught ASCII prompt still based its answer on A. The gate traversal figure now accompanies the S27 visit limit and expected edit. [G1 evidence](docs/evidence.md) · [S27 case and recorded errors](results/operator-design.pl.md)

![Percentage of complete input tokens saved against the cheaper English layout for batches of one to sixteen inspection cases, comparing individual and shared constraints.](docs/figures/syntax-savings.png)

Each point compares both full message contents for the same batch size and workload. At sixteen cases ASCII saved 21.4% when limits varied by case and cost 14.9% extra when the same rules applied to every case. The legend is included once. The chart uses two of the eight archived workloads. Regenerate it with `uv run --no-project --with matplotlib==3.10.8 python experiments/plot_master_matrix.py`. [Archived token counts](results/operator-savings.json) · [Research journal](journal/2026-12.md)

## Which variables belong in the same comparison?

![Evidence available in eight source-specific tasks per cell. Dots mark the screening design. The lower plot shows additional application input tokens over the cheaper English layout for batches of one to sixteen cases.](docs/figures/master-matrix.png)

The catalog connects 38 design entries with the experiments that use them. One complete comparison crosses the four L0 renderings of the original three families with five acquisition routes, three packet views and three tasks. All 1,440 message sets have a full-corpus key and a visible-packet key. A local search supplied the relevant signed record in 4/8 cases with a generic query, 6/8 with a source name, and 8/8 with the source alias from a catalog. Getting one signed record resolved 0/8 questions requiring both signed and draft data. A separate 768-input batch study found that ASCII first saved tokens over the cheaper tested English layout at five cases with individual word limits. Shared rules at 16 cases were cheapest in grouped English. These are offline measurements on specified fixtures. There were zero model calls. [Full design in Polish](experiments/master-matrix.pl.md) · [Results and worked example](results/master-matrix.pl.md)

Regenerate the underlying values with `uv run --no-project --with tiktoken==0.12.0 python experiments/master_matrix.py summary --write` and `uv run --no-project --with tiktoken==0.12.0 python experiments/operator_savings.py --write`. Regenerate the figure with `uv run --no-project --with matplotlib==3.10.8 python experiments/plot_master_matrix.py`. [Full search observations](results/first-search-matrix.json) · [Evidence by condition](results/master-matrix.json) · [Operator cost curves](results/operator-savings.json)

## Input gates, owner decisions and recursive briefs

![Worked operator design comparison. S27 exact answers on six new graphs per Luna profile and mean complete input tokens per job](docs/figures/operator-design.png)

The compact reader often supplied the right edits and still returned the wrong stop code. The revised design guide follows one shared graph from the L1 packet to two L0 spellings, exact answers and the next controlled change. The two new offline grids isolate the return example and the order of three line-scoped operators. Print the conclusions with `python experiments/design_findings.py`. Regenerate the figure and the README table with `uv run --no-project --with matplotlib==3.10.8 python experiments/design_findings.py --write`. [Scored components](results/input-gates.json) · [Grids and score definitions](experiments/operator-permutations.md)

![Source routing, worker handoffs and bounded repair on matched cases](docs/figures/input-gates.png)

S22 resolved twelve source decisions per profile with seven model reads and five local questions. S23 followed a machine proposal into a second model and separated source selection from answer quality. S24 compared one and two repair calls with direct local binding. S25 and S27 tested whether a single metaprompt could describe visiting, repairing and stopping on a graph. S26 isolated an undisclosed owner preference. S28 tested a selective reviewer when the host only knows that a new free-form owner amendment arrived. [Session report in Polish](results/input-gates.pl.md) · [Preregistered comparisons](experiments/gate-protocol.md) · [All denominators, attempts and client usage](results/input-gates.json)

## How query complexity changes the comparison with standard English

![Exact first-answer accuracy by profile and complete input tokens for three levels and three prompt styles](docs/figures/s19-complexity.png)

In S19, conventional English, stepped English and notation were sent the same twelve ledger histories at each level. The ordinary paragraph passed 12/12 active-offer reads on each profile. The pipeline passed 11/12 on each. All three styles missed the same long temporal join on both profiles. [Comparison, complete prompts and first attempts](results/complexity-series.pl.md)

![S20 measures active-offer selection and constrained portfolios on the same ten inputs per cell](docs/figures/s20-portfolio.png)

When the reader also had to choose an optimal subset under a budget, notation passed 10/10 per profile. Standard English passed 8/10 and 9/10. Each portfolio prompt in notation cost 40 more application tokens than its English counterpart. [Matched-case scoring, usage and cost per correct answer](results/s20-portfolio.json)

The S21 follow-up added one sentence to the ordinary last-offer prompt after reviewing the S19 errors. On new-to-query cases with both English responses present, scores improved from 3/7 to 7/7 on GPT-6 and 2/3 to 3/3 on GPT-5.6. Six client failures and seven unsent cases limit the comparison. [S21 figure, matched denominators and transport details](results/complexity-series.pl.md#doprecyzowanie-zwykłego-promptu-po-obejrzeniu-błędów)

## Last recorded and last confirmed

On the same ordered payload, retrieving the last entry and retrieving the last confirmation can require different rows. S8–S13 test typed status columns, free-text commitments, stable host filtering and two equally short instruction designs. An indexed predicate passed each profile's 16 historical and eight new cases. [Results with three figures](results/dual-read-series.pl.md) · [Exact prompts](candidates/dual-read/README.pl.md)

![Ambiguity and token cost for eleven ways of preserving information for both reads](docs/figures/dual-read-retention.png)

R3 enumerates 341 histories of up to four events. The last two chronological rows determine both answers in 257 histories. Keeping the last row and the last qualifying row determines both answers in all 341 at 8.04 mean L1 tokens. The calculation counts possible source histories and includes concrete ambiguity witnesses. [Data, assumptions and reproduction command](results/dual-read-retention.pl.md)

![S14 joint success by spelling and order, and S15 input tokens per two-answer job](docs/figures/dual-read-programs.png)

S15 used 12 held-back fixtures, including reads of different fields from different rows. One two-query program and two separate calls both passed 12/12 on each profile. Bundling reduced mean application input per job from 109.83 to 66.50 tokens. S17 independently reduced the single qualifying read to 36.875 tokens on the same 16 historical packets, passing all 16 and eight fresh challenges per profile. [Measured matrices, source data and reproduction](results/dual-read-continuation.pl.md)

![S16 clause order and S18 results crossing full or projected packets with words or a query legend](docs/figures/dual-read-transfer.png)

S18 compared eight new histories using two spellings and either the whole packet or the last row plus the last qualifying row, when present. Both spellings passed 8/8 per profile on the selected rows. Each saved 14.625 mean application input tokens relative to its full-packet control. [Matched cases and transport accounting](results/dual-read-witness.json)

## Live permutations of syntax, fields and source order

![S4 compares full and projected inputs on two instructions. Each arm saw the same eight source histories and two questions.](docs/figures/s4-positional.png)

The four S4 arms received different combinations of instruction and payload. The positional instruction with two projected fields used 59.875 mean application input tokens and passed 16/16 on GPT-6 Luna xhigh. The same candidate produced one wrong output type on GPT-5.6 Luna xhigh. Projected data with terse S3 English passed 16/16 on each profile. [Series report and permutation figures](results/permutation-series.pl.md) · [Cross-profile matrix](results/s6-transfer.json)

![Strict cross-profile scores beside the S7 instruction footprints and correct-answer counts.](docs/figures/s6-s7.png)

S7 repeats nonempty last-ID reads on all six column orders; empty arrays test abstention. Each arm has 30 scheduled answers on GPT-6 Luna xhigh. [First attempts](results/s7-first-attempts.jsonl) · [Complete programs](experiments/index_permutations.py)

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
