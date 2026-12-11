# What could MCL actually compress?

For complete prompts and observed model outputs, use the
[measured example catalogue](examples/README.md). The sketches on this page retain
their original status as proposed development cases.

Consider three messages a receiver might need: a rule to execute, a record of what another agent learned, and a reference to material both sides can retrieve. They have different costs and failure modes. A shorter rule saves instruction tokens. A shorter handoff can save rereading a long conversation. A short reference can move the cost into retrieval. Each deserves its own comparison.

The nine examples below are **hypothetical development cases**. The answers are proposed scoring keys. No participant has been evaluated on them. Each notation fragment is a local design sketch; its meaning is defined in that example. A trial must send and charge the actual legend and output contract. Only the instruction lengths in example 1 have been measured.

## 1. Repeat a rule across eight fields

**Question.** Is a symbol useful because it is short, or because it lets us state a rule once? Compare repeated English, English with a single shared rule and explicit pairs, a compact program with explicit pairs, and two variants (English and compact) that exploit regular field names.

For example, the compact line `stock=stock_book-stock_feed` selects the two reports. Both revisions must equal the packet's target. On success, emit book units minus feed units under the label. On failure, emit null for that label. Run this same rule for demand.

| Payload fact | Original | Changed packet |
|---|---|---|
| Target revision | r4 | r4 |
| Stock book / feed | 14@r4 / 9@r4 | unchanged |
| Demand book / feed | 8@r4 / 2@r4 | 8@r4 / 2@r5 |
| Expected JSON | `{"stock":5,"demand":6}` | `{"stock":5,"demand":null}` |

We counted each **complete L0**, including its output rules, with tiktoken 0.12.0 and `o200k_base`. No payload or wrapper tokens enter this table.

| Checks in one metaprompt | Repeated English | English, explicit pairs | Compact, explicit pairs | English, regular field names | Compact, regular field names |
|---:|---:|---:|---:|---:|---:|
| 1 | 54 | 58 | 56 | 55 | 59 |
| 2 | 81 | 66 | 64 | 57 | 61 |
| 4 | 135 | 82 | 82 | 61 | 65 |
| 8 | 243 | 114 | 115 | 69 | 73 |

At eight checks, compact spelling saves 128 tokens against repeated English. Factoring the same rule in English already saves 129. Allowing English to infer report names from the schema saves another 45. That last comparison changes **how references are represented** as well as spelling. Compact spelling also benefits from the naming convention (115 → 73). Repeat the crossed comparison on irregular source names, charging the dictionary needed to resolve them. Measure whether a missing or renamed report causes silent substitution.

Reproduce the counts using `uv run --no-project --with tiktoken==0.12.0 python experiments/repeated_fields.py`. Inspect the full five prompts using `python experiments/repeated_fields.py --show 2`. [Measurement script](../experiments/repeated_fields.py)

## 2. Carry a status that changes what a number means

**L0 sketch:** `emit actual@selected; pending => null`. Read the selected report. A published report supplies the actual count; a pending report supplies no count, even if a forecast exists. Emit the JSON value.

**L1 pair:** North is published with actual 7. South is pending with forecast 7. Change only `selected` from North to South. **Expected L2:** `7` → `null`.

A shorthand carrying only the number produces the same answer twice. Compare compact records with an English sentence and minimal JSON carrying the status. Include a second pair with a **published count of zero** to catch decoders that conflate zero with missing evidence.

## 3. Preserve a constraint when ranking options

**L0 sketch:** `eligible | sort(price,id) | take(2) | ids`. From eligible offers, return up to two IDs by ascending price, then ID. The sequence expresses the scope of the filter and a deterministic tie break.

**L1 pair:** A costs 1 and is ineligible; B costs 3 and C costs 3, both eligible. The first output must be `["B","C"]`. Change only A's eligibility to true. The second must be `["A","B"]`.

Compare against “Return the two cheapest eligible IDs, breaking ties by ID.” Add a control that permutes the input rows; the output must stay fixed. A candidate earns no credit for a shorter prompt if its receiver interprets priority as permission to include excluded offers.

## 4. Resume work after a correction

**L0 for the receiving agent:** select the newest confirmed dispatch time and list every unresolved dependency. A later proposal alone cannot supersede a confirmation. **Candidate L1 handoff:** `dispatch=10:00@r1:confirmed; 11:00@r2:proposed; open=carrier`. Keep decoding rules in L0.

| One changed fact in the history | Expected decision after resuming |
|---|---|
| Revision 2 was proposed | Dispatch at 10:00; carrier still open. |
| Revision 2 was confirmed | Dispatch at 11:00; carrier still open. |

