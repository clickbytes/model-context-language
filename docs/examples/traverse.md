# Follow a graph and detect a cycle

Measured S46 examples. All outputs below are raw archived model text.

Each rendering includes its full local definition. The rule and JSON contract are shared.

[Catalogue](README.md) · [Frozen protocol](../../experiments/syntax-showcase-protocol.md)

## Development pair

### Payload 1
Full L1

```json
{"root":"A","max_visits":4,"nodes":{"A":{"next":"B"},"B":{"value":0}}}
```

Independent expected L2

```json
0
```


#### English L0


```text
Starting at root, follow next until a terminal value. Return that value. Return the string cycle on revisiting a node. Stop with the string limit before visiting more than max_visits nodes.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 94, output 2 native tokens, one call. Raw L2

```text
0
```

[Archive line 14](../../results/s46-development-qwen35.jsonl#L14)
**gemma4** returned wrong. Input 91, output 6 native tokens, one call. Raw L2

```text
{"value":0}
```

[Archive line 14](../../results/s46-development-gemma4.jsonl#L14)

#### Named L0


```text
[traverse]
Local legend: [traverse] means: Starting at root, follow next until a terminal value. Return that value. Return the string cycle on revisiting a node. Stop with the string limit before visiting more than max_visits nodes.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 108, output 26 native tokens, one call. Raw L2

```text
{"root":"A","max_visits":4,"nodes":{"A":{"next":"B"},"B":{"value":0}}}
```

