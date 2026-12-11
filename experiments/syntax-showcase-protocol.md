# S46 paired syntax showcase

Frozen before collection on 2026-12-11, starting revision e2b3238.

Eight tasks cover verification, last-qualified-row extraction, constrained record selection,
subset optimization, two-source reconciliation, graph traversal, explicit-goal grouping
and reading the newest confirmed state after a proposal. Every task has two payloads
with one changed condition and different answer keys.

Four renderings use the same complete rule and JSON answer contract. English gives
the rule directly. Named and ASCII renderings introduce a locally defined operator.
The program rendering introduces a locally defined procedure, pipeline or function.
Every definition is sent on every call. Comparing these measures the effect and overhead
of those wrappers, not the benefit of an independently shortened rule.

The fixed development and transfer fixtures are both declared before measurement.
Transfer changes vocabulary and quantities and lengthens the traversal graph.
It is a reserved fixture shift with no tuning between splits, not a random external dataset.
Each split schedules 8 tasks × 2 payloads × 4 renderings × 2 checkpoints = 128 first calls.
Total 256 calls, fresh context, greedy decoding, output cap 160 tokens, no retries.
Do not select a winner or rewrite instructions after seeing development results.

An independent Python solver supplies each exact JSON key. Booleans and integers are
distinguished. Formatting failures and valid-but-wrong JSON are reported separately.
One pair passes only when both payloads pass. Total native input/output tokens include
all failures and sampled stops. Native model template and checkpoint hashes are archived.
The new grouping task uses explicit goal labels, so it tests grouping, not semantic intent discovery.
Graph traversal uses a fully visible graph, so it tests execution, not live retrieval.

The public catalogue will show the complete instruction, payload, expected answer,
raw reply and scoring for both models. It must include failures and preserve split labels.
