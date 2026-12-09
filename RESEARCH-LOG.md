# Research log

## 2026-12-09 — earlier work

The [M0 report](results/m0.md) records the first full-instruction measurement. The [worked examples](docs/worked-examples.md) document the subsequent design exploration. The [H1–H8 series log](results/handoff-series.md) reconstructs the progression through correction, vocabulary changes, lost information, two-reader handoffs, dialect selection, routing and domain transfer. Its linked studies preserve the individual protocols, observations, closed gates and cost calculations.

## 2026-12-09 — reduce the payload and shorten the metaprompt

Starting revision `e361bb9`. We investigated two independent sources of context cost: the rows sent to a reader and the instruction sent with a full packet. We also attempted to test the previous receiver messages on another model family.

| Step | Evidence | Decision |
|---|---|---|
| H9, offline | Across eight target IDs, projecting a single row reduced average complete JSON input from 218 to 65.75 tokens under o200k_base. [Measurements and reproduction command](results/h9.md) | For a typed exact-ID read, return the requested fields directly. Use projection when a subsequent reader needs them. |
| H10, transport | Of 16 scheduled Claude assignments, the first returned a client error and 15 remained unsent. A separate neutral probe identified the weekly usage limit. A Gemini eligibility probe also failed before any H7 assignment. [Partial archive and protocol](results/h10.md) | Preserve the failed attempt. Cross-family behavioral accuracy remains unknown. |
| M1s, live | Commit `b838207` froze three complete prompts and eight keys. All 24 Luna xhigh calls returned. Original English, terse English and compact arithmetic each passed 8/8 at 67, 40 and 35 L0 tokens. [First attempts, costs and replay](results/m1s.md) | Retain the 35-token instruction for further inventory trials. The 12.5% instruction saving over terse English became 3.1% over complete messages. |

Published on `main` at `ed69cee`. A fresh recursive GitHub clone passed 23 tests and reproduced the 24 scores, projection counts, direct lookup and partial transfer archive. Generalization beyond the development tasks remains open.

## 2026-12-09 — make reporting persistent

Starting revision `ed69cee`. Inspection found detailed study reports and no top-level chronological log or repository agent instructions. Added this index and the [reporting rule](AGENTS.md), linked the log from the README and checked its local references. This documentation change involved zero participant calls.
