# Reconcile two sources

Measured S46 examples. All outputs below are raw archived model text.

Each rendering includes its full local definition. The rule and JSON contract are shared.

[Catalogue](README.md) · [Frozen protocol](../../experiments/syntax-showcase-protocol.md)

## Development pair

### Payload 1
Full L1

```json
{"selected":"A","stock":{"A":14,"B":6},"demand":{"A":9,"B":10}}
```

Independent expected L2

```json
5
```


#### English L0


```text
Look up the selected lot in both stock and demand. Return stock minus demand as an integer.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 76, output 2 native tokens, one call. Raw L2

```text
5
```

[Archive line 28](../../results/s46-development-qwen35.jsonl#L28)
**gemma4** returned wrong. Input 73, output 9 native tokens, one call. Raw L2

```text
{
"A":5
}
```

[Archive line 28](../../results/s46-development-gemma4.jsonl#L28)

#### Named L0


```text
[reconcile]
Local legend: [reconcile] means: Look up the selected lot in both stock and demand. Return stock minus demand as an integer.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 92, output 2 native tokens, one call. Raw L2

```text
5
```

[Archive line 6](../../results/s46-development-qwen35.jsonl#L6)
**gemma4** returned format. Input 89, output 4 native tokens, one call. Raw L2

```text
{-5}
```

[Archive line 6](../../results/s46-development-gemma4.jsonl#L6)

#### Ascii L0


```text
[@]
Local legend: [@] means: Look up the selected lot in both stock and demand. Return stock minus demand as an integer.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 86, output 2 native tokens, one call. Raw L2

```text
5
```

[Archive line 19](../../results/s46-development-qwen35.jsonl#L19)
**gemma4** returned wrong. Input 83, output 11 native tokens, one call. Raw L2

```text
{"A":5,"B":-4}
```

[Archive line 19](../../results/s46-development-gemma4.jsonl#L19)

#### Program L0


```text
stock[selected] - demand[selected]
Local definition of this program: Look up the selected lot in both stock and demand. Return stock minus demand as an integer.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 90, output 2 native tokens, one call. Raw L2

```text
5
```

[Archive line 39](../../results/s46-development-qwen35.jsonl#L39)
**gemma4** returned exact. Input 89, output 2 native tokens, one call. Raw L2

```text
5
```

[Archive line 39](../../results/s46-development-gemma4.jsonl#L39)

### Payload 2
Full L1

```json
{"selected":"B","stock":{"A":14,"B":6},"demand":{"A":9,"B":10}}
```

Independent expected L2

```json
-4
```


#### English L0


```text
Look up the selected lot in both stock and demand. Return stock minus demand as an integer.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 76, output 3 native tokens, one call. Raw L2

```text
-4
```

[Archive line 12](../../results/s46-development-qwen35.jsonl#L12)
**gemma4** returned wrong. Input 73, output 7 native tokens, one call. Raw L2

```text
{"result": -4}
```

[Archive line 12](../../results/s46-development-gemma4.jsonl#L12)

#### Named L0


```text
[reconcile]
Local legend: [reconcile] means: Look up the selected lot in both stock and demand. Return stock minus demand as an integer.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 92, output 3 native tokens, one call. Raw L2

```text
-4
```

[Archive line 56](../../results/s46-development-qwen35.jsonl#L56)
**gemma4** returned format. Input 89, output 4 native tokens, one call. Raw L2

```text
{-4}
```

[Archive line 56](../../results/s46-development-gemma4.jsonl#L56)

#### Ascii L0


```text
[@]
Local legend: [@] means: Look up the selected lot in both stock and demand. Return stock minus demand as an integer.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 86, output 3 native tokens, one call. Raw L2

```text
-4
```

[Archive line 36](../../results/s46-development-qwen35.jsonl#L36)
**gemma4** returned wrong. Input 83, output 7 native tokens, one call. Raw L2

```text
{"B":-4}
```

[Archive line 36](../../results/s46-development-gemma4.jsonl#L36)

#### Program L0


```text
stock[selected] - demand[selected]
Local definition of this program: Look up the selected lot in both stock and demand. Return stock minus demand as an integer.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 90, output 3 native tokens, one call. Raw L2

```text
-4
```

[Archive line 17](../../results/s46-development-qwen35.jsonl#L17)
**gemma4** returned exact. Input 89, output 3 native tokens, one call. Raw L2

```text
-4
```

[Archive line 17](../../results/s46-development-gemma4.jsonl#L17)

A pair passes only when both payloads produce the exact expected JSON. Quoted strings, booleans and numeric values keep their JSON types.

## Transfer pair

### Payload 1
Full L1

```json
{"selected":"R9","stock":{"R9":21,"M4":13},"demand":{"R9":9,"M4":10}}
```

Independent expected L2

```json
12
```


#### English L0


```text
Look up the selected lot in both stock and demand. Return stock minus demand as an integer.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 82, output 3 native tokens, one call. Raw L2

```text
12
```

[Archive line 44](../../results/s46-transfer-qwen35.jsonl#L44)
**gemma4** returned wrong. Input 79, output 11 native tokens, one call. Raw L2

```text
{
"R9":12
}
```

[Archive line 44](../../results/s46-transfer-gemma4.jsonl#L44)

#### Named L0


```text
[reconcile]
Local legend: [reconcile] means: Look up the selected lot in both stock and demand. Return stock minus demand as an integer.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 98, output 3 native tokens, one call. Raw L2

```text
12
```

[Archive line 52](../../results/s46-transfer-qwen35.jsonl#L52)
**gemma4** returned exact. Input 95, output 3 native tokens, one call. Raw L2

```text
12
```

[Archive line 52](../../results/s46-transfer-gemma4.jsonl#L52)

#### Ascii L0


```text
[@]
Local legend: [@] means: Look up the selected lot in both stock and demand. Return stock minus demand as an integer.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 92, output 3 native tokens, one call. Raw L2

```text
12
```

[Archive line 27](../../results/s46-transfer-qwen35.jsonl#L27)
**gemma4** returned exact. Input 89, output 3 native tokens, one call. Raw L2

```text
12
```

[Archive line 27](../../results/s46-transfer-gemma4.jsonl#L27)

#### Program L0


```text
stock[selected] - demand[selected]
Local definition of this program: Look up the selected lot in both stock and demand. Return stock minus demand as an integer.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 96, output 3 native tokens, one call. Raw L2

```text
12
```

[Archive line 2](../../results/s46-transfer-qwen35.jsonl#L2)
**gemma4** returned exact. Input 95, output 3 native tokens, one call. Raw L2

```text
12
```

[Archive line 2](../../results/s46-transfer-gemma4.jsonl#L2)

### Payload 2
Full L1

```json
{"selected":"M4","stock":{"R9":21,"M4":13},"demand":{"R9":9,"M4":10}}
```

Independent expected L2

```json
3
```


#### English L0


```text
Look up the selected lot in both stock and demand. Return stock minus demand as an integer.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 82, output 2 native tokens, one call. Raw L2

```text
3
```

[Archive line 64](../../results/s46-transfer-qwen35.jsonl#L64)
**gemma4** returned wrong. Input 79, output 10 native tokens, one call. Raw L2

```text
{
"M4":3
}
```

[Archive line 64](../../results/s46-transfer-gemma4.jsonl#L64)

#### Named L0


```text
[reconcile]
Local legend: [reconcile] means: Look up the selected lot in both stock and demand. Return stock minus demand as an integer.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 98, output 2 native tokens, one call. Raw L2

```text
3
```

[Archive line 29](../../results/s46-transfer-qwen35.jsonl#L29)
**gemma4** returned exact. Input 95, output 2 native tokens, one call. Raw L2

```text
3
```

[Archive line 29](../../results/s46-transfer-gemma4.jsonl#L29)

#### Ascii L0


```text
[@]
Local legend: [@] means: Look up the selected lot in both stock and demand. Return stock minus demand as an integer.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 92, output 2 native tokens, one call. Raw L2

```text
3
```

[Archive line 41](../../results/s46-transfer-qwen35.jsonl#L41)
**gemma4** returned wrong. Input 89, output 3 native tokens, one call. Raw L2

```text
13
```

[Archive line 41](../../results/s46-transfer-gemma4.jsonl#L41)

#### Program L0


```text
stock[selected] - demand[selected]
Local definition of this program: Look up the selected lot in both stock and demand. Return stock minus demand as an integer.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 96, output 2 native tokens, one call. Raw L2

```text
3
```

[Archive line 24](../../results/s46-transfer-qwen35.jsonl#L24)
**gemma4** returned exact. Input 95, output 2 native tokens, one call. Raw L2

```text
3
```

[Archive line 24](../../results/s46-transfer-gemma4.jsonl#L24)

A pair passes only when both payloads produce the exact expected JSON. Quoted strings, booleans and numeric values keep their JSON types.
