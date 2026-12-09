# Starting evidence from the operator studies

The submodule pins the evidence available when MCL began. These were development trials using GPT-6 Luna at xhigh through a Codex client. They motivate the design of MCL. MCL has its own generation identifiers and starts with an offline pilot.

| Study | Observation | Consequence for MCL |
|---|---|---|
| [G1 instruction following](https://github.com/clickbytes/prompt-syntax-operators/blob/5650eac9a91238d19a41cea1d60b94092dec51c7/research/G1-CLIENT-RESULTS.md) | English met 7/8 targets. Taught ASCII met 6/8 and untaught ASCII 4/8. | Include the legend in cost. Compare against concise English. |
| [G1 teaching cost](https://github.com/clickbytes/prompt-syntax-operators/blob/5650eac9a91238d19a41cea1d60b94092dec51c7/research/G1-TEACHING-COST.md) | Cached and uncached usage moved in opposite directions. The client included runtime context. | Report prompt-only token counts and full observed client usage separately. |
| [G6–G10 diagnostics](https://github.com/clickbytes/prompt-syntax-operators/blob/5650eac9a91238d19a41cea1d60b94092dec51c7/research/SECOND-CYCLE.md) | Exact scoring gave English 8/10 and taught ASCII 6/10. Subsequent content inspection gave 10/10 and 9/10. One meaningful error selected a pending status for a published source. | Score decision, signed value and source behavior. Ignore immaterial JSON whitespace and key order. |
| [G11–G14 coordination](https://github.com/clickbytes/prompt-syntax-operators/blob/5650eac9a91238d19a41cea1d60b94092dec51c7/research/COORDINATION.md) | Source handoff, dependency planning, conditional delegation and field binding were tested separately. Valid execution order could coexist with a wrong field binding. | Inspect what data each consumer actually received. |
| [G15 paired execution](https://github.com/clickbytes/prompt-syntax-operators/blob/5650eac9a91238d19a41cea1d60b94092dec51c7/research/G15-PAIRED-PLANS.md) | Reference and model-authored plans each passed 4/4. The arms shared 13 downstream calls. Fresh planning added 16.20 seconds on average. | Reuse the counterfactual packets. Keep plan authorship, language choice and model cost distinct. |

G15 included a real subsequent audit with a signed receipt. M0 isolates the upstream decision to request that audit. It has no audit worker and awards no credit for resolving the signed record. A correct M0 result cannot be counted as a replication of the full G15 pipeline.
