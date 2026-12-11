# Report every iteration

Publish each updated working paper to GitHub Releases with its PDF, expanded
manuscript and evidence manifest. The paper-release workflow runs on main when
paper sources or generated artifacts change. Confirm the release and its assets
before reporting publication complete.

For work in this repository, maintain the chronological [research log](RESEARCH-LOG.md). During a run, tell the user when a result, failure or change of direction affects the work. Record those events as they happen so an interrupted run can be resumed.

Append each entry to `journal/YYYY-MM.md` and link new months from the top-level log. When a measured comparison benefits from a figure, embed it in the log with its units, population, source and reproduction command. Keep the underlying observations and full study report in `results/`. A failed run with no observations belongs in the chronology with its reason and denominator.

Open each entry with the date, question and starting revision. Record the steps actually taken, relevant assumptions, evidence, decisions and outstanding work. Distinguish plans, offline measurements, live observations and projections. Include failed, skipped and partial trials with their reasons. For model studies, give scheduled and completed counts and link to the frozen protocol, first-attempt records, usage and replay command when available.

Close the entry with the verification performed and publication status. Give the user a concise final report linking to the entry, including important limitations and what remains open. Link to existing detailed reports instead of duplicating them. Keep credentials, account identifiers and private client logs out of public artifacts.
