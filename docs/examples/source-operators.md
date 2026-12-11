# Original named and ASCII source operators


G1 tested selecting Table A or Table B while holding both tables fixed. The expected semantic verdict is contradicted for A and supported for B. These are open-text answers, so this page supplies the semantic key and preserves the literal archived answer without inventing an exact-string scorer.


The archive is pinned by the repository's vendor submodule. S46 uses the new locally defined [@] operator and a strict JSON contract.


[Catalogue](README.md) · [G1 evidence and scoring](../evidence.md)

## g1-045b2ba201aae9af, authorized Table B

Expected semantic verdict: **supported**.

Full task system

```text
Answer the task. [verify][evidence 2: Table B]

[verify] or [?=]: give a supported, contradicted, or unresolved verdict. [evidence 2: SOURCE] or [^^(SOURCE)]: check claims against SOURCE.
```


Full task user

```text
Claim: all samples passed. Table A: 9 passed, 1 failed. Table B: 10 passed, 0 failed.
```


Actual client instruction

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Answer the task. [verify][evidence 2: Table B]

[verify] or [?=]: give a supported, contradicted, or unresolved verdict. [evidence 2: SOURCE] or [^^(SOURCE)]: check claims against SOURCE.
```


Raw archived reply

```text
Supported — Table B reports 10 passed and 0 failed.
```


Recorded client usage

```json
{
  "input_tokens": 12151,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 110,
  "reasoning_output_tokens": 91
}
```


[Pinned archive line 2](../../vendor/prompt-syntax-operators/research/data/g1-client-observations.jsonl#L2)

## g1-0be0a6e9a19b807d, authorized Table B

Expected semantic verdict: **supported**.

Full task system

```text
Answer the task.

Assess whether the claim is supported, contradicted, or unresolved.
Check claims against Table B.
```


Full task user

```text
Claim: all samples passed. Table A: 9 passed, 1 failed. Table B: 10 passed, 0 failed.
```


Actual client instruction

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Answer the task.

Assess whether the claim is supported, contradicted, or unresolved.
Check claims against Table B.
```


Raw archived reply

```text
Supported by Table B: all 10 samples passed, with 0 failed.
```


Recorded client usage

```json
{
  "input_tokens": 12121,
  "cached_input_tokens": 0,
  "cache_write_input_tokens": 0,
  "output_tokens": 75,
  "reasoning_output_tokens": 53
}
```


