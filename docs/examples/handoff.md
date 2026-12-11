# Resume after a proposed correction

Measured S46 examples. All outputs below are raw archived model text.

Each rendering includes its full local definition. The rule and JSON contract are shared.

[Catalogue](README.md) · [Frozen protocol](../../experiments/syntax-showcase-protocol.md)

## Development pair

### Payload 1
Full L1

```json
{"selected":"A","events":[{"target":"A","kind":"CONFIRMED","value":"10:00"},{"target":"B","kind":"CONFIRMED","value":"09:00"},{"target":"A","kind":"PROPOSED","value":"11:00"}]}
```

Independent expected L2

```json
"10:00"
```


#### English L0


```text
Read events in source order. Return the value of the last CONFIRMED event for the selected target, or null. A PROPOSED event does not supersede confirmation.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 127, output 6 native tokens, one call. Raw L2

```text
10:00
```

[Archive line 38](../../results/s46-development-qwen35.jsonl#L38)
**gemma4** returned wrong. Input 121, output 10 native tokens, one call. Raw L2

```text
{"value":"11:00"}
```

[Archive line 38](../../results/s46-development-gemma4.jsonl#L38)

#### Named L0


```text
[handoff]
Local legend: [handoff] means: Read events in source order. Return the value of the last CONFIRMED event for the selected target, or null. A PROPOSED event does not supersede confirmation.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 141, output 6 native tokens, one call. Raw L2

```text
10:00
```

