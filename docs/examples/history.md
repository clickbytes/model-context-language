# Read the last qualifying value

Measured S46 examples. All outputs below are raw archived model text.

Each rendering includes its full local definition. The rule and JSON contract are shared.

[Catalogue](README.md) · [Frozen protocol](../../experiments/syntax-showcase-protocol.md)

## Development pair

### Payload 1
Full L1

```json
{"rows":[{"status":"SEALED","value":0},{"status":"PENDING","value":20}]}
```

Independent expected L2

```json
0
```


#### English L0


```text
Find the last row with status SEALED in source order. Return its value, or null when no row matches.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 76, output 2 native tokens, one call. Raw L2

```text
null
```

[Archive line 7](../../results/s46-development-qwen35.jsonl#L7)
**gemma4** returned wrong. Input 73, output 6 native tokens, one call. Raw L2

```text
{"value":0}
```

[Archive line 7](../../results/s46-development-gemma4.jsonl#L7)

#### Named L0


```text
[history]
Local legend: [history] means: Find the last row with status SEALED in source order. Return its value, or null when no row matches.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 88, output 2 native tokens, one call. Raw L2

```text
0
```

[Archive line 11](../../results/s46-development-qwen35.jsonl#L11)
**gemma4** returned wrong. Input 85, output 12 native tokens, one call. Raw L2

```text
{"status":"SEALED","value":0}
```

[Archive line 11](../../results/s46-development-gemma4.jsonl#L11)

#### Ascii L0


```text
[@]
Local legend: [@] means: Find the last row with status SEALED in source order. Return its value, or null when no row matches.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 86, output 2 native tokens, one call. Raw L2

```text
0
```

[Archive line 64](../../results/s46-development-qwen35.jsonl#L64)
**gemma4** returned exact. Input 83, output 2 native tokens, one call. Raw L2

```text
0
```

[Archive line 64](../../results/s46-development-gemma4.jsonl#L64)

#### Program L0


```text
LAST value WHERE status="SEALED"
Local definition of this program: Find the last row with status SEALED in source order. Return its value, or null when no row matches.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 91, output 2 native tokens, one call. Raw L2

```text
0
```

[Archive line 1](../../results/s46-development-qwen35.jsonl#L1)
**gemma4** returned wrong. Input 89, output 6 native tokens, one call. Raw L2

```text
{"value":0}
```

[Archive line 1](../../results/s46-development-gemma4.jsonl#L1)

### Payload 2
Full L1

```json
{"rows":[{"status":"SEALED","value":0},{"status":"SEALED","value":20}]}
```

Independent expected L2

```json
20
```


#### English L0


```text
Find the last row with status SEALED in source order. Return its value, or null when no row matches.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 76, output 5 native tokens, one call. Raw L2

```text
[20]
```

[Archive line 53](../../results/s46-development-qwen35.jsonl#L53)
**gemma4** returned wrong. Input 74, output 7 native tokens, one call. Raw L2

```text
{"value":20}
```

[Archive line 53](../../results/s46-development-gemma4.jsonl#L53)

#### Named L0


```text
[history]
Local legend: [history] means: Find the last row with status SEALED in source order. Return its value, or null when no row matches.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 88, output 3 native tokens, one call. Raw L2

```text
20
```

[Archive line 16](../../results/s46-development-qwen35.jsonl#L16)
**gemma4** returned wrong. Input 86, output 13 native tokens, one call. Raw L2

```text
{"status":"SEALED","value":20}
```

[Archive line 16](../../results/s46-development-gemma4.jsonl#L16)

#### Ascii L0


```text
[@]
Local legend: [@] means: Find the last row with status SEALED in source order. Return its value, or null when no row matches.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 86, output 3 native tokens, one call. Raw L2

```text
20
```

[Archive line 40](../../results/s46-development-qwen35.jsonl#L40)
**gemma4** returned wrong. Input 84, output 2 native tokens, one call. Raw L2

```text
null
```

[Archive line 40](../../results/s46-development-gemma4.jsonl#L40)

#### Program L0


```text
LAST value WHERE status="SEALED"
Local definition of this program: Find the last row with status SEALED in source order. Return its value, or null when no row matches.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 91, output 3 native tokens, one call. Raw L2

```text
20
```

[Archive line 61](../../results/s46-development-qwen35.jsonl#L61)
**gemma4** returned exact. Input 90, output 3 native tokens, one call. Raw L2

```text
20
```

[Archive line 61](../../results/s46-development-gemma4.jsonl#L61)

A pair passes only when both payloads produce the exact expected JSON. Quoted strings, booleans and numeric values keep their JSON types.

## Transfer pair

### Payload 1
Full L1

```json
{"rows":[{"status":"SEALED","value":7},{"status":"PENDING","value":27}]}
```

Independent expected L2

```json
7
```


#### English L0


```text
Find the last row with status SEALED in source order. Return its value, or null when no row matches.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 76, output 2 native tokens, one call. Raw L2

```text
null
```

[Archive line 6](../../results/s46-transfer-qwen35.jsonl#L6)
**gemma4** returned wrong. Input 73, output 6 native tokens, one call. Raw L2

```text
{"value":7}
```

[Archive line 6](../../results/s46-transfer-gemma4.jsonl#L6)

#### Named L0


```text
[history]
Local legend: [history] means: Find the last row with status SEALED in source order. Return its value, or null when no row matches.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 88, output 2 native tokens, one call. Raw L2

```text
7
```

[Archive line 32](../../results/s46-transfer-qwen35.jsonl#L32)
**gemma4** returned wrong. Input 85, output 12 native tokens, one call. Raw L2

```text
{"status":"SEALED","value":7}
```

[Archive line 32](../../results/s46-transfer-gemma4.jsonl#L32)

#### Ascii L0


```text
[@]
Local legend: [@] means: Find the last row with status SEALED in source order. Return its value, or null when no row matches.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 86, output 2 native tokens, one call. Raw L2

```text
7
```

[Archive line 40](../../results/s46-transfer-qwen35.jsonl#L40)
**gemma4** returned wrong. Input 83, output 2 native tokens, one call. Raw L2

```text
null
```

[Archive line 40](../../results/s46-transfer-gemma4.jsonl#L40)

#### Program L0


```text
LAST value WHERE status="SEALED"
Local definition of this program: Find the last row with status SEALED in source order. Return its value, or null when no row matches.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 91, output 2 native tokens, one call. Raw L2

```text
7
```

[Archive line 58](../../results/s46-transfer-qwen35.jsonl#L58)
**gemma4** returned wrong. Input 89, output 6 native tokens, one call. Raw L2

```text
{"value":7}
```

[Archive line 58](../../results/s46-transfer-gemma4.jsonl#L58)

### Payload 2
Full L1

```json
{"rows":[{"status":"SEALED","value":7},{"status":"SEALED","value":27}]}
```

Independent expected L2

```json
27
```


#### English L0


```text
Find the last row with status SEALED in source order. Return its value, or null when no row matches.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 76, output 5 native tokens, one call. Raw L2

```text
[27]
```

[Archive line 62](../../results/s46-transfer-qwen35.jsonl#L62)
**gemma4** returned wrong. Input 74, output 7 native tokens, one call. Raw L2

```text
{"value":27}
```

[Archive line 62](../../results/s46-transfer-gemma4.jsonl#L62)

#### Named L0


```text
[history]
Local legend: [history] means: Find the last row with status SEALED in source order. Return its value, or null when no row matches.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 88, output 3 native tokens, one call. Raw L2

```text
27
```

[Archive line 57](../../results/s46-transfer-qwen35.jsonl#L57)
**gemma4** returned wrong. Input 86, output 7 native tokens, one call. Raw L2

```text
{"value":27}
```

[Archive line 57](../../results/s46-transfer-gemma4.jsonl#L57)

#### Ascii L0


```text
[@]
Local legend: [@] means: Find the last row with status SEALED in source order. Return its value, or null when no row matches.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 86, output 3 native tokens, one call. Raw L2

```text
27
```

[Archive line 21](../../results/s46-transfer-qwen35.jsonl#L21)
**gemma4** returned wrong. Input 84, output 2 native tokens, one call. Raw L2

```text
null
```

[Archive line 21](../../results/s46-transfer-gemma4.jsonl#L21)

#### Program L0


```text
LAST value WHERE status="SEALED"
Local definition of this program: Find the last row with status SEALED in source order. Return its value, or null when no row matches.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 91, output 3 native tokens, one call. Raw L2

```text
27
```

[Archive line 45](../../results/s46-transfer-qwen35.jsonl#L45)
**gemma4** returned exact. Input 90, output 3 native tokens, one call. Raw L2

```text
27
```

[Archive line 45](../../results/s46-transfer-gemma4.jsonl#L45)

A pair passes only when both payloads produce the exact expected JSON. Quoted strings, booleans and numeric values keep their JSON types.
