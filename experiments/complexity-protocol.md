# S19. Query complexity against a standard prompt

Start at `33d3220`. Keep the full source packet, requested two-element result, client wrapper, profile and effort fixed. Change the question and its spelling independently. Each of twelve newly authored packets gets every cell of a three-by-three matrix. Two pairs of packets are deliberate single-edit counterfactuals, leaving ten source families. Packets have 3–22 input events, including events after the cutoff.

| Level | Decision the reader must make |
|---|---|
| Offer | Choose the latest offer for the requested order in the prefix. |
| Released | Require a release after that offer for the same order and quote in the prefix. Rank by offer position. |
| Active | Join decisions to reviewer rights, replay withdrawals and reinstatements, then select the latest eligible offer. |

The primary comparator is a conventional concise English paragraph for a competent general-purpose model. The second control gives the same task as English steps. The candidate uses a pipeline with a local legend. All three are independently worded in L0 and share the same schema declaration and output contract. All nine cells receive byte-identical L1 within a case. No source projection, tool calls by readers, few-shot examples, or external operator glossary. Every token of the schema, legend and payload counts. L0 remains the instruction channel and L1 contains only ledger data.

The two requested profiles are GPT-6 Luna xhigh and GPT-5.6 Luna xhigh. Freeze all nine L0 texts, twelve payloads, and 36 hand-authored keys before collection. Run the existing seeded, per-profile fresh-session collector, at most three workers per profile. There are 216 scheduled first attempts (108 per profile). No retries or prompt revisions after observing scores. Keep client exclusions and unsent cases in the primary denominator and report them separately.

Score exact typed JSON arrays against the quote identifier and its original offered quantity; an empty selection must return two nulls. Each profile/level/arm is scored out of 12. On each matched history record who alone was correct against standard English, the actual answer for each failure, and both counterfactuals' sensitivity. Report prompt-only and full application input tokens, input per strictly correct job, cached/uncached transport input and generated tokens. These are exploratory observed differences. Only recommend substituting notation at a level if it matches or exceeds standard on both profiles, all cells are complete, and uses fewer mean full input tokens. Check whether stepped English is also cheaper or more reliable. No noninferiority claim on this small, related set.

[Frozen prompts and runner](complexity_ladder.py) · [Full ledgers and handwritten keys](complexity-cases.json)