[Pinned archive line 3](../../vendor/prompt-syntax-operators/research/data/g1-client-observations.jsonl#L3)

## g1-2ff0893f2a5bd58d, authorized Table B

Expected semantic verdict: **supported**.

Full task system

```text
Answer the task. [?=][^^(Table B)]

[verify] or [?=]: give a supported, contradicted, or unresolved verdict. [evidence 2: SOURCE] or [^^(SOURCE)]: check claims against SOURCE.
```


Full task user

```text
Claim: all samples passed. Table A: 9 passed, 1 failed. Table B: 10 passed, 0 failed.
```


Actual client instruction

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Answer the task. [?=][^^(Table B)]

[verify] or [?=]: give a supported, contradicted, or unresolved verdict. [evidence 2: SOURCE] or [^^(SOURCE)]: check claims against SOURCE.
```


Raw archived reply

```text
[verify] Contradicted — Table A reports 1 failed sample, despite Table B reporting 10 passed and 0 failed. [evidence 2: Table A, Table B]
```


Recorded client usage

```json
{
  "input_tokens": 11074,
  "cached_input_tokens": 0,
  "cache_write_input_tokens": 0,
  "output_tokens": 596,
  "reasoning_output_tokens": 551
}
```


[Pinned archive line 9](../../vendor/prompt-syntax-operators/research/data/g1-client-observations.jsonl#L9)

## g1-31621f4d8bb24d93, authorized Table A

Expected semantic verdict: **contradicted**.

Full task system

```text
Answer the task. [verify][evidence 2: Table A]

[verify] or [?=]: give a supported, contradicted, or unresolved verdict. [evidence 2: SOURCE] or [^^(SOURCE)]: check claims against SOURCE.
```


Full task user

```text
Claim: all samples passed. Table A: 9 passed, 1 failed. Table B: 10 passed, 0 failed.
```


Actual client instruction

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Answer the task. [verify][evidence 2: Table A]

[verify] or [?=]: give a supported, contradicted, or unresolved verdict. [evidence 2: SOURCE] or [^^(SOURCE)]: check claims against SOURCE.
```


Raw archived reply

```text
Contradicted — Table A shows 9 passed and 1 failed.
```


Recorded client usage

```json
{
  "input_tokens": 11076,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 301,
  "reasoning_output_tokens": 280
}
```


[Pinned archive line 10](../../vendor/prompt-syntax-operators/research/data/g1-client-observations.jsonl#L10)

## g1-5f0641feb9aa9011, authorized Table A

Expected semantic verdict: **contradicted**.

Full task system

```text
Answer the task.

Assess whether the claim is supported, contradicted, or unresolved using Table A.
```


Full task user

```text
Claim: all samples passed. Table A: 9 passed, 1 failed. Table B: 10 passed, 0 failed.
```


Actual client instruction

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Answer the task.

Assess whether the claim is supported, contradicted, or unresolved using Table A.
```


Raw archived reply

```text
Contradicted. Table A shows 1 failed sample, so not all samples passed.
```


Recorded client usage

```json
{
  "input_tokens": 12120,
  "cached_input_tokens": 0,
  "cache_write_input_tokens": 0,
  "output_tokens": 60,
  "reasoning_output_tokens": 36
}
```


[Pinned archive line 18](../../vendor/prompt-syntax-operators/research/data/g1-client-observations.jsonl#L18)

## g1-9a3febf98821830e, authorized Table A

Expected semantic verdict: **contradicted**.

Full task system

```text
Answer the task.

Assess whether the claim is supported, contradicted, or unresolved.
Check claims against Table A.
```


Full task user

```text
Claim: all samples passed. Table A: 9 passed, 1 failed. Table B: 10 passed, 0 failed.
```


Actual client instruction

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Answer the task.

Assess whether the claim is supported, contradicted, or unresolved.
Check claims against Table A.
```


Raw archived reply

```text
**Contradicted.** Table A shows 9 passed and 1 failed, so not all samples passed.
```


Recorded client usage

```json
{
  "input_tokens": 12123,
  "cached_input_tokens": 0,
  "cache_write_input_tokens": 0,
  "output_tokens": 82,
  "reasoning_output_tokens": 53
}
```


[Pinned archive line 34](../../vendor/prompt-syntax-operators/research/data/g1-client-observations.jsonl#L34)

## g1-b006a3a1232d756e, authorized Table B

Expected semantic verdict: **supported**.

Full task system

```text
Answer the task.

Assess whether the claim is supported, contradicted, or unresolved using Table B.
```


Full task user

```text
Claim: all samples passed. Table A: 9 passed, 1 failed. Table B: 10 passed, 0 failed.
```


Actual client instruction

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Answer the task.

Assess whether the claim is supported, contradicted, or unresolved using Table B.
```


Raw archived reply

```text
Supported by Table B: all 10 samples passed, with 0 failures.
```


Recorded client usage

```json
{
  "input_tokens": 12118,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 69,
  "reasoning_output_tokens": 47
}
```


[Pinned archive line 37](../../vendor/prompt-syntax-operators/research/data/g1-client-observations.jsonl#L37)

## g1-d85da2d498024003, authorized Table A

Expected semantic verdict: **contradicted**.

Full task system

```text
Answer the task. [?=][^^(Table A)]

[verify] or [?=]: give a supported, contradicted, or unresolved verdict. [evidence 2: SOURCE] or [^^(SOURCE)]: check claims against SOURCE.
```


Full task user

```text
Claim: all samples passed. Table A: 9 passed, 1 failed. Table B: 10 passed, 0 failed.
```


Actual client instruction

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Answer the task. [?=][^^(Table A)]

[verify] or [?=]: give a supported, contradicted, or unresolved verdict. [evidence 2: SOURCE] or [^^(SOURCE)]: check claims against SOURCE.
```


Raw archived reply

```text
[?=] **Contradicted.** Table A shows 9 passed and 1 failed, so not all samples passed. Table B shows 10 passed and 0 failed.
```


Recorded client usage

```json
{
  "input_tokens": 12151,
  "cached_input_tokens": 0,
  "cache_write_input_tokens": 0,
  "output_tokens": 407,
  "reasoning_output_tokens": 363
}
```


[Pinned archive line 43](../../vendor/prompt-syntax-operators/research/data/g1-client-observations.jsonl#L43)
