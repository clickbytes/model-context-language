# M0 to M3 research protocol

## M0 — define and measure

The unit of comparison is the same payload and task under each complete L0. The three checked-in texts represent concise English, English with a local evidence-operator legend, and MCL with a local decoding legend. The [pinned packets](https://github.com/clickbytes/prompt-syntax-operators/blob/5650eac9a91238d19a41cea1d60b94092dec51c7/research/analysis/coordination/g15_design.py) contain distractor rows. Permit only one JSON answer with the decision and signed delta. Packet names and arm IDs belong to the recorder. Send only the two messages to the participant.

| Case | Single change from base | Decision | Delta |
|---|---|---|---:|
| base | Original stock 14 and demand 9, both r4 | READY | 5 |
| only_a | Stock falls to 6 | SHORT | −3 |
| only_b | Demand rises to 18 | SHORT | −4 |
| discrepancy | Demand revision becomes r5 | AUDIT | null |

From the repository root, initialize the submodule and prepare or validate the pilot.

```sh
git submodule update --init --recursive
python -m unittest discover -s experiments -v
python experiments/m0.py prepare
uv run --no-project --with tiktoken==0.12.0 python experiments/m0.py measure --encoding o200k_base
```

Preparation prints 12 JSONL assignments. Python and the initialized submodule suffice for preparation and scoring. Measurement additionally needs the tokenizer and encoding data; the first load may download these. The named encoding is a repeatable reference. Use the actual target model's tokenizer or provider counts for a deployment claim.

## M1 — run a behavioral pilot

Freeze the commit, model identifier, effort, transport, date, seed for assignment order and tool settings. Shuffle the prepared assignments, start a fresh session per assignment, pass system and user separately, record the first answer or transport error, and retain every scheduled ID. Keep keys out of participant messages. If the client wraps the instructions, preserve the wrapper and describe the observed boundary.

Capture records as UTF-8 JSONL, one object per assignment. Keep the answer as the original string. For example, an illustrative observation is `{"id":"base/english","answer":"{\"decision\":\"READY\",\"delta\":5}"}`. Record transport failures with `error` and a null answer. Keep client version, model, input tokens, cached subset, output tokens, elapsed time and raw provider record alongside each observation. Mark unknown usage as missing. Supply the file to `python experiments/m0.py score observations.jsonl`. A partial run reports missing IDs and retains all four scheduled cases per arm in its denominator.

Primary outcome is a usable answer on the first attempt. The scorer parses the object, requires exactly the two fields and checks the signed integer or null. Report results by packet as well as by arm. This development set is too small to establish equivalent performance.

## Metrics and advancement

- **Context footprint.** Count full L0 including whitespace and legend with a named encoding. Report L1, chat framing and wrapper overhead separately when observable. A cached token still occupies context. Relative L0 saving is `1 − candidate_tokens / English_tokens`.
- **Cost per usable result.** For a tested workload, sum the observed cost of every scheduled attempt, including encoding, planning and repairs actually used, then divide by the number of usable results. Apply explicit prices to uncached input, cache reads or writes and output according to the provider's accounting rules. Never add a cached subset twice. Report token components directly when prices are unknown. Zero successes leaves this ratio undefined.
- **Reuse.** Compare a cold request with repeated requests at fixed prefix and varying payload. Report measured cache hits and misses. If an actual one-time setup cost is S and the measured recurring saving is D > 0, the amortized threshold is the smallest integer N with N × D ≥ S. Charge a legend included with every request on every request.
- **Timing.** Report end-to-end wall time and participant call latency separately. Record repair rates and the first semantic failure. Source swaps and revision errors deserve their own counts.

For the M0 development screen a candidate advances for exploration if it is shorter than English including its legend and reproduces all four decisions in M1. If direct interpretation misses this gate, inspect the first disagreement, propose a new candidate and keep the original result. For a confirmatory comparison, freeze a practically acceptable loss in usability, paired confidence interval method, sample size and reserved task families before collection. Promote only if the lower bound on the candidate-minus-English usability difference exceeds the negative margin and the prespecified saving is achieved. A favorable observation on a reused development packet cannot promote a deployment language.

## M2 — evolve a candidate

Use up to six roles as work requires: maintainer, candidate author, task designer, runner, scorer and independent reviewer. The runner receives frozen requests. The candidate author sees development results. The reviewer owns reserved cases. One person or process may perform multiple roles; preserve the data boundary. Record parent version, the single semantic or spelling change, prediction, immutable candidate text, evaluation set, score, token components and keep/revise/retire decision. Keep concise English and the incumbent in every paired comparison. Include negative or tied generations in the ledger.

## M3 — transfer and deployment

Freeze the winning program and legend, then run them unchanged on another model family with version and settings recorded. Expand to new task families and reserve unseen cases with value, ordering and source changes. Only after transfer, compare direct L0, host-expanded English and a host interpreter or intermediary under the same authorization and workload. Later handoff experiments can add full history, ordinary summaries, JSON and candidate-encoded state as matched arms. Evaluate the downstream agent's action on counterfactual data as well as the size of the handoff.
