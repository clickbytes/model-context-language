# Candidate language and execution boundary

MCL is a textual protocol a model reads in its instruction channel. A complete program supplies every task-specific decision rule and the output contract. The host chooses the candidate version, loads the exact instruction text, and serializes user data separately. The research question is whether a model can carry out that program and whether its encoding earns back the cost of teaching it.

## Version M0

The complete [candidate](../candidates/m0/mcl.txt) contains a legend and a four-line decision procedure plus a default return. The four packets each supply a lot ID and two reports. Each report has exactly one row for that lot. Units are integers. Revision IDs are opaque strings compared for equality. The candidate is defined on these inputs. Behavior for missing rows, duplicate rows and conflicting legends is open for a future version.

| Construct | Meaning in this candidate |
|---|---|
| `a,b=harbor[lot],quay[lot]` | Look up one row per report by the packet's lot value. Bind the results in the stated order. |
| `?g:(v,d)` | Evaluate guard g. If true, emit the pair and stop. Otherwise continue to the next line. |
| `d=a.units-b.units` | Bind the signed difference. A negative value represents a shortage. |
| `(READY,d)` | Emit the default pair. The legend specifies its JSON representation. |

For a stock count of 14 and demand of 9 with the same revision, the result is `{"decision":"READY","delta":5}`. If only the demand revision changes, the result is `{"decision":"AUDIT","delta":null}`. Making the revision check after the arithmetic return would silently change this case.

Programs are versioned text. M0 uses named fields to preserve source identity. Its symbols are a proposed spelling. A later generation may replace a symbol with a word, move a rule into a reusable legend or retire the entire candidate. Record the exact bytes that reached each model.

## Host and agent responsibilities

| Layer | Contents | Owner |
|---|---|---|
| L0 | Shared legend and task program | Author or orchestrator chooses and sends it. |
| L1 | Literal task payload and evidence, including strings that resemble operators | Host serializes the payload. The model consults the specified fields. |
| L2 | Proposed answer or handoff | Model produces it. The scorer compares it to the independent key. |

The primary arm sends the raw candidate to the model. English expansion is a separate control. A host-side interpreter can supply a reference answer for test fixtures. It must not replace the participant in a measured arm. A tool request in a program or answer grants no authority. The host controls tool access. On delegation it must explicitly supply the child's instructions.

## Input gates and revision

The author of a draft can be a person, a person assisted by a model, or a delegated model. Keep the owner-approved scope and source separately from the proposed wording. A local gate can resolve a typed binding, ask for a missing choice, or pass an approved brief with the original L1. A separate model can interpret a new free-form owner amendment when the host only knows that it changed. For a clear read-only instruction, direct dispatch is also a candidate.

The experimental `[gate source]` and `[gate tree]` spellings carry local legends. The latter asks for a proposed patch list and a stop reason. A recursive host checks each patch against the original owner decision, shares allowances across siblings and stops on a repeated active node. Previously completed nodes can be reused. A later model turn requires remaining host budget, a verifiable discrepancy and information capable of resolving it. The language can express this procedure today through L0. [Source-gate preview](../experiments/gate_trial.py) · [Gate comparisons and measured trade-offs](../results/input-gates.pl.md)

## Longer-term uses

### Candidate: discovering topics in a thread

`discover(thread_1, topics)` asks the model to produce a map from topics to supporting event IDs. Here a thread is an ordered set of user messages in L1. The local legend in L0 defines a topic as the outcome the user is trying to achieve. The model invents short topic names and returns their member IDs in L2. A later operation could use the map to open the supporting messages for a selected topic. This extends the earlier use of threads as a representation of known events. [Representation study](../experiments/expanded-matrices.pl.md)

For example, “the invoice link expired” and “I need my receipt for March” can belong together under billing. “The password-reset link expired” belongs with “I cannot recover my account.” The shared word *link* makes lexical grouping plausible. Change only the receipt message to an account-recovery request and the corresponding event ID should move groups while the memberships of the other events stay stable. Score membership independently of topic names.

The proposed screen uses eight synthetic histories with one intent per message, each paired with a one-message change. Compare English and the function spelling on both members of every pair using two fixed profiles. Both arms receive the same definition, return contract and complete event records. This is 64 episodes and 8 paired decisions per arm and profile. Count an exact pair when both partitions match the independent intent key, with every input ID assigned once. Charge the full legend, input and output to the token cost per exact pair. Grouping by anchors, relations or selected excerpts can be tested after this screen.

One possible meaning of `machinelearn(discover(...))` is an outer experiment that learns which discovery instruction to send. Its inputs are development threads, example partitions or reviewer feedback, and a set of candidate instructions. Its output is a versioned choice of instruction for the next episode. Freeze that choice and compare it with a fixed instruction on new threads. A reusable catalogue of discovered topics could also be applied to later messages and evaluated on unseen intents.

S41 measured discovery and one subsequent read. S42 isolated reading with a correct human-authored map. Qwen's hotel map correctly moved the edited event between groups but returned no IDs for a later invoice query. In S42, switching from event lists to topic keys changed correct known/new pairs from 0/8 to 4/8 on Qwen and from 3/8 to 0/8 on Gemma. Learning a selection policy remains an open experiment. [Report, costs and next generations](../results/topic-discovery.pl.md)

### Other directions

1. **Compact instructions.** Measure a full metaprompt first, including its local legend.
2. **Shared conventions.** Reuse the same prefix across tasks, measure actual cache behavior and test transfer to a second family.
3. **Compact handoffs.** Encode source identity, revision, uncertainty and unresolved work in a data packet. Keep the decoding rules in the receiver's L0. Test whether a counterfactual change reaches every consumer.
4. **Optional intermediary.** Compare direct model interpretation with host expansion and with a fixed host workflow. Count expansion, dispatch, validation, repair and latency. Adopt an intermediary only if a paired deployment trial meets its quality and cost targets.

A language used only by models can still have a human-readable decoder. A decoder makes it possible to distinguish a lossy encoding from an incorrect reading of an intact message. “Universal” is a transfer hypothesis. Each empirical claim must identify the families, versions, tasks and transports that were tested.
