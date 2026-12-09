# H1b and H1c — where a field vocabulary belongs

A strict consumer interface expects `carrier` and `dock`. The source uses “carrier booking” and “dock reservation”. We changed who was taught the mapping and checked the literal handoff as well as the final JSON.

| Actual receiver input | H1b original receiver | H1b receiver taught the IDs | H1c sender and receiver taught the IDs |
|---|---:|---:|---:|
| Full shift log | 0/4 | 4/4 | — |
| English summary | 0/4 | 4/4 | — |
| JSON state | 0/4 | 0/4 | 4/4 |
| MCL T\|D state | 0/4 | 0/4 | 4/4 |

## Evidence from the messages

H1b used four fresh logs. It introduced a pair of simultaneously open dependencies and required them in alphabetical order. Within each of the 16 cells, both receivers saw the exact same user bytes. The clarification added 13 tokens to L0 in the reference encoding. Across the 16 pairs, eight changed from wrong to right, eight failed both exact keys and none changed from right to wrong. All 32 answers preserved the correct time and dependency set after retrospective normalization of the two known aliases.

On the two-open case, the JSON sender wrote `{"time":"13:20","open":["carrier booking","dock reservation"]}`. Both downstream receivers emitted that object. The receiver reading English text with the ID instruction emitted the expected shorter IDs. These are behaviors observed in separate first samples per cell.

H1c added the same ID sentence to the structured senders. It reused the histories and exact receiver wording from H1b; both senders and receivers were freshly sampled. Eight receiver-only failures in H1b were paired with eight downstream passes in H1c. Canonical encoding was still imperfect. On the missing-confirmation case the compact sender wrote `-|ID carrier` and the receiver recovered `carrier`. Seven of eight structured senders emitted canonical field values. Final success and format fidelity need separate scores.

A host normalizer for the two known aliases also recovers the earlier semantic answers without additional model calls. This deterministic alternative assumes a trusted, closed vocabulary. It cannot restore a missing time or distinguish two unresolved source entities that share a name.

## Accounting and decision

H1b used 44 physical calls (12 shared senders and 32 receivers), 207,555 uncached input tokens, 321,920 cached input tokens and 7,559 output tokens. H1c used 16 fresh calls, with 79,902 uncached input, 112,896 cached input and 3,142 output. Every call had usage and returned successfully. The client was Codex CLI 0.174.0, GPT-6 Luna at xhigh.

Keep the dictionary at the producer whenever a downstream program needs stable IDs. Retain the successful receiver contract until it is independently tested on new inputs. H1b did not unlock the original H2b branch. H1c satisfied the revised gate for a proposal-recovery study using the working base packets.

[H1b protocol](../experiments/handoff-ids-protocol.md) · [44-call archive](h1b-first-attempts.jsonl) · [H1c protocol](../experiments/handoff-encoder-protocol.md) · [16-call archive](h1c-first-attempts.jsonl)
