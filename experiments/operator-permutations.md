# Two operator comparisons to run next

Prepared offline from revision `2698483`. Both designs keep executable instructions in L0 and pass L1 literally. Run either command to print one JSON assignment per line. Only `messages` goes to the model. The remaining fields identify the conditions and expected answer.

```sh
python experiments/operator_permutations.py stop-codes
python experiments/operator_permutations.py clusters
```

## Separate traversal wording from its output example

In the six new S27 cases the compact program gave the exact patch list on 6/6 GPT-6 cases and 5/6 GPT-5.6 cases. Both profiles returned an exact stop code on 3/6. The original programs differed in traversal wording and in the example of the output field. Both described stop conditions in prose. [Components and first attempts](../results/input-gates.pl.md) · [Machine-readable component scores](../results/input-gates.json)

| Traversal wording | `"stop":"pass\|ask\|budget\|cycle\|limit"` | `"stop":"reason"` |
|---|---|---|
| Full English | Archived English reference | New crossed cell |
| Compact `[gate tree]` | New crossed cell | Archived compact reference |

The generator changes only that JSON field example within each wording. It reuses the same six S27 transfer packets and keys. Of the 24 assignments per profile, 12 reproduce original messages byte for byte and 12 are new. For a new prospective comparison, run all four arms in fresh sessions, shuffled within profile and matched by graph. The original captures provide historical diagnostics. Score the exact patch list, exact stop and joint success. Publish discrepancies between a wrong action, a valid action with the wrong code, and a transport failure. Freeze separate unseen graphs before treating a gain as transfer.

The enumerated example costs **8 additional tokens per packet** in both wordings for these six graphs. Mean full instruction-plus-payload input is 251.5 tokens for English with the list, 243.5 without, 183.5 for compact with the list and 175.5 without. Whether those eight tokens recover exact answers remains open. Recount either grid with `uv run --no-project --with tiktoken==0.12.0 python experiments/operator_permutations.py stop-codes --summary` or replace `stop-codes` with `clusters`.

## Combine verification, source binding and brevity

G1's named and taught ASCII arms both reached 6/8 targets. They failed different items. The ASCII reader missed a source reversal and both forms missed a word limit. Test the two properties together with a verdict on one directive line. [Pinned G1 report](https://github.com/clickbytes/prompt-syntax-operators/blob/5650eac9a91238d19a41cea1d60b94092dec51c7/research/G1-CLIENT-RESULTS.md)

```text
Assess the claim. Name the source and give the decisive fact. [verify][evidence 2: Table A][brief 2: 12 words]
```

The generator appends one identical bilingual legend to every operator arm. Under Table A, one failure contradicts the claim. Under Table B all ten passed. The pinned parser checks all six orders × two spellings for each source. It only receives the L0 directive line. Two ordinary English controls ask for the same deliverable. All 26 assignments share one literal payload. With two profiles this would be 52 calls before repeats. Reusing the same packet isolates source sensitivity and gives no estimate of transfer to other tasks.

| Score separately | Rule |
|---|---|
| Source and verdict | Name the bound table and give its correct verdict. Record each as a separate outcome. |
| Decisive support | Credit equivalent wording of the independently specified fact. Review blinded to order, spelling and profile. |
| Brevity | Count whitespace-delimited words across the whole answer, with a ceiling of 12. |
| Joint execution | All four properties hold. Report paired source switches for each order and spelling, together with the English controls. |

The next matrix can then vary the location of the legend within L0 or the order of the source tables in L1, one factor at a time. Questions about order in a suffix cluster differ from questions about sequential program execution, where reversing two operations can change the intended answer.
