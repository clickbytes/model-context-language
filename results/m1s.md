# M1s — a 35-token complete inventory instruction

The [compact program](../candidates/m1s/compact.txt) and [terse English](../candidates/m1s/terse.txt) both passed all eight first attempts on GPT-6 Luna xhigh. The original 67-token English control also passed 8/8. All 24 sessions received full packets. The experiment included zero delta with matching revisions (READY, 0), zero delta with a mismatch (AUDIT, null), a second target lot, distractors and reordered source rows. Each arm saw the same user bytes per case. The [protocol](../experiments/metaprompt-short-protocol.md) and scorer were frozen at `b838207`.

| Arm | Usable | L0 tokens, o200k / cl100k | L0 + L1 across eight cases, o200k | Actual uncached / cached input | Output |
|---|---:|---:|---:|---:|---:|
| Original English | 8/8 | 67 / 67 | 1,486 | 38,266 / 58,368 | 393 |
| Terse English | 8/8 | 40 / 42 | 1,270 | 31,392 / 65,024 | 405 |
| Compact | 8/8 | **35 / 35** | **1,230** | 34,684 / 61,696 | 473 |

Use the compact candidate for further development on this inventory task. Its L0 was **47.8% shorter than the original** and **12.5% shorter than terse English** under o200k_base. Across the complete messages the savings were 17.2% and 3.1%, respectively. The compact arm generated 80 more output tokens than the original across eight calls. Client runtime and variable cache consumption preclude a general billing claim. This is a task-specific improvement using ordinary words and arithmetic. The eight public development cases do not establish noninferiority on new tasks or another model family.

Replay the [24 first attempts](m1s-first-attempts.jsonl) with `python experiments/metaprompt_short.py replay results/m1s-first-attempts.jsonl`. Replay checks each complete message chain against the current candidate files and each output against the frozen key.
