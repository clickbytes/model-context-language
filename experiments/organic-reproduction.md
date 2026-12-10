# Reproduce S30–S40

The public JSONL files contain one first attempt per assignment. Every turn records the public action, its incremental input hash, the starting context position, input and output token counts and the termination flag. S34 onwards retain action-shaped public output and mark omitted malformed responses. Each episode carries the checkpoint name and SHA-256, runtime version, chat-template hash, context size and decoding configuration. World seeds reconstruct the opening and every observation.

## Replay without a model

From the repository root, with Python 3.12 or later:

```sh
python experiments/organic_report.py --write results/organic-series.json
uv run --no-project --with matplotlib==3.10.8 python experiments/plot_organic.py
uv run --no-project --with tiktoken==0.12.0 --with matplotlib==3.10.8 python -m unittest discover -s experiments
python experiments/design_findings.py --check
```

The report replays all actions against their environment, checks frozen assignments, charges failed attempts and verifies both six-round selectors against the order of the captured observations. The plots use only the generated aggregate. The S30 lineage files contain one JSON event per line. [Report builder](organic_report.py) · [Figure source](plot_organic.py)

## Run the actors locally

Two separate environments were used on Windows with Python 3.12.10. The small profiles used the official CPU wheel for llama-cpp-python 0.3.19. The larger profiles used the official 0.3.38 Vulkan wheel and a GeForce RTX 3070 Ti. The larger models were loaded consecutively. All runs used greedy decoding, four CPU threads, a 3,072-token context and an 80-token action cap. Only incremental fragments enter the live model state after the first turn. Gemma 3's native template folds the instruction into the opening user message. [Small-profile wheel](https://github.com/abetlen/llama-cpp-python/releases/tag/v0.3.19) · [Vulkan wheel](https://github.com/abetlen/llama-cpp-python/releases/tag/v0.3.38-vulkan) · [Native inference methods](https://llama-cpp-python.readthedocs.io/en/latest/api-reference/#llama_cpp.Llama.eval)

| Profile | GGUF filename | Runtime |
|---|---|---|
| qwen | Qwen2.5-0.5B-Instruct-Q3_K_M.gguf | CPU 0.3.19 |
| gemma | gemma-3-1B-it-QAT-Q4_0.gguf | CPU 0.3.19 |
| qwen35 | Qwen3.5-4B.Q4_K_M.gguf | Vulkan 0.3.38 |
| gemma4 | gemma-4-E2B-it-Q4_K_M.gguf | Vulkan 0.3.38 |

Use the corresponding Python executable for each profile. Place new captures in a fresh directory. In the following shell example, set `MODEL` to an existing checkpoint, `P` to its profile name and `OUT` to the new output directory. The programs refuse to replace a first-attempt archive.

```sh
python experiments/organic_live.py --profile "$P" --model "$MODEL" --split dev --candidates base steps formula named ascii verbs rows --output "$OUT/s30-g1-$P.jsonl"
python experiments/organic_live.py --profile "$P" --model "$MODEL" --split dev --candidates first_example worked flat labels state rules_last steps_rows plan --output "$OUT/s30-g2-$P.jsonl"
python experiments/organic_search.py --profile "$P" --model "$MODEL" --previous "$OUT/s30-g1-$P.jsonl" "$OUT/s30-g2-$P.jsonl" --rounds 6 --output "$OUT/s30-search-$P.jsonl" --ledger "$OUT/s30-$P.events"
```

Once both small profiles have completed development, freeze the treatments with `python experiments/organic_transfer.py freeze --directory "$OUT" --manifest "$OUT/s30-finalists.json"`. Capture subsequent studies using the entry points below. The profile/model flags are as above. The manifest argument is a path to the indicated frozen file.

| Study | Profiles | Entry point and additional arguments | Output in the fresh directory |
|---|---|---|---|
| S30 transfer | small | `organic_transfer.py run --manifest …` | `s30-transfer-$P.jsonl` |
| S31, S32 | small | `relative_trial.py --study s31` or `--study s32` | `s31-$P.jsonl`, `s32-$P.jsonl` |
| S33 | small | `typed_actions.py` | `s33-$P.jsonl` |
| S34 | large | `organic_replication.py --manifest …` | `s34-$P.jsonl` |
| S35 | all four | `thread_trial.py` | `s35-$P.jsonl` |
| S36 | large | `terminal_trial.py` | `s36-$P.jsonl` |
| S37 | large | `switch_transfer.py freeze --directory … --manifest …`, then `switch_transfer.py run --manifest …` | `s37-finalists.json`, `s37-$P.jsonl` |
| S38 | large | `pointer_trial.py` | `s38-$P.jsonl` |
| S39 | all four | `pointer_transfer.py freeze --directory … --manifest …`, then `pointer_transfer.py run --manifest …` | `s39-finalists.json`, `s39-$P.jsonl` |
| S40 | large | `anchor_trial.py` | `s40-$P.jsonl` |

For a completed series, the following commands independently re-tokenize each archived input fragment, check opening and continuation against native chat templates and run three neutral reset probes per profile. Run one command in each matching runtime. The reset probes are excluded from the experimental episode counts.

```sh
python experiments/organic_transport.py --profiles qwen gemma --directory "$OUT" --models-root "$MODELS_DIR" --output "$OUT/organic-native-small.json"
python experiments/organic_transport.py --profiles qwen35 gemma4 --directory "$OUT" --models-root "$MODELS_DIR" --output "$OUT/organic-native-large.json"
```

The native audits verify the counted input and continuity of positions. Output-token counts come from the live sampling loop, including the sampled stop when present. Its finite action grammar in S33 is fixed across all world states. No task rule is injected on subsequent turns. [Small native audit](../results/organic-native-small.json) · [Large native audit](../results/organic-native-large.json)
