# Verify a claim against the selected source

Measured S46 examples. All outputs below are raw archived model text.

Each rendering includes its full local definition. The rule and JSON contract are shared.

[Catalogue](README.md) · [Frozen protocol](../../experiments/syntax-showcase-protocol.md)

## Development pair

### Payload 1
Full L1

```json
{"selected":"A","sources":{"A":{"failed":1},"B":{"failed":0}}}
```

Independent expected L2

```json
false
```


#### English L0


```text
Read the source named selected. Return true when its failed count is zero, otherwise false.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 67, output 2 native tokens, one call. Raw L2

```text
false
```

[Archive line 55](../../results/s46-development-qwen35.jsonl#L55)
**gemma4** returned wrong. Input 64, output 6 native tokens, one call. Raw L2

```text
{"result":false}
```

[Archive line 55](../../results/s46-development-gemma4.jsonl#L55)

#### Named L0


```text
[verify]
Local legend: [verify] means: Read the source named selected. Return true when its failed count is zero, otherwise false.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 79, output 2 native tokens, one call. Raw L2

```text
false
```

[Archive line 41](../../results/s46-development-qwen35.jsonl#L41)
**gemma4** returned wrong. Input 76, output 6 native tokens, one call. Raw L2

```text
{"result":false}
```

[Archive line 41](../../results/s46-development-gemma4.jsonl#L41)

#### Ascii L0


```text
[@]
Local legend: [@] means: Read the source named selected. Return true when its failed count is zero, otherwise false.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 77, output 2 native tokens, one call. Raw L2

```text
false
```

[Archive line 18](../../results/s46-development-qwen35.jsonl#L18)
**gemma4** returned wrong. Input 74, output 6 native tokens, one call. Raw L2

```text
{"result":false}
```

[Archive line 18](../../results/s46-development-gemma4.jsonl#L18)

#### Program L0


```text
VERIFY selected
Local definition of this program: Read the source named selected. Return true when its failed count is zero, otherwise false.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 76, output 2 native tokens, one call. Raw L2

```text
false
```

[Archive line 50](../../results/s46-development-qwen35.jsonl#L50)
**gemma4** returned wrong. Input 74, output 6 native tokens, one call. Raw L2

```text
{"result":false}
```

[Archive line 50](../../results/s46-development-gemma4.jsonl#L50)

### Payload 2
Full L1

```json
{"selected":"B","sources":{"A":{"failed":1},"B":{"failed":0}}}
```

Independent expected L2

```json
true
```


#### English L0


```text
Read the source named selected. Return true when its failed count is zero, otherwise false.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 67, output 2 native tokens, one call. Raw L2

```text
true
```

[Archive line 26](../../results/s46-development-qwen35.jsonl#L26)
**gemma4** returned wrong. Input 64, output 6 native tokens, one call. Raw L2

```text
{"result": false}
```

[Archive line 26](../../results/s46-development-gemma4.jsonl#L26)

#### Named L0


```text
[verify]
Local legend: [verify] means: Read the source named selected. Return true when its failed count is zero, otherwise false.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 79, output 2 native tokens, one call. Raw L2

```text
true
```

[Archive line 62](../../results/s46-development-qwen35.jsonl#L62)
**gemma4** returned wrong. Input 76, output 6 native tokens, one call. Raw L2

```text
{"result":true}
```

[Archive line 62](../../results/s46-development-gemma4.jsonl#L62)

#### Ascii L0


```text
[@]
Local legend: [@] means: Read the source named selected. Return true when its failed count is zero, otherwise false.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 77, output 2 native tokens, one call. Raw L2

```text
true
```

[Archive line 32](../../results/s46-development-qwen35.jsonl#L32)
**gemma4** returned wrong. Input 74, output 6 native tokens, one call. Raw L2

```text
{"result": true}
```

[Archive line 32](../../results/s46-development-gemma4.jsonl#L32)

#### Program L0


```text
VERIFY selected
Local definition of this program: Read the source named selected. Return true when its failed count is zero, otherwise false.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 76, output 2 native tokens, one call. Raw L2

```text
true
```

[Archive line 15](../../results/s46-development-qwen35.jsonl#L15)
**gemma4** returned wrong. Input 74, output 6 native tokens, one call. Raw L2

```text
{"result":false}
```

[Archive line 15](../../results/s46-development-gemma4.jsonl#L15)

A pair passes only when both payloads produce the exact expected JSON. Quoted strings, booleans and numeric values keep their JSON types.

## Transfer pair

### Payload 1
Full L1

```json
{"selected":"R9","sources":{"R9":{"failed":8},"M4":{"failed":0}}}
```

Independent expected L2

```json
false
```


#### English L0


```text
Read the source named selected. Return true when its failed count is zero, otherwise false.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 70, output 2 native tokens, one call. Raw L2

```text
false
```

[Archive line 25](../../results/s46-transfer-qwen35.jsonl#L25)
**gemma4** returned wrong. Input 67, output 6 native tokens, one call. Raw L2

```text
{"result": false}
```

[Archive line 25](../../results/s46-transfer-gemma4.jsonl#L25)

#### Named L0


```text
[verify]
Local legend: [verify] means: Read the source named selected. Return true when its failed count is zero, otherwise false.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 82, output 2 native tokens, one call. Raw L2

```text
false
```

[Archive line 31](../../results/s46-transfer-qwen35.jsonl#L31)
**gemma4** returned wrong. Input 79, output 6 native tokens, one call. Raw L2

```text
{"result":false}
```

[Archive line 31](../../results/s46-transfer-gemma4.jsonl#L31)

#### Ascii L0


```text
[@]
Local legend: [@] means: Read the source named selected. Return true when its failed count is zero, otherwise false.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 80, output 2 native tokens, one call. Raw L2

```text
false
```

[Archive line 63](../../results/s46-transfer-qwen35.jsonl#L63)
**gemma4** returned wrong. Input 77, output 6 native tokens, one call. Raw L2

```text
{"result": false}
```

[Archive line 63](../../results/s46-transfer-gemma4.jsonl#L63)

#### Program L0


```text
VERIFY selected
Local definition of this program: Read the source named selected. Return true when its failed count is zero, otherwise false.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 79, output 2 native tokens, one call. Raw L2

```text
false
```

[Archive line 42](../../results/s46-transfer-qwen35.jsonl#L42)
**gemma4** returned wrong. Input 77, output 6 native tokens, one call. Raw L2

```text
{"result":false}
```

[Archive line 42](../../results/s46-transfer-gemma4.jsonl#L42)

### Payload 2
Full L1

```json
{"selected":"M4","sources":{"R9":{"failed":8},"M4":{"failed":0}}}
```

Independent expected L2

```json
true
```


#### English L0


```text
Read the source named selected. Return true when its failed count is zero, otherwise false.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 70, output 2 native tokens, one call. Raw L2

```text
true
```

[Archive line 9](../../results/s46-transfer-qwen35.jsonl#L9)
**gemma4** returned wrong. Input 67, output 6 native tokens, one call. Raw L2

```text
{"result": false}
```

[Archive line 9](../../results/s46-transfer-gemma4.jsonl#L9)

#### Named L0


```text
[verify]
Local legend: [verify] means: Read the source named selected. Return true when its failed count is zero, otherwise false.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 82, output 2 native tokens, one call. Raw L2

```text
true
```

[Archive line 33](../../results/s46-transfer-qwen35.jsonl#L33)
**gemma4** returned wrong. Input 79, output 6 native tokens, one call. Raw L2

```text
{"result":true}
```

[Archive line 33](../../results/s46-transfer-gemma4.jsonl#L33)

#### Ascii L0


```text
[@]
Local legend: [@] means: Read the source named selected. Return true when its failed count is zero, otherwise false.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 80, output 2 native tokens, one call. Raw L2

```text
true
```

[Archive line 22](../../results/s46-transfer-qwen35.jsonl#L22)
**gemma4** returned wrong. Input 77, output 6 native tokens, one call. Raw L2

```text
{"result": true}
```

[Archive line 22](../../results/s46-transfer-gemma4.jsonl#L22)

#### Program L0


```text
VERIFY selected
Local definition of this program: Read the source named selected. Return true when its failed count is zero, otherwise false.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 79, output 2 native tokens, one call. Raw L2

```text
true
```

[Archive line 60](../../results/s46-transfer-qwen35.jsonl#L60)
**gemma4** returned wrong. Input 77, output 6 native tokens, one call. Raw L2

```text
{"result": false}
```

[Archive line 60](../../results/s46-transfer-gemma4.jsonl#L60)

A pair passes only when both payloads produce the exact expected JSON. Quoted strings, booleans and numeric values keep their JSON types.
