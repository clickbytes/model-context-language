# Group records by an explicit goal

Measured S46 examples. All outputs below are raw archived model text.

Each rendering includes its full local definition. The rule and JSON contract are shared.

[Catalogue](README.md) · [Frozen protocol](../../experiments/syntax-showcase-protocol.md)

## Development pair

### Payload 1
Full L1

```json
{"messages":[{"id":"A","text":"The link expired","goal":"invoice"},{"id":"B","text":"Send the receipt","goal":"invoice"},{"id":"C","text":"The link expired","goal":"account"}]}
```

Independent expected L2

```json
[["A","B"],["C"]]
```


#### English L0


```text
Group messages by their explicit goal field. Return groups as arrays of IDs sorted alphabetically inside each group. Sort groups by their first ID. Ignore wording and source order.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 110, output 11 native tokens, one call. Raw L2

```text
[["A","B"]],[["C"]]
```

[Archive line 46](../../results/s46-development-qwen35.jsonl#L46)
**gemma4** returned wrong. Input 106, output 16 native tokens, one call. Raw L2

```text
{"invoice": ["A", "B"], "account": ["C"]}
```

[Archive line 46](../../results/s46-development-gemma4.jsonl#L46)

#### Named L0


```text
[topics]
Local legend: [topics] means: Group messages by their explicit goal field. Return groups as arrays of IDs sorted alphabetically inside each group. Sort groups by their first ID. Ignore wording and source order.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 122, output 11 native tokens, one call. Raw L2

```text
[["A","B"]],[["C"]]
```

