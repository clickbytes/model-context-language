# Model Context Language (MCL)

Can a model execute a compact metaprompt as reliably as concise English while using fewer context tokens, including the legend? MCL is a research project on this question and on whether the same program and legend transfer across model families.

The model reads the program in its instructions (L0). The task and source material arrive separately as user data (L1). Each trial scores the resulting answer (L2).

## First experiment

Start with the G15 inventory task in the [operator studies](vendor/prompt-syntax-operators/research/G15-PAIRED-PLANS.md). Compare concise English, English with existing operators, and a complete MCL candidate on the same packets. Preserve the revision mismatch that requires an audit. Count the full metaprompt and legend, and record cached input, uncached input and output separately. Report decision accuracy alongside token use.

The operator studies are included as a Git submodule. After cloning, run `git submodule update --init --recursive` to check out the recorded revision.
