# Select an eligible offer

Measured S46 examples. All outputs below are raw archived model text.

Each rendering includes its full local definition. The rule and JSON contract are shared.

[Catalogue](README.md) · [Frozen protocol](../../experiments/syntax-showcase-protocol.md)

## Development pair

### Payload 1
Full L1

```json
{"offers":[{"id":"A","eligible":false,"price":1},{"id":"B","eligible":true,"price":3},{"id":"C","eligible":true,"price":4}]}
```

Independent expected L2

```json
"B"
```


#### English L0


```text
Among eligible offers choose the lowest price, breaking ties by alphabetically smallest ID. Return its ID or null.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 92, output 3 native tokens, one call. Raw L2

```text
"B"
```

[Archive line 30](../../results/s46-development-qwen35.jsonl#L30)
**gemma4** returned wrong. Input 87, output 6 native tokens, one call. Raw L2

```text
{"id":"B"}
```

[Archive line 30](../../results/s46-development-gemma4.jsonl#L30)

#### Named L0


```text
[select]
Local legend: [select] means: Among eligible offers choose the lowest price, breaking ties by alphabetically smallest ID. Return its ID or null.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 104, output 2 native tokens, one call. Raw L2

```text
B
```

[Archive line 52](../../results/s46-development-qwen35.jsonl#L52)
**gemma4** returned wrong. Input 99, output 6 native tokens, one call. Raw L2

```text
{"id":"B"}
```

[Archive line 52](../../results/s46-development-gemma4.jsonl#L52)

#### Ascii L0


```text
[@]
Local legend: [@] means: Among eligible offers choose the lowest price, breaking ties by alphabetically smallest ID. Return its ID or null.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 102, output 2 native tokens, one call. Raw L2

```text
null
```

[Archive line 31](../../results/s46-development-qwen35.jsonl#L31)
**gemma4** returned wrong. Input 97, output 6 native tokens, one call. Raw L2

```text
{"id":"B"}
```

[Archive line 31](../../results/s46-development-gemma4.jsonl#L31)

#### Program L0


```text
WHERE eligible | SORT(price,id) | FIRST id
Local definition of this program: Among eligible offers choose the lowest price, breaking ties by alphabetically smallest ID. Return its ID or null.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 109, output 2 native tokens, one call. Raw L2

```text
B
```

[Archive line 45](../../results/s46-development-qwen35.jsonl#L45)
**gemma4** returned wrong. Input 106, output 6 native tokens, one call. Raw L2

```text
{"id":"B"}
```

[Archive line 45](../../results/s46-development-gemma4.jsonl#L45)

### Payload 2
Full L1

```json
{"offers":[{"id":"A","eligible":true,"price":1},{"id":"B","eligible":true,"price":3},{"id":"C","eligible":true,"price":4}]}
```

Independent expected L2

```json
"A"
```


#### English L0


```text
Among eligible offers choose the lowest price, breaking ties by alphabetically smallest ID. Return its ID or null.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 92, output 3 native tokens, one call. Raw L2

```text
"A"
```

[Archive line 63](../../results/s46-development-qwen35.jsonl#L63)
**gemma4** returned wrong. Input 87, output 6 native tokens, one call. Raw L2

```text
{"id":"A"}
```

[Archive line 63](../../results/s46-development-gemma4.jsonl#L63)

#### Named L0


```text
[select]
Local legend: [select] means: Among eligible offers choose the lowest price, breaking ties by alphabetically smallest ID. Return its ID or null.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 104, output 2 native tokens, one call. Raw L2

```text
A
```

[Archive line 58](../../results/s46-development-qwen35.jsonl#L58)
**gemma4** returned exact. Input 99, output 4 native tokens, one call. Raw L2

```text
"A"
```

[Archive line 58](../../results/s46-development-gemma4.jsonl#L58)

#### Ascii L0


```text
[@]
Local legend: [@] means: Among eligible offers choose the lowest price, breaking ties by alphabetically smallest ID. Return its ID or null.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 102, output 2 native tokens, one call. Raw L2

```text
A
```

[Archive line 29](../../results/s46-development-qwen35.jsonl#L29)
**gemma4** returned wrong. Input 97, output 6 native tokens, one call. Raw L2

```text
{"id":"A"}
```

[Archive line 29](../../results/s46-development-gemma4.jsonl#L29)

#### Program L0


```text
WHERE eligible | SORT(price,id) | FIRST id
Local definition of this program: Among eligible offers choose the lowest price, breaking ties by alphabetically smallest ID. Return its ID or null.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 109, output 3 native tokens, one call. Raw L2

```text
"A"
```

[Archive line 44](../../results/s46-development-qwen35.jsonl#L44)
**gemma4** returned wrong. Input 106, output 6 native tokens, one call. Raw L2

```text
{"id":"A"}
```

[Archive line 44](../../results/s46-development-gemma4.jsonl#L44)

A pair passes only when both payloads produce the exact expected JSON. Quoted strings, booleans and numeric values keep their JSON types.

## Transfer pair

### Payload 1
Full L1

```json
{"offers":[{"id":"R9","eligible":false,"price":8},{"id":"M4","eligible":true,"price":10},{"id":"V2","eligible":true,"price":11}]}
```

Independent expected L2

```json
"M4"
```


#### English L0


```text
Among eligible offers choose the lowest price, breaking ties by alphabetically smallest ID. Return its ID or null.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 97, output 3 native tokens, one call. Raw L2

```text
M4
```

[Archive line 39](../../results/s46-transfer-qwen35.jsonl#L39)
**gemma4** returned wrong. Input 92, output 7 native tokens, one call. Raw L2

```text
{"id":"M4"}
```

[Archive line 39](../../results/s46-transfer-gemma4.jsonl#L39)

#### Named L0


```text
[select]
Local legend: [select] means: Among eligible offers choose the lowest price, breaking ties by alphabetically smallest ID. Return its ID or null.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 109, output 3 native tokens, one call. Raw L2

```text
M4
```

[Archive line 56](../../results/s46-transfer-qwen35.jsonl#L56)
**gemma4** returned format. Input 104, output 3 native tokens, one call. Raw L2

```text
M4
```

[Archive line 56](../../results/s46-transfer-gemma4.jsonl#L56)

#### Ascii L0


```text
[@]
Local legend: [@] means: Among eligible offers choose the lowest price, breaking ties by alphabetically smallest ID. Return its ID or null.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 107, output 2 native tokens, one call. Raw L2

```text
null
```

[Archive line 43](../../results/s46-transfer-qwen35.jsonl#L43)
**gemma4** returned wrong. Input 102, output 7 native tokens, one call. Raw L2

```text
{"id":"M4"}
```

[Archive line 43](../../results/s46-transfer-gemma4.jsonl#L43)

#### Program L0


```text
WHERE eligible | SORT(price,id) | FIRST id
Local definition of this program: Among eligible offers choose the lowest price, breaking ties by alphabetically smallest ID. Return its ID or null.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 114, output 3 native tokens, one call. Raw L2

```text
M4
```

[Archive line 38](../../results/s46-transfer-qwen35.jsonl#L38)
**gemma4** returned wrong. Input 111, output 7 native tokens, one call. Raw L2

```text
{"id":"M4"}
```

[Archive line 38](../../results/s46-transfer-gemma4.jsonl#L38)

### Payload 2
Full L1

```json
{"offers":[{"id":"R9","eligible":true,"price":8},{"id":"M4","eligible":true,"price":10},{"id":"V2","eligible":true,"price":11}]}
```

Independent expected L2

```json
"R9"
```


#### English L0


```text
Among eligible offers choose the lowest price, breaking ties by alphabetically smallest ID. Return its ID or null.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 97, output 5 native tokens, one call. Raw L2

```text
"R9"
```

[Archive line 8](../../results/s46-transfer-qwen35.jsonl#L8)
**gemma4** returned wrong. Input 92, output 7 native tokens, one call. Raw L2

```text
{"id":"R9"}
```

[Archive line 8](../../results/s46-transfer-gemma4.jsonl#L8)

#### Named L0


```text
[select]
Local legend: [select] means: Among eligible offers choose the lowest price, breaking ties by alphabetically smallest ID. Return its ID or null.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 109, output 3 native tokens, one call. Raw L2

```text
R9
```

[Archive line 1](../../results/s46-transfer-qwen35.jsonl#L1)
**gemma4** returned exact. Input 104, output 5 native tokens, one call. Raw L2

```text
"R9"
```

[Archive line 1](../../results/s46-transfer-gemma4.jsonl#L1)

#### Ascii L0


```text
[@]
Local legend: [@] means: Among eligible offers choose the lowest price, breaking ties by alphabetically smallest ID. Return its ID or null.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 107, output 3 native tokens, one call. Raw L2

```text
R9
```

[Archive line 61](../../results/s46-transfer-qwen35.jsonl#L61)
**gemma4** returned wrong. Input 102, output 7 native tokens, one call. Raw L2

```text
{"id":"R9"}
```

[Archive line 61](../../results/s46-transfer-gemma4.jsonl#L61)

#### Program L0


```text
WHERE eligible | SORT(price,id) | FIRST id
Local definition of this program: Among eligible offers choose the lowest price, breaking ties by alphabetically smallest ID. Return its ID or null.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 114, output 3 native tokens, one call. Raw L2

```text
R9
```

[Archive line 10](../../results/s46-transfer-qwen35.jsonl#L10)
**gemma4** returned wrong. Input 111, output 7 native tokens, one call. Raw L2

```text
{"id":"R9"}
```

[Archive line 10](../../results/s46-transfer-gemma4.jsonl#L10)

A pair passes only when both payloads produce the exact expected JSON. Quoted strings, booleans and numeric values keep their JSON types.