[Archive line 34](../../results/s46-development-qwen35.jsonl#L34)
**gemma4** returned wrong. Input 103, output 6 native tokens, one call. Raw L2

```text
{"result":"0"}
```

[Archive line 34](../../results/s46-development-gemma4.jsonl#L34)

#### Ascii L0


```text
[@]
Local legend: [@] means: Starting at root, follow next until a terminal value. Return that value. Return the string cycle on revisiting a node. Stop with the string limit before visiting more than max_visits nodes.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 104, output 2 native tokens, one call. Raw L2

```text
0
```

[Archive line 22](../../results/s46-development-qwen35.jsonl#L22)
**gemma4** returned wrong. Input 101, output 6 native tokens, one call. Raw L2

```text
{"result":"0"}
```

[Archive line 22](../../results/s46-development-gemma4.jsonl#L22)

#### Program L0


```text
WALK(root,next,max_visits)
Local definition of this program: Starting at root, follow next until a terminal value. Return that value. Return the string cycle on revisiting a node. Stop with the string limit before visiting more than max_visits nodes.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 109, output 26 native tokens, one call. Raw L2

```text
{"root":"A","max_visits":4,"nodes":{"A":{"next":"B"},"B":{"value":0}}}
```

[Archive line 43](../../results/s46-development-qwen35.jsonl#L43)
**gemma4** returned wrong. Input 109, output 6 native tokens, one call. Raw L2

```text
{"value":"0"}
```

[Archive line 43](../../results/s46-development-gemma4.jsonl#L43)

### Payload 2
Full L1

```json
{"root":"A","max_visits":4,"nodes":{"A":{"next":"B"},"B":{"next":"A"}}}
```

Independent expected L2

```json
"cycle"
```


#### English L0


```text
Starting at root, follow next until a terminal value. Return that value. Return the string cycle on revisiting a node. Stop with the string limit before visiting more than max_visits nodes.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 95, output 27 native tokens, one call. Raw L2

```text
{"root":"A","max_visits":4,"nodes":{"A":{"next":"B"},"B":{"next":"A"}}}
```

[Archive line 24](../../results/s46-development-qwen35.jsonl#L24)
**gemma4** returned wrong. Input 92, output 6 native tokens, one call. Raw L2

```text
{"result":"A"}
```

[Archive line 24](../../results/s46-development-gemma4.jsonl#L24)

#### Named L0


```text
[traverse]
Local legend: [traverse] means: Starting at root, follow next until a terminal value. Return that value. Return the string cycle on revisiting a node. Stop with the string limit before visiting more than max_visits nodes.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 109, output 27 native tokens, one call. Raw L2

```text
{"root":"A","max_visits":4,"nodes":{"A":{"next":"B"},"B":{"next":"A"}}}
```

[Archive line 47](../../results/s46-development-qwen35.jsonl#L47)
**gemma4** returned wrong. Input 104, output 6 native tokens, one call. Raw L2

```text
{"result":"A"}
```

[Archive line 47](../../results/s46-development-gemma4.jsonl#L47)

#### Ascii L0


```text
[@]
Local legend: [@] means: Starting at root, follow next until a terminal value. Return that value. Return the string cycle on revisiting a node. Stop with the string limit before visiting more than max_visits nodes.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 105, output 6 native tokens, one call. Raw L2

```text
["A","B"]
```

[Archive line 13](../../results/s46-development-qwen35.jsonl#L13)
**gemma4** returned wrong. Input 102, output 6 native tokens, one call. Raw L2

```text
{"result":"A"}
```

[Archive line 13](../../results/s46-development-gemma4.jsonl#L13)

#### Program L0


```text
WALK(root,next,max_visits)
Local definition of this program: Starting at root, follow next until a terminal value. Return that value. Return the string cycle on revisiting a node. Stop with the string limit before visiting more than max_visits nodes.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 110, output 27 native tokens, one call. Raw L2

```text
{"root":"A","max_visits":4,"nodes":{"A":{"next":"B"},"B":{"next":"A"}}}
```

[Archive line 2](../../results/s46-development-qwen35.jsonl#L2)
**gemma4** returned wrong. Input 110, output 6 native tokens, one call. Raw L2

```text
{"result":"A"}
```

[Archive line 2](../../results/s46-development-gemma4.jsonl#L2)

A pair passes only when both payloads produce the exact expected JSON. Quoted strings, booleans and numeric values keep their JSON types.

## Transfer pair

### Payload 1
Full L1

```json
{"root":"R9","max_visits":4,"nodes":{"R9":{"next":"V2"},"V2":{"next":"M4"},"M4":{"value":7}}}
```

Independent expected L2

```json
7
```


#### English L0


```text
Starting at root, follow next until a terminal value. Return that value. Return the string cycle on revisiting a node. Stop with the string limit before visiting more than max_visits nodes.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 106, output 2 native tokens, one call. Raw L2

```text
7
```

[Archive line 34](../../results/s46-transfer-qwen35.jsonl#L34)
**gemma4** returned wrong. Input 104, output 6 native tokens, one call. Raw L2

```text
{"value":7}
```

[Archive line 34](../../results/s46-transfer-gemma4.jsonl#L34)

#### Named L0


```text
[traverse]
Local legend: [traverse] means: Starting at root, follow next until a terminal value. Return that value. Return the string cycle on revisiting a node. Stop with the string limit before visiting more than max_visits nodes.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 120, output 2 native tokens, one call. Raw L2

```text
7
```

[Archive line 15](../../results/s46-transfer-qwen35.jsonl#L15)
**gemma4** returned wrong. Input 116, output 6 native tokens, one call. Raw L2

```text
{"result":"7"}
```

[Archive line 15](../../results/s46-transfer-gemma4.jsonl#L15)

#### Ascii L0


```text
[@]
Local legend: [@] means: Starting at root, follow next until a terminal value. Return that value. Return the string cycle on revisiting a node. Stop with the string limit before visiting more than max_visits nodes.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned exact. Input 116, output 2 native tokens, one call. Raw L2

```text
7
```

[Archive line 4](../../results/s46-transfer-qwen35.jsonl#L4)
**gemma4** returned wrong. Input 114, output 6 native tokens, one call. Raw L2

```text
{"result":7}
```

[Archive line 4](../../results/s46-transfer-gemma4.jsonl#L4)

#### Program L0


```text
WALK(root,next,max_visits)
Local definition of this program: Starting at root, follow next until a terminal value. Return that value. Return the string cycle on revisiting a node. Stop with the string limit before visiting more than max_visits nodes.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 121, output 6 native tokens, one call. Raw L2

```text
{"value":7}
```

[Archive line 51](../../results/s46-transfer-qwen35.jsonl#L51)
**gemma4** returned wrong. Input 122, output 6 native tokens, one call. Raw L2

```text
{"value":7}
```

[Archive line 51](../../results/s46-transfer-gemma4.jsonl#L51)

### Payload 2
Full L1

```json
{"root":"R9","max_visits":4,"nodes":{"R9":{"next":"V2"},"V2":{"next":"M4"},"M4":{"next":"R9"}}}
```

Independent expected L2

```json
"cycle"
```


#### English L0


```text
Starting at root, follow next until a terminal value. Return that value. Return the string cycle on revisiting a node. Stop with the string limit before visiting more than max_visits nodes.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 108, output 14 native tokens, one call. Raw L2

```text
{"R9","V2","M4","R9"}
```

[Archive line 35](../../results/s46-transfer-qwen35.jsonl#L35)
**gemma4** returned wrong. Input 106, output 7 native tokens, one call. Raw L2

```text
{"result":"R9"}
```

[Archive line 35](../../results/s46-transfer-gemma4.jsonl#L35)

#### Named L0


```text
[traverse]
Local legend: [traverse] means: Starting at root, follow next until a terminal value. Return that value. Return the string cycle on revisiting a node. Stop with the string limit before visiting more than max_visits nodes.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 122, output 40 native tokens, one call. Raw L2

```text
{"root":"R9","max_visits":4,"nodes":{"R9":{"next":"V2"},"V2":{"next":"M4"},"M4":{"next":"R9"}}}
```

[Archive line 16](../../results/s46-transfer-qwen35.jsonl#L16)
**gemma4** returned wrong. Input 118, output 7 native tokens, one call. Raw L2

```text
{"result":"R9"}
```

[Archive line 16](../../results/s46-transfer-gemma4.jsonl#L16)

#### Ascii L0


```text
[@]
Local legend: [@] means: Starting at root, follow next until a terminal value. Return that value. Return the string cycle on revisiting a node. Stop with the string limit before visiting more than max_visits nodes.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned format. Input 118, output 14 native tokens, one call. Raw L2

```text
{"R9","V2","M4","R9"}
```

[Archive line 19](../../results/s46-transfer-qwen35.jsonl#L19)
**gemma4** returned wrong. Input 116, output 7 native tokens, one call. Raw L2

```text
{"result":"R9"}
```

[Archive line 19](../../results/s46-transfer-gemma4.jsonl#L19)

#### Program L0


```text
WALK(root,next,max_visits)
Local definition of this program: Starting at root, follow next until a terminal value. Return that value. Return the string cycle on revisiting a node. Stop with the string limit before visiting more than max_visits nodes.
Return only the JSON value of the answer, without Markdown.
```

**qwen35** returned wrong. Input 123, output 7 native tokens, one call. Raw L2

```text
{"cycle":"R9"}
```

[Archive line 50](../../results/s46-transfer-qwen35.jsonl#L50)
**gemma4** returned wrong. Input 124, output 7 native tokens, one call. Raw L2

```text
{"result":"R9"}
```

[Archive line 50](../../results/s46-transfer-gemma4.jsonl#L50)

A pair passes only when both payloads produce the exact expected JSON. Quoted strings, booleans and numeric values keep their JSON types.