[Archive line 60](../../results/s46-development-qwen35.jsonl#L60)
**gemma4** returned wrong. Input 118, output 16 native tokens, one call. Raw L2

```text
{"account": ["C"], "invoice": ["A", "B"]}
```

[Archive line 60](../../results/s46-development-gemma4.jsonl#L60)

#### Ascii L0


```text
[@]
Local legend: [@] means: Group messages by their explicit goal field. Return groups as arrays of IDs sorted alphabetically inside each group. Sort groups by their first ID. Ignore wording and source order.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 120, output 9 native tokens, one call. Raw L2

```text
[["A","B"],["C"]]
```

[Archive line 48](../../results/s46-development-qwen35.jsonl#L48)
**gemma4** returned wrong. Input 116, output 16 native tokens, one call. Raw L2

```text
{"account": ["C"], "invoice": ["A", "B"]}
```

[Archive line 48](../../results/s46-development-gemma4.jsonl#L48)

#### Program L0


```text
discover(messages, goals)
Local definition of this program: Group messages by their explicit goal field. Return groups as arrays of IDs sorted alphabetically inside each group. Sort groups by their first ID. Ignore wording and source order.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 122, output 11 native tokens, one call. Raw L2

```text
[["A", "B"], ["C"]]
```

[Archive line 9](../../results/s46-development-qwen35.jsonl#L9)
**gemma4** returned wrong. Input 119, output 31 native tokens, one call. Raw L2

```text
[
  [
    "A",
    "C"
  ],
  [
    "B"
  ]
]
```

[Archive line 9](../../results/s46-development-gemma4.jsonl#L9)

### Payload 2
Full L1

```json
{"messages":[{"id":"A","text":"The link expired","goal":"invoice"},{"id":"B","text":"Send the receipt","goal":"account"},{"id":"C","text":"The link expired","goal":"account"}]}
```

Independent expected L2

```json
[["A"],["B","C"]]
```


#### English L0


```text
Group messages by their explicit goal field. Return groups as arrays of IDs sorted alphabetically inside each group. Sort groups by their first ID. Ignore wording and source order.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 110, output 12 native tokens, one call. Raw L2

```text
[["A"]], [["B", "C"]]
```

[Archive line 23](../../results/s46-development-qwen35.jsonl#L23)
**gemma4** returned wrong. Input 106, output 16 native tokens, one call. Raw L2

```text
{"account": ["B", "C"], "invoice": ["A"]}
```

[Archive line 23](../../results/s46-development-gemma4.jsonl#L23)

#### Named L0


```text
[topics]
Local legend: [topics] means: Group messages by their explicit goal field. Return groups as arrays of IDs sorted alphabetically inside each group. Sort groups by their first ID. Ignore wording and source order.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 122, output 11 native tokens, one call. Raw L2

```text
[["A"]],[["B","C"]]
```

[Archive line 8](../../results/s46-development-qwen35.jsonl#L8)
**gemma4** returned wrong. Input 118, output 16 native tokens, one call. Raw L2

```text
{"account": ["B", "C"], "invoice": ["A"]}
```

[Archive line 8](../../results/s46-development-gemma4.jsonl#L8)

#### Ascii L0


```text
[@]
Local legend: [@] means: Group messages by their explicit goal field. Return groups as arrays of IDs sorted alphabetically inside each group. Sort groups by their first ID. Ignore wording and source order.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 120, output 9 native tokens, one call. Raw L2

```text
[["A"],["B","C"]]
```

[Archive line 20](../../results/s46-development-qwen35.jsonl#L20)
**gemma4** returned wrong. Input 116, output 16 native tokens, one call. Raw L2

```text
{"account": ["B", "C"], "invoice": ["A"]}
```

[Archive line 20](../../results/s46-development-gemma4.jsonl#L20)

#### Program L0


```text
discover(messages, goals)
Local definition of this program: Group messages by their explicit goal field. Return groups as arrays of IDs sorted alphabetically inside each group. Sort groups by their first ID. Ignore wording and source order.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 122, output 20 native tokens, one call. Raw L2

```text
[["A", "invoice"], ["B", "account"], ["C", "account"]]
```

[Archive line 3](../../results/s46-development-qwen35.jsonl#L3)
**gemma4** returned wrong. Input 119, output 31 native tokens, one call. Raw L2

```text
[
  [
    "A",
    "C"
  ],
  [
    "B"
  ]
]
```

[Archive line 3](../../results/s46-development-gemma4.jsonl#L3)

A pair passes only when both payloads produce the exact expected JSON. Quoted strings, booleans and numeric values keep their JSON types.

## Transfer pair

### Payload 1
Full L1

```json
{"messages":[{"id":"R9","text":"The link expired","goal":"invoice"},{"id":"M4","text":"Send the receipt","goal":"invoice"},{"id":"V2","text":"The link expired","goal":"account"}]}
```

Independent expected L2

```json
[["M4","R9"],["V2"]]
```


#### English L0


```text
Group messages by their explicit goal field. Return groups as arrays of IDs sorted alphabetically inside each group. Sort groups by their first ID. Ignore wording and source order.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 113, output 16 native tokens, one call. Raw L2

```text
[["R9"]], [["M4"]], [["V2"]]
```

[Archive line 46](../../results/s46-transfer-qwen35.jsonl#L46)
**gemma4** returned wrong. Input 109, output 19 native tokens, one call. Raw L2

```text
{"invoice": ["M4", "R9"], "account": ["V2"]}
```

[Archive line 46](../../results/s46-transfer-gemma4.jsonl#L46)

#### Named L0


```text
[topics]
Local legend: [topics] means: Group messages by their explicit goal field. Return groups as arrays of IDs sorted alphabetically inside each group. Sort groups by their first ID. Ignore wording and source order.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 125, output 14 native tokens, one call. Raw L2

```text
[["R9","M4"]],[["V2"]]
```

[Archive line 59](../../results/s46-transfer-qwen35.jsonl#L59)
**gemma4** returned wrong. Input 121, output 19 native tokens, one call. Raw L2

```text
{"invoice": ["M4", "R9"], "account": ["V2"]}
```

[Archive line 59](../../results/s46-transfer-gemma4.jsonl#L59)

#### Ascii L0


```text
[@]
Local legend: [@] means: Group messages by their explicit goal field. Return groups as arrays of IDs sorted alphabetically inside each group. Sort groups by their first ID. Ignore wording and source order.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 123, output 14 native tokens, one call. Raw L2

```text
[["R9","M4"]],[["V2"]]
```

[Archive line 53](../../results/s46-transfer-qwen35.jsonl#L53)
**gemma4** returned wrong. Input 119, output 19 native tokens, one call. Raw L2

```text
{"invoice": ["M4", "R9"], "account": ["V2"]}
```

[Archive line 53](../../results/s46-transfer-gemma4.jsonl#L53)

#### Program L0


```text
discover(messages, goals)
Local definition of this program: Group messages by their explicit goal field. Return groups as arrays of IDs sorted alphabetically inside each group. Sort groups by their first ID. Ignore wording and source order.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 125, output 18 native tokens, one call. Raw L2

```text
[["R9", "M4"], ["R9", "V2"]]
```

[Archive line 36](../../results/s46-transfer-qwen35.jsonl#L36)
**gemma4** returned wrong. Input 122, output 40 native tokens, one call. Raw L2

```text
[
  [
    "M4"
  ],
  [
    "R9"
  ],
  [
    "V2"
  ]
]
```

[Archive line 36](../../results/s46-transfer-gemma4.jsonl#L36)

### Payload 2
Full L1

```json
{"messages":[{"id":"R9","text":"The link expired","goal":"invoice"},{"id":"M4","text":"Send the receipt","goal":"account"},{"id":"V2","text":"The link expired","goal":"account"}]}
```

Independent expected L2

```json
[["M4","V2"],["R9"]]
```


#### English L0


```text
Group messages by their explicit goal field. Return groups as arrays of IDs sorted alphabetically inside each group. Sort groups by their first ID. Ignore wording and source order.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 113, output 15 native tokens, one call. Raw L2

```text
[["R9"]], [["M4", "V2"]]
```

[Archive line 3](../../results/s46-transfer-qwen35.jsonl#L3)
**gemma4** returned wrong. Input 109, output 19 native tokens, one call. Raw L2

```text
{"account": ["M4", "V2"], "invoice": ["R9"]}
```

[Archive line 3](../../results/s46-transfer-gemma4.jsonl#L3)

#### Named L0


```text
[topics]
Local legend: [topics] means: Group messages by their explicit goal field. Return groups as arrays of IDs sorted alphabetically inside each group. Sort groups by their first ID. Ignore wording and source order.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 125, output 15 native tokens, one call. Raw L2

```text
[["R9"]], [["M4", "V2"]]
```

[Archive line 5](../../results/s46-transfer-qwen35.jsonl#L5)
**gemma4** returned wrong. Input 121, output 19 native tokens, one call. Raw L2

```text
{"account": ["M4", "V2"], "invoice": ["R9"]}
```

[Archive line 5](../../results/s46-transfer-gemma4.jsonl#L5)

#### Ascii L0


```text
[@]
Local legend: [@] means: Group messages by their explicit goal field. Return groups as arrays of IDs sorted alphabetically inside each group. Sort groups by their first ID. Ignore wording and source order.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 123, output 15 native tokens, one call. Raw L2

```text
[["R9"]], [["M4", "V2"]]
```

[Archive line 47](../../results/s46-transfer-qwen35.jsonl#L47)
**gemma4** returned wrong. Input 119, output 19 native tokens, one call. Raw L2

```text
{"account": ["M4", "V2"], "invoice": ["R9"]}
```

[Archive line 47](../../results/s46-transfer-gemma4.jsonl#L47)

#### Program L0


```text
discover(messages, goals)
Local definition of this program: Group messages by their explicit goal field. Return groups as arrays of IDs sorted alphabetically inside each group. Sort groups by their first ID. Ignore wording and source order.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 125, output 14 native tokens, one call. Raw L2

```text
[["R9"], ["M4", "V2"]]
```

[Archive line 54](../../results/s46-transfer-qwen35.jsonl#L54)
**gemma4** returned wrong. Input 122, output 40 native tokens, one call. Raw L2

```text
[
  [
    "R9"
  ],
  [
    "M4"
  ],
  [
    "V2"
  ]
]
```

[Archive line 54](../../results/s46-transfer-gemma4.jsonl#L54)

A pair passes only when both payloads produce the exact expected JSON. Quoted strings, booleans and numeric values keep their JSON types.