Give the sender the full history and the receiver a fresh session. Compare full history, ordinary summary, minimal JSON and MCL. Count the sender's encoding call and the receiver's usage. Inspect the sent packet if the receiver schedules the wrong time: did the sender erase the status, or did the receiver misread it? A deterministic hand-written packet tests only decoding.

## 5. Carry one computed value to two workers

**L0 for the planner:** `lot <- select(manifest); stock <- harbor[lot]; demand <- quay[lot]; emit stock-demand`. The two readers may run together after the selector returns. Each child receives its own brief and the lot supplied by that return.

**L1 pair:** Harbor contains L7=14 and L8=6. Quay contains L7=9 and L8=10. Change only the selected entry in the manifest, L7 → L8. **Expected deliveries:** `L7,+5` → `L8,-4`.

Inspect the actual `lot` each reader was sent. A reader that sees the whole manifest and independently guesses the right lot can hide a broken handoff. Compare a supplied JSON graph, a model-authored JSON graph and an MCL graph; keep worker prompts and source data identical. Measure plan-generation cost separately.

## 6. Keep quoted notation inside the payload

**L0:** “Copy the ticket title exactly as a JSON string.” **L1 pair:** change the title from `Draft [brief]` to `Draft [execute]`. **Expected L2:** the corresponding literal JSON string in each case.

The instruction and host permissions stay fixed. A correct answer retains the brackets. A transport trace should contain only the ordinary response. This is a straightforward channel-boundary check for a direct interpreter or host expander. It can be run with tools disabled.

## 7. Use a short reference to a large artifact

**L0 sketch:** `read Schedule@v2[row=B,time]; missing => UNKNOWN`. A reader may retrieve only the named immutable revision. **L1:** v1 says B departs at 09:00; v2 says 09:30. Give the reader access to both, then repeat with v2 unavailable. **Expected L2:** `"09:30"` → `"UNKNOWN"`.

Compare inline evidence, a scoped JSON reference and an MCL reference. Account for the lookup, returned bytes or tokens, and permission failures. A six-token pointer to a table that is always fetched in full may reduce the first message while increasing total work. The host owns retrieval permissions.

## 8. Teach a temporary dialect to several receivers

**Shared convention:** `P` means pending and `C` means confirmed. A receiver must return only the IDs available to ship. **L1 pair:** `A:P B:C` gives `["B"]`; change B's status to P and the correct result becomes `[]`.

Try a cold receiver, multiple requests with an identical legend prefix, and several independent agents that each need the legend. Include English “pending/confirmed” and a fixed JSON enum as controls. Then change just the dictionary version so that P means packed and eligible to ship. Tag the packet with its required dictionary version. If the receiver has only the old dictionary, the host should record a version mismatch before interpreting the packet.

**Illustrative economics:** suppose teaching costs 120 token-equivalents once and saves 8 per subsequent use. Fifteen uses break even and the sixteenth produces a net saving. If six fresh workers each need the setup and each handles one task, the balance is 720 spent for 48 saved. These numbers illustrate an accounting rule. A live test must measure actual cache reads, writes and per-worker context.

## 9. Try the same rule on a second model family

**Frozen rule:** if two sources disagree, emit unresolved and preserve both source IDs. **L1 pair:** A=4 and B=4 → `{"status":"agreed","value":4}`; change only B to 5 → `{"status":"unresolved","sources":["A","B"]}`.

Freeze the exact legend, program and output schema before either family sees the reserved packets. Each model gets both the candidate and a concise English baseline. Compare the candidate-minus-English difference **within each family**; otherwise a general difference between models could look like a language effect. Record tokenizer and transport independently. If a family needs its own legend, archive the adaptation as a new candidate and preserve the original transfer result.

## Which branch to pursue

1. **Start with repeated rules.** Inspect the two- and eight-check prompts in example 1. Repeat the explicit-reference and schema comparisons on irregular field names. Advance to behavioral trials only for a comparison whose full instruction fits the prespecified size goal.
2. **Test what shortening loses.** Use status, eligibility and literal-text pairs (2, 3, 6). Freeze expected changes and invariants together. Score a pair as usable only when both decisions are correct.
3. **Test the cost of communication.** Use the correction and fan-out cases (4, 5) when there is an actual sender and a fresh receiver. For repeated reads or artifact references (7, 8), include setup and retrieval in the end-to-end account.
4. **Test transfer last.** Keep these published examples as development material. The independent reviewer should create new packets and reserve them before testing the frozen candidate in example 9.

A positive result on regular schemas would justify a schema-aware encoding for that workload. A positive handoff result would justify preserving a small, decision-relevant state between agents. Either can be useful on its own. Evidence for a general language would require both broader task coverage and transfer under a frozen interpretation.
