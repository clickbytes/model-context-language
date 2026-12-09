# Next generation: when is a larger trial worth running?

The current learned labels tied human-written labeled English on H4. H7 compared only JSON and those labels. The following is a proposed decision design for a future candidate. No confirmatory cases or calls have been enrolled.

## Cheap screen before any paid comparison

Freeze three controls: minimal JSON, terse labeled English and the incumbent learned pattern. Keep H4's schemas and codebook out of the reserved prompts. Use a new development workload where a receiver gets multiple records in one instruction, so a single column header could be reused. Pair a regular schema with irregular field names. Include row-order swaps and a missing middle field. Count the serializer, header, decoder, all records and final question under both reference tokenizers. Stop if none of the new programs reduces complete receiver input by at least 10% against the strongest control. Ten percent is a proposed practical threshold; the H4 tie fails it.

If a candidate passes, test limited paired first attempts on development material. Track wrong source, wrong time, lost pending status and unsupported answers separately. Charge extraction, any lookup and failed jobs. Reserve independent source histories before tuning further. Do not select a candidate by repeated inspection of reserved answers.

## A bounded cross-family confirmation

Use two independently versioned model families with identical frozen programs, packet bytes and legends. Give each a known-answer and an unanswerable query on each independent source history. Count the history as the experimental unit; all required fields and both answers must be right. Randomize all arm/family orders in advance. Use labeled English as the prespecified primary behavioral comparator based on H4; retain JSON as a secondary control. Establish transport, usage accounting and a run ceiling before enrollment.

A conservative design could enroll 72 independent source histories **per family**. For each family, a harmful discordance means English succeeds and the candidate fails. With zero such observations in 72, the one-sided exact binomial upper bound at alpha 0.025 is `1 − 0.025^(1/72) = 4.9944%`. Two family-specific bounds have at least 95% simultaneous coverage by Bonferroni. Shared histories across families are allowable for this correction; independence of the sampled histories within a family is essential. Counting two variants of one log as independent would invalidate the calculation. Zero discordances between two failing arms would be uninformative, so also require at least 70/72 usable candidate histories per family as a separate descriptive quality floor.

Promote only if both quality floors hold, both upper bounds are below 5%, complete receiver tokens improve at least 10% against each simple control, and observed cost per usable result is worthwhile for the intended workload. Report cache stratification and total usage even if exact pricing is unavailable. Any harm at this sample size misses the proposed zero-harm gate; retain the outcome and revise on development data. This conservative plan is a decision rule with explicit assumptions, not a power estimate for arbitrary effects.

First test the cheap screen. A universal-language claim would also require task families with different decision semantics and model transfer beyond the named profiles; the dispatch, theater and print tasks all shared a three-field state.