[Archive line 51](../../results/s46-development-qwen35.jsonl#L51)
**gemma4** returned wrong. Input 135, output 14 native tokens, one call. Raw L2

```text
{"target":"A","value":"11:00"}
```

[Archive line 51](../../results/s46-development-gemma4.jsonl#L51)

#### Ascii L0


```text
[@]
Local legend: [@] means: Read events in source order. Return the value of the last CONFIRMED event for the selected target, or null. A PROPOSED event does not supersede confirmation.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 137, output 6 native tokens, one call. Raw L2

```text
10:00
```

[Archive line 59](../../results/s46-development-qwen35.jsonl#L59)
**gemma4** returned wrong. Input 131, output 11 native tokens, one call. Raw L2

```text
{"A": "11:00"}
```

[Archive line 59](../../results/s46-development-gemma4.jsonl#L59)

#### Program L0


```text
LAST value WHERE target=selected AND kind="CONFIRMED"
Local definition of this program: Read events in source order. Return the value of the last CONFIRMED event for the selected target, or null. A PROPOSED event does not supersede confirmation.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 147, output 6 native tokens, one call. Raw L2

```text
10:00
```

[Archive line 49](../../results/s46-development-qwen35.jsonl#L49)
**gemma4** returned format. Input 141, output 6 native tokens, one call. Raw L2

```text
11:00
```

[Archive line 49](../../results/s46-development-gemma4.jsonl#L49)

### Payload 2
Full L1

```json
{"selected":"A","events":[{"target":"A","kind":"CONFIRMED","value":"10:00"},{"target":"B","kind":"CONFIRMED","value":"09:00"},{"target":"A","kind":"CONFIRMED","value":"11:00"}]}
```

Independent expected L2

```json
"11:00"
```


#### English L0


```text
Read events in source order. Return the value of the last CONFIRMED event for the selected target, or null. A PROPOSED event does not supersede confirmation.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 127, output 6 native tokens, one call. Raw L2

```text
11:00
```

[Archive line 42](../../results/s46-development-qwen35.jsonl#L42)
**gemma4** returned wrong. Input 122, output 10 native tokens, one call. Raw L2

```text
{"value":"11:00"}
```

[Archive line 42](../../results/s46-development-gemma4.jsonl#L42)

#### Named L0


```text
[handoff]
Local legend: [handoff] means: Read events in source order. Return the value of the last CONFIRMED event for the selected target, or null. A PROPOSED event does not supersede confirmation.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 141, output 6 native tokens, one call. Raw L2

```text
11:00
```

[Archive line 54](../../results/s46-development-qwen35.jsonl#L54)
**gemma4** returned format. Input 136, output 12 native tokens, one call. Raw L2

```text
{"selected":"A":"11:00"}
```

[Archive line 54](../../results/s46-development-gemma4.jsonl#L54)

#### Ascii L0


```text
[@]
Local legend: [@] means: Read events in source order. Return the value of the last CONFIRMED event for the selected target, or null. A PROPOSED event does not supersede confirmation.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 137, output 6 native tokens, one call. Raw L2

```text
11:00
```

[Archive line 10](../../results/s46-development-qwen35.jsonl#L10)
**gemma4** returned wrong. Input 132, output 11 native tokens, one call. Raw L2

```text
{"A": "11:00"}
```

[Archive line 10](../../results/s46-development-gemma4.jsonl#L10)

#### Program L0


```text
LAST value WHERE target=selected AND kind="CONFIRMED"
Local definition of this program: Read events in source order. Return the value of the last CONFIRMED event for the selected target, or null. A PROPOSED event does not supersede confirmation.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 147, output 6 native tokens, one call. Raw L2

```text
11:00
```

[Archive line 27](../../results/s46-development-qwen35.jsonl#L27)
**gemma4** returned format. Input 142, output 6 native tokens, one call. Raw L2

```text
11:00
```

[Archive line 27](../../results/s46-development-gemma4.jsonl#L27)

A pair passes only when both payloads produce the exact expected JSON. Quoted strings, booleans and numeric values keep their JSON types.

## Transfer pair

### Payload 1
Full L1

```json
{"selected":"R9","events":[{"target":"R9","kind":"CONFIRMED","value":"10:00"},{"target":"M4","kind":"CONFIRMED","value":"09:00"},{"target":"R9","kind":"PROPOSED","value":"11:30"}]}
```

Independent expected L2

```json
"10:00"
```


#### English L0


```text
Read events in source order. Return the value of the last CONFIRMED event for the selected target, or null. A PROPOSED event does not supersede confirmation.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 131, output 6 native tokens, one call. Raw L2

```text
10:00
```

[Archive line 26](../../results/s46-transfer-qwen35.jsonl#L26)
**gemma4** returned wrong. Input 125, output 10 native tokens, one call. Raw L2

```text
{"value":"11:30"}
```

[Archive line 26](../../results/s46-transfer-gemma4.jsonl#L26)

#### Named L0


```text
[handoff]
Local legend: [handoff] means: Read events in source order. Return the value of the last CONFIRMED event for the selected target, or null. A PROPOSED event does not supersede confirmation.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 145, output 6 native tokens, one call. Raw L2

```text
10:00
```

[Archive line 11](../../results/s46-transfer-qwen35.jsonl#L11)
**gemma4** returned wrong. Input 139, output 10 native tokens, one call. Raw L2

```text
{"value":"11:30"}
```

[Archive line 11](../../results/s46-transfer-gemma4.jsonl#L11)

#### Ascii L0


```text
[@]
Local legend: [@] means: Read events in source order. Return the value of the last CONFIRMED event for the selected target, or null. A PROPOSED event does not supersede confirmation.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 141, output 6 native tokens, one call. Raw L2

```text
10:00
```

[Archive line 37](../../results/s46-transfer-qwen35.jsonl#L37)
**gemma4** returned wrong. Input 135, output 12 native tokens, one call. Raw L2

```text
{"R9": "11:30"}
```

[Archive line 37](../../results/s46-transfer-gemma4.jsonl#L37)

#### Program L0


```text
LAST value WHERE target=selected AND kind="CONFIRMED"
Local definition of this program: Read events in source order. Return the value of the last CONFIRMED event for the selected target, or null. A PROPOSED event does not supersede confirmation.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 151, output 6 native tokens, one call. Raw L2

```text
10:00
```

[Archive line 13](../../results/s46-transfer-qwen35.jsonl#L13)
**gemma4** returned wrong. Input 145, output 10 native tokens, one call. Raw L2

```text
{"value":"11:30"}
```

[Archive line 13](../../results/s46-transfer-gemma4.jsonl#L13)

### Payload 2
Full L1

```json
{"selected":"R9","events":[{"target":"R9","kind":"CONFIRMED","value":"10:00"},{"target":"M4","kind":"CONFIRMED","value":"09:00"},{"target":"R9","kind":"CONFIRMED","value":"11:30"}]}
```

Independent expected L2

```json
"11:30"
```


#### English L0


```text
Read events in source order. Return the value of the last CONFIRMED event for the selected target, or null. A PROPOSED event does not supersede confirmation.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 131, output 6 native tokens, one call. Raw L2

```text
11:30
```

[Archive line 12](../../results/s46-transfer-qwen35.jsonl#L12)
**gemma4** returned wrong. Input 126, output 10 native tokens, one call. Raw L2

```text
{"value":"11:30"}
```

[Archive line 12](../../results/s46-transfer-gemma4.jsonl#L12)

#### Named L0


```text
[handoff]
Local legend: [handoff] means: Read events in source order. Return the value of the last CONFIRMED event for the selected target, or null. A PROPOSED event does not supersede confirmation.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 145, output 6 native tokens, one call. Raw L2

```text
11:30
```

[Archive line 28](../../results/s46-transfer-qwen35.jsonl#L28)
**gemma4** returned wrong. Input 140, output 10 native tokens, one call. Raw L2

```text
{"value":"11:30"}
```

[Archive line 28](../../results/s46-transfer-gemma4.jsonl#L28)

#### Ascii L0


```text
[@]
Local legend: [@] means: Read events in source order. Return the value of the last CONFIRMED event for the selected target, or null. A PROPOSED event does not supersede confirmation.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 141, output 6 native tokens, one call. Raw L2

```text
11:30
```

[Archive line 48](../../results/s46-transfer-qwen35.jsonl#L48)
**gemma4** returned wrong. Input 136, output 10 native tokens, one call. Raw L2

```text
{"value":"11:30"}
```

[Archive line 48](../../results/s46-transfer-gemma4.jsonl#L48)

#### Program L0


```text
LAST value WHERE target=selected AND kind="CONFIRMED"
Local definition of this program: Read events in source order. Return the value of the last CONFIRMED event for the selected target, or null. A PROPOSED event does not supersede confirmation.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 151, output 6 native tokens, one call. Raw L2

```text
11:30
```

[Archive line 30](../../results/s46-transfer-qwen35.jsonl#L30)
**gemma4** returned format. Input 146, output 6 native tokens, one call. Raw L2

```text
11:30
```

[Archive line 30](../../results/s46-transfer-gemma4.jsonl#L30)

A pair passes only when both payloads produce the exact expected JSON. Quoted strings, booleans and numeric values keep their JSON types.
