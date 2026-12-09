# S1 proposal — how should L0 express the same operation?

The [expanded R2/S2 matrices](expanded-matrices.pl.md) implement the follow-up with eight syntax variants, including transitions between named and symbolic operators.

[M1s](../results/m1s.md) found that terse English and a compact arithmetic instruction both worked on eight inventory cases. [R1](../results/r1.md) varied the information retained across an agent handoff. S1 would vary the spelling of an instruction while holding the facts, representation, decision rule and answer contract fixed. The following candidates and sample size are proposals.

## Four spellings of one rule

The shared L0 preamble defines the ordered collection `events`, the target `AX`, and the meaning of `last` as last in source order. Each event has named fields. The reader returns one JSON value, or `null` if no eligible event exists. Any candidate-specific decoding legend is part of that candidate's L0 and token count. The following programs query the time of the last confirmed AX event.

| Arm | Example program in L0 |
|---|---|
| Terse English | `From events, return the time of the last confirmed AX event.` |
| Named pipeline | `events → where(entity=AX, action=CONFIRMED) → last → get(time)` |
| Prefix expressions | `(get time (last (where (entity AX) (action CONFIRMED) events)))` |
| Bracket operators | `[from events][where entity=AX action=CONFIRMED][last][get time]` |

For example, the same L1 contains AX confirmed at 08:40, AX proposed at 10:30, and an unrelated XA confirmation at 11:20, in that source order. The expected JSON string is `"08:40"`. Change only the AX proposal into a confirmation and all four arms should return `"10:30"`. A program with `last` scoped over the whole source would select XA. Fix the complete programs, legends and keys before making calls. Send each candidate directly to the participant.

## First matrix

Rows are the four spellings. Columns are four semantic operations. For the first screen use a fixed reader profile and one shared event-record schema. Within each column keep identical L1 bytes, answer type and grading across spellings.

| Column | Single change in paired inputs | Failure the pair can reveal |
|---|---|---|
| Field and entity selection | Swap the times on AX and XA while keeping IDs and source order fixed | Lookup follows the distractor entity |
| Filter and order | Turn AX's last proposal into a confirmation | Reader chooses the last event without checking status |
| Scope of an exception | Mark the latest confirmation as withdrawn while retaining an earlier valid confirmation | Reader drops all confirmations or keeps the withdrawn one |
| Reference binding | Change only the source ID of the event that supports the current state | Reader returns an action label, the previous ID or the ID of an unrelated row |

Use one base/twin pair per column in the development screen. Four spellings × four operations × two versions gives 32 first calls per model profile. Count a pair as passed only when both answers match their respective keys. Randomize dispatch, keep fresh independent contexts, and retain every first answer. Record semantic correctness, strict output format, payload-relative errors, tokens for the complete L0 and the full request, and transport-reported uncached input, cached input and output. A global winner cannot be inferred from one pair per operation.

## How to evolve the matrix

1. Advance promising spellings on correctness first, then compare cost per usable first answer. Keep terse English through each generation. Set the acceptance margin and budget before testing on more independent histories.
2. Cross a selected structural spelling with two vocabularies, named operations and short symbols. Keep grouping and meaning fixed. Charge the full decoding legend. A freely invented model dialect can enter here if its author supplies a decoder and the frozen examples resolve unambiguously.
3. Give finalists new histories, longer operator chains and a second model family. Compare syntax × model × operation before allowing a learned routing policy to choose the syntax. Split by underlying history.
4. To connect back to R1, repeat the same syntax comparison with a different **fixed** L1 representation within each block, such as a relation table or an ordered event thread. This measures whether the preferred spelling changes with the representation available to the reader.
