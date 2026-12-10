# S20. Choose a feasible set of active offers

Starting revision `96312be`. Freeze this additional challenge while S19 collection runs, before reviewing its model scores. S19's offline token count already showed that the complete pipeline costs more than conventional prose on its single-offer tasks. S20 asks whether a new global decision changes the accuracy/cost tradeoff.

Ten new ledgers each receive four messages per profile. Two use the exact S19 active-offer metaprompts (standard English and notation). Two ask for an optimal portfolio using those same spellings. A portfolio first requires the active offers for one order before its cutoff. Choose a subset maximizing integer quantity within the budget, then minimize the number of offers, then prefer the lexicographically earliest ordered sequence of original offer positions. Return its ordered quote IDs and total. The empty subset is always feasible. All four assignments share byte-identical L1 within each case. The portfolio output necessarily changes shape from the active control.

The ten cases include a greedy trap, competing exact fills, a tie requiring source order, no feasible nonempty set, revocation and reinstatement, an offer worth zero, a three-offer optimum and a budget that cannot be filled. One single-edit cutoff pair shares its event stream, so there are nine source families. The hand-written keys must match a powerset oracle before launch. The reader receives only L0 and L1. No hints, examples, projection or optimization tool is supplied to the reader.

Eighty first attempts, 40 per Luna/xhigh profile, once S19 workers finish. Score exact typed JSON with array order. Report each task, spelling and profile out of ten, ordinary English vs notation on matching cases, full application token count, input per strictly correct job, and actual cached/uncached usage. Use the same descriptive substitution rule as S19. No retries, no optimization on observed scores.

[Frozen ledgers and keys](portfolio-cases.json) · [Programs and oracle](portfolio_trial.py)
