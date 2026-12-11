# Choose a subset under a budget

Measured S46 examples. All outputs below are raw archived model text.

Each rendering includes its full local definition. The rule and JSON contract are shared.

[Catalogue](README.md) · [Frozen protocol](../../experiments/syntax-showcase-protocol.md)

## Development pair

### Payload 1
Full L1

```json
{"budget":10,"offers":[{"id":"A","units":10},{"id":"B","units":6},{"id":"C","units":4}]}
```

Independent expected L2

```json
["A"]
```


#### English L0


```text
Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 99, output 8 native tokens, one call. Raw L2

```text
["A","B","C"]
```

[Archive line 5](../../results/s46-development-qwen35.jsonl#L5)
**gemma4** returned format. Input 94, output 7 native tokens, one call. Raw L2

```text
{"A", "B"}
```

[Archive line 5](../../results/s46-development-gemma4.jsonl#L5)

#### Named L0


```text
[optimize]
Local legend: [optimize] means: Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 111, output 8 native tokens, one call. Raw L2

```text
["A","B","C"]
```

[Archive line 4](../../results/s46-development-qwen35.jsonl#L4)
**gemma4** returned wrong. Input 106, output 8 native tokens, one call. Raw L2

```text
{"A": 10}
```

[Archive line 4](../../results/s46-development-gemma4.jsonl#L4)

#### Ascii L0


```text
[@]
Local legend: [@] means: Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 109, output 8 native tokens, one call. Raw L2

```text
["A","B","C"]
```

[Archive line 21](../../results/s46-development-qwen35.jsonl#L21)
**gemma4** returned wrong. Input 104, output 8 native tokens, one call. Raw L2

```text
{"A": 10}
```

[Archive line 21](../../results/s46-development-gemma4.jsonl#L21)

#### Program L0


```text
SUBSETS | SUM(units)<=budget | BEST(max sum,min count,lex IDs) | IDs
Local definition of this program: Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 125, output 4 native tokens, one call. Raw L2

```text
["A"]
```

[Archive line 35](../../results/s46-development-qwen35.jsonl#L35)
**gemma4** returned format. Input 124, output 7 native tokens, one call. Raw L2

```text
{"A", "B"}
```

[Archive line 35](../../results/s46-development-gemma4.jsonl#L35)

### Payload 2
Full L1

```json
{"budget":9,"offers":[{"id":"A","units":10},{"id":"B","units":6},{"id":"C","units":4}]}
```

Independent expected L2

```json
["B"]
```


#### English L0


```text
Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 98, output 6 native tokens, one call. Raw L2

```text
["B","C"]
```

[Archive line 57](../../results/s46-development-qwen35.jsonl#L57)
**gemma4** returned format. Input 93, output 7 native tokens, one call. Raw L2

```text
{"A", "B"}
```

[Archive line 57](../../results/s46-development-gemma4.jsonl#L57)

#### Named L0


```text
[optimize]
Local legend: [optimize] means: Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 110, output 8 native tokens, one call. Raw L2

```text
["A","B","C"]
```

[Archive line 25](../../results/s46-development-qwen35.jsonl#L25)
**gemma4** returned format. Input 105, output 6 native tokens, one call. Raw L2

```text
{"A","B"}
```

[Archive line 25](../../results/s46-development-gemma4.jsonl#L25)

#### Ascii L0


```text
[@]
Local legend: [@] means: Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 108, output 8 native tokens, one call. Raw L2

```text
["A","B","C"]
```

[Archive line 33](../../results/s46-development-qwen35.jsonl#L33)
**gemma4** returned wrong. Input 103, output 20 native tokens, one call. Raw L2

```text
{"A": 10, "B": 6, "C": 4}
```

[Archive line 33](../../results/s46-development-gemma4.jsonl#L33)

#### Program L0


```text
SUBSETS | SUM(units)<=budget | BEST(max sum,min count,lex IDs) | IDs
Local definition of this program: Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 124, output 6 native tokens, one call. Raw L2

```text
["B","C"]
```

[Archive line 37](../../results/s46-development-qwen35.jsonl#L37)
**gemma4** returned format. Input 123, output 7 native tokens, one call. Raw L2

```text
{"A", "B"}
```

[Archive line 37](../../results/s46-development-gemma4.jsonl#L37)

A pair passes only when both payloads produce the exact expected JSON. Quoted strings, booleans and numeric values keep their JSON types.

## Transfer pair

### Payload 1
Full L1

```json
{"budget":17,"offers":[{"id":"R9","units":17},{"id":"M4","units":13},{"id":"V2","units":4}]}
```

Independent expected L2

```json
["R9"]
```


#### English L0


```text
Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 103, output 11 native tokens, one call. Raw L2

```text
["R9","M4","V2"]
```

[Archive line 55](../../results/s46-transfer-qwen35.jsonl#L55)
**gemma4** returned format. Input 98, output 9 native tokens, one call. Raw L2

```text
{"R9", "M4"}
```

[Archive line 55](../../results/s46-transfer-gemma4.jsonl#L55)

#### Named L0


```text
[optimize]
Local legend: [optimize] means: Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 115, output 11 native tokens, one call. Raw L2

```text
["R9","M4","V2"]
```

[Archive line 17](../../results/s46-transfer-qwen35.jsonl#L17)
**gemma4** returned wrong. Input 110, output 8 native tokens, one call. Raw L2

```text
{"R9":17}
```

[Archive line 17](../../results/s46-transfer-gemma4.jsonl#L17)

#### Ascii L0


```text
[@]
Local legend: [@] means: Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 113, output 11 native tokens, one call. Raw L2

```text
["R9","M4","V2"]
```

[Archive line 23](../../results/s46-transfer-qwen35.jsonl#L23)
**gemma4** returned wrong. Input 108, output 8 native tokens, one call. Raw L2

```text
{"R9":17}
```

[Archive line 23](../../results/s46-transfer-gemma4.jsonl#L23)

#### Program L0


```text
SUBSETS | SUM(units)<=budget | BEST(max sum,min count,lex IDs) | IDs
Local definition of this program: Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 129, output 5 native tokens, one call. Raw L2

```text
["R9"]
```

[Archive line 49](../../results/s46-transfer-qwen35.jsonl#L49)
**gemma4** returned wrong. Input 128, output 8 native tokens, one call. Raw L2

```text
{"R9":"17"}
```

[Archive line 49](../../results/s46-transfer-gemma4.jsonl#L49)

### Payload 2
Full L1

```json
{"budget":16,"offers":[{"id":"R9","units":17},{"id":"M4","units":13},{"id":"V2","units":4}]}
```

Independent expected L2

```json
["M4"]
```


#### English L0


```text
Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 103, output 8 native tokens, one call. Raw L2

```text
["M4","V2"]
```

[Archive line 18](../../results/s46-transfer-qwen35.jsonl#L18)
**gemma4** returned format. Input 98, output 8 native tokens, one call. Raw L2

```text
{"R9","M4"}
```

[Archive line 18](../../results/s46-transfer-gemma4.jsonl#L18)

#### Named L0


```text
[optimize]
Local legend: [optimize] means: Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 115, output 8 native tokens, one call. Raw L2

```text
["M4","V2"]
```

[Archive line 7](../../results/s46-transfer-qwen35.jsonl#L7)
**gemma4** returned format. Input 110, output 8 native tokens, one call. Raw L2

```text
{"R9","M4"}
```

[Archive line 7](../../results/s46-transfer-gemma4.jsonl#L7)

#### Ascii L0


```text
[@]
Local legend: [@] means: Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 113, output 8 native tokens, one call. Raw L2

```text
["M4","V2"]
```

[Archive line 20](../../results/s46-transfer-qwen35.jsonl#L20)
**gemma4** returned wrong. Input 108, output 8 native tokens, one call. Raw L2

```text
{"R9":17}
```

[Archive line 20](../../results/s46-transfer-gemma4.jsonl#L20)

#### Program L0


```text
SUBSETS | SUM(units)<=budget | BEST(max sum,min count,lex IDs) | IDs
Local definition of this program: Choose a subset of offers without replacement maximizing total units at or below budget. Break ties by fewer offers, then alphabetically smallest sorted ID list. Return that sorted ID list.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 129, output 8 native tokens, one call. Raw L2

```text
["V2","M4"]
```

[Archive line 14](../../results/s46-transfer-qwen35.jsonl#L14)
**gemma4** returned wrong. Input 128, output 14 native tokens, one call. Raw L2

```text
{"R9":"17","M4":"13"}
```

[Archive line 14](../../results/s46-transfer-gemma4.jsonl#L14)

A pair passes only when both payloads produce the exact expected JSON. Quoted strings, booleans and numeric values keep their JSON types.
