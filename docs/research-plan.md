# Research path from examples to a reusable representation

The catalogue now supplies complete prompts and observed answers for the task families
below. New measurements should follow the branch associated with the observed failure.
The graph records what is completed and what remains an experiment.

```mermaid
flowchart TD
    A["Completed · Archive English, operators, programs and references"] --> B["Completed · Publish full L0, L1, keys and model answers"]
    B --> C["Completed · S46 paired rendering comparison, 256 calls"]
    C --> D["Completed · Reserved fixture shift without prompt tuning"]
    D --> E{"Where did the attempt fail?"}
    E --> F["Decision · Wrong source, row, eligibility or arithmetic"]
    E --> G["Format · Wrong JSON type, Markdown or extra fields"]
    E --> H["Host · Wrong table snapshot or unresolvable reference"]
    F --> I["Proposed · Isolate source binding and scope of one operation"]
    G --> J["Proposed · Compare explicit output examples and constrained decoding"]
    H --> K["Codec tests · Snapshot mismatch, row order and invalid IDs"]
    I --> L["Freeze revised prompts and untouched transfer tasks"]
    J --> L
    K --> L
    L --> M["Measure all input, output, failed calls and host work"]
    M --> N{"Accuracy preserved and total cost lower?"}
    N -->|Yes| O["Replicate on new checkpoints and independent datasets"]
    N -->|No| P["Record failure and revise one factor"]
    P --> L
    O --> Q{"Transfer repeats?"}
    Q -->|Yes| R["Candidate adapter trial with real application traffic"]
    Q -->|No| S["Document model and task-specific use"]
```

## A measured example of choosing the next experiment

In the S46 development portfolio, Qwen returned `["A","B","C"]` under English when
the expected optimum was `["A"]`. The program spelling returned `["A"]` on that
same payload. This motivates testing whether an explicit subset enumeration or the
procedure-shaped prefix changes constraint following. On the reserved fixture shift,
the program rendering solved 7/16 tasks in aggregate, down from 9/16. The recorded
comparison cannot establish which component caused the difference.
[Complete optimization cards](examples/optimize.md) · [Aggregate results](../results/syntax-showcase.md)

In S44, Gemma always returned numeric index `1`. Reordering rows changed what that
index meant, and semantic accuracy fell. The next comparison asked for IDs already
visible in the data. In S45, Gemma ID replies preserved the result for 14/20 row-order
pairs, while Qwen preserved only 5/20. This gives a concrete reason to retain a model
and task-specific baseline when evaluating a codec.
[Row-reference cards](examples/record-references.md) · [S45](../results/rowref-general.pl.md)

In S38, a shorter citation format helped on one-read development tasks but failed on
longer transfer threads. A valid final reference cannot recover evidence the agent
never reached. The next experiment can cross the edge-selection instruction with
when the agent saves the terminal evidence. Full trajectories show which reads and
citations would change.
[Sequential traces](examples/evidence-threads.md) · [Original proposed experiment](../results/organic-series.pl.md)

## Proposed next comparison

Use the frozen S46 prompts as baselines, then add a separate output-contract factor:
plain JSON instruction, one concrete schema example, and constrained decoding using
the same schema. This would test formatting without changing the task rule. Freeze
both development and fresh transfer inputs before collection. Report semantic
correctness, schema compliance and their intersection.

For source and graph failures, vary the binding or edge rule independently of the
output schema. For record references, compare ID, index and full fields on the same
new tables, accounting for dictionary setup and all host lookups. A production adapter
trial follows successful transfer and includes latency, bytes sent and costs of
establishing and updating table snapshots. These are future experiments.

## Publication checks

The catalogue builders validate full prompts, keys, archive positions and replayed
trajectories. Generated pages include both successful and failed replies. The research
journal records the fixed protocol, scheduled and completed counts, findings,
verification and publication status.

The [hypothetical development examples](worked-examples.md) remain marked as proposals.
They provide designs for further studies and have separate status from observed
[catalogue results](examples/README.md).
