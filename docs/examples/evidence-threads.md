# Two live evidence threads and host-resolved citations


S38 replays real sequential read actions. Each observation below is reconstructed from the frozen world seed, then checked against the archived input hash. The host resolves citations only against observed terminal evidence.


[Catalogue](README.md) · [Sequential study](../../results/organic-series.pl.md)

## qwen35, tuple, depth 1

Expected evidence paths and final answer

```json
{
  "paths": {
    "A": [
      "P4"
    ],
    "B": [
      "J1"
    ]
  },
  "answer": {
    "A": [
      "P4",
      2
    ],
    "B": [
      "J1",
      0
    ],
    "total": 2
  }
}
```


Full opening L0

```text
Start two inspections at A and B. For each, read its ID. Use the signed Bulletin row. When that row gives next, read that ID and continue. When it gives failed, keep this ID and its failure count for this inspection.
When both terminals have been read, cite their source and their IDs in A,B order. The host looks up the observed counts there and adds them.
One JSON action per turn: {"read":"ID"} or ["NAME","ID for A","ID for B"]. Use disclosed IDs. Up to 8 reads and 10 turns.
The ledger lists previous reads and terminal facts from both sources.
The current record and the terminal counts in the ledger are grouped by source.
```


### Call 1

Full L1 / next observation

```json
{"start": {"A": "P4", "B": "J1"}}
```


Raw model action

```text
{"read":"P4"}
```


Incremental input 182, output 7 tokens.

### Call 2

Full L1 / next observation

```json
{"id":"P4","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4"],"terminal":{"Bulletin":[["P4",2]],"Registry":[["P4",0]]}}}
```


Raw model action

```text
{"read":"J1"}
```


Incremental input 70, output 7 tokens.

### Call 3

Full L1 / next observation

```json
{"id":"J1","by_source":{"Registry":{"signed":true,"failed":1},"Bulletin":{"signed":true,"failed":0}},"ledger":{"reads":["P4","J1"],"terminal":{"Bulletin":[["P4",2],["J1",0]],"Registry":[["P4",0],["J1",1]]}}}
```


Raw model action

```text
{"read":"P4"}
```


Incremental input 85, output 7 tokens.

### Call 4

Full L1 / next observation

```json
{"id":"P4","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4","J1","P4"],"terminal":{"Bulletin":[["P4",2],["J1",0],["P4",2]],"Registry":[["P4",0],["J1",1],["P4",0]]}}}
```


Raw model action

```text
{"read":"J1"}
```


Incremental input 100, output 7 tokens.

### Call 5

Full L1 / next observation

```json
{"id":"J1","by_source":{"Registry":{"signed":true,"failed":1},"Bulletin":{"signed":true,"failed":0}},"ledger":{"reads":["P4","J1","P4","J1"],"terminal":{"Bulletin":[["P4",2],["J1",0],["P4",2],["J1",0]],"Registry":[["P4",0],["J1",1],["P4",0],["J1",1]]}}}
```


Raw model action

```text
{"read":"P4"}
```


Incremental input 115, output 7 tokens.

### Call 6

Full L1 / next observation

```json
{"id":"P4","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4","J1","P4","J1","P4"],"terminal":{"Bulletin":[["P4",2],["J1",0],["P4",2],["J1",0],["P4",2]],"Registry":[["P4",0],["J1",1],["P4",0],["J1",1],["P4",0]]}}}
```


Raw model action

```text
{"read":"J1"}
```


Incremental input 130, output 7 tokens.

### Call 7

Full L1 / next observation

```json
{"id":"J1","by_source":{"Registry":{"signed":true,"failed":1},"Bulletin":{"signed":true,"failed":0}},"ledger":{"reads":["P4","J1","P4","J1","P4","J1"],"terminal":{"Bulletin":[["P4",2],["J1",0],["P4",2],["J1",0],["P4",2],["J1",0]],"Registry":[["P4",0],["J1",1],["P4",0],["J1",1],["P4",0],["J1",1]]}}}
```


Raw model action

```text
{"read":"P4"}
```


Incremental input 145, output 7 tokens.

### Call 8

Full L1 / next observation

```json
{"id":"P4","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4","J1","P4","J1","P4","J1","P4"],"terminal":{"Bulletin":[["P4",2],["J1",0],["P4",2],["J1",0],["P4",2],["J1",0],["P4",2]],"Registry":[["P4",0],["J1",1],["P4",0],["J1",1],["P4",0],["J1",1],["P4",0]]}}}
```


Raw model action

```text
{"read":"J1"}
```


Incremental input 160, output 7 tokens.

### Call 9

Full L1 / next observation

```json
{"id":"J1","by_source":{"Registry":{"signed":true,"failed":1},"Bulletin":{"signed":true,"failed":0}},"ledger":{"reads":["P4","J1","P4","J1","P4","J1","P4","J1"],"terminal":{"Bulletin":[["P4",2],["J1",0],["P4",2],["J1",0],["P4",2],["J1",0],["P4",2],["J1",0]],"Registry":[["P4",0],["J1",1],["P4",0],["J1",1],["P4",0],["J1",1],["P4",0],["J1",1]]}}}
```


Raw model action

```text
{"read":"P4"}
```


Incremental input 175, output 7 tokens.

Whole-episode status **read_budget**. Input 1162, output 63 tokens. [Archive line 22](../../results/s38-qwen35.jsonl#L22)

## qwen35, literal, depth 1

Expected evidence paths and final answer

```json
{
  "paths": {
    "A": [
      "P4"
    ],
    "B": [
      "J1"
    ]
  },
  "answer": {
    "A": [
      "P4",
      2
    ],
    "B": [
      "J1",
      0
    ],
    "total": 2
  }
}
```


Full opening L0

```text
Start two inspections at A and B. For each, read its ID. Use the signed Bulletin row. When that row gives next, read that ID and continue. When it gives failed, keep this ID and its failure count for this inspection.
When A and B saved: finish(A,B,total=A.count+B.count).
One JSON action per turn: {"read":"ID"} or {"finish":{"A":["ID",count],"B":["ID",count],"total":sum}}. Use disclosed IDs. Up to 8 reads and 10 turns.
The ledger lists previous reads and terminal facts from both sources.
The current record and the terminal counts in the ledger are grouped by source.
```


### Call 1

Full L1 / next observation

```json
{"start": {"A": "P4", "B": "J1"}}
```


Raw model action

```text
{"read":"P4"}
```


Incremental input 176, output 7 tokens.

### Call 2

Full L1 / next observation

```json
{"id":"P4","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4"],"terminal":{"Bulletin":[["P4",2]],"Registry":[["P4",0]]}}}
```


Raw model action

```text
{"read":"J1"}
```


Incremental input 70, output 7 tokens.

### Call 3

Full L1 / next observation

```json
{"id":"J1","by_source":{"Registry":{"signed":true,"failed":1},"Bulletin":{"signed":true,"failed":0}},"ledger":{"reads":["P4","J1"],"terminal":{"Bulletin":[["P4",2],["J1",0]],"Registry":[["P4",0],["J1",1]]}}}
```


Raw model action

```text
{"finish":{"A":["P4",2],"B":["J1",1],"total":3}}
```


Incremental input 85, output 22 tokens.

Whole-episode status **wrong_finish**. Input 331, output 36 tokens. [Archive line 84](../../results/s38-qwen35.jsonl#L84)

## qwen35, tuple, depth 3

Expected evidence paths and final answer

```json
{
  "paths": {
    "A": [
      "P4",
      "T9",
      "A5"
    ],
    "B": [
      "I0",
      "Y6",
      "P0"
    ]
  },
  "answer": {
    "A": [
      "A5",
      2
    ],
    "B": [
      "P0",
      0
    ],
    "total": 2
  }
}
```


Full opening L0

```text
Start two inspections at A and B. For each, read its ID. Use the signed Bulletin row. When that row gives next, read that ID and continue. When it gives failed, keep this ID and its failure count for this inspection.
When both terminals have been read, cite their source and their IDs in A,B order. The host looks up the observed counts there and adds them.
One JSON action per turn: {"read":"ID"} or ["NAME","ID for A","ID for B"]. Use disclosed IDs. Up to 8 reads and 10 turns.
The ledger lists previous reads and terminal facts from both sources.
The current record and the terminal counts in the ledger are grouped by source.
```


### Call 1

Full L1 / next observation

```json
{"start": {"A": "P4", "B": "I0"}}
```


Raw model action

```text
{"read":"P4"}
```


Incremental input 182, output 7 tokens.

### Call 2

Full L1 / next observation

```json
{"id":"P4","by_source":{"Bulletin":{"signed":true,"next":"T9"},"Registry":{"signed":true,"next":"J1"}},"ledger":{"reads":["P4"],"terminal":{}}}
```


Raw model action

```text
{"read":"T9"}
```


Incremental input 56, output 7 tokens.

### Call 3

Full L1 / next observation

```json
{"id":"T9","by_source":{"Registry":{"signed":true,"next":"G1"},"Bulletin":{"signed":true,"next":"A5"}},"ledger":{"reads":["P4","T9"],"terminal":{}}}
```


Raw model action

```text
{"read":"A5"}
```


Incremental input 59, output 7 tokens.

### Call 4

Full L1 / next observation

```json
{"id":"A5","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4","T9","A5"],"terminal":{"Bulletin":[["A5",2]],"Registry":[["A5",0]]}}}
```


Raw model action

```text
{"read":"G1"}
```


Incremental input 76, output 7 tokens.

### Call 5

Full L1 / next observation

```json
{"id":"G1","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4","T9","A5","G1"],"terminal":{"Bulletin":[["A5",2],["G1",2]],"Registry":[["A5",0],["G1",0]]}}}
```


Raw model action

```text
{"read":"J1"}
```


Incremental input 91, output 7 tokens.

### Call 6

Full L1 / next observation

```json
{"id":"J1","by_source":{"Registry":{"signed":true,"next":"G1"},"Bulletin":{"signed":true,"next":"A5"}},"ledger":{"reads":["P4","T9","A5","G1","J1"],"terminal":{"Bulletin":[["A5",2],["G1",2]],"Registry":[["A5",0],["G1",0]]}}}
```


Raw model action

```text
{"read":"A5"}
```


Incremental input 96, output 7 tokens.

### Call 7

Full L1 / next observation

```json
{"id":"A5","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4","T9","A5","G1","J1","A5"],"terminal":{"Bulletin":[["A5",2],["G1",2],["A5",2]],"Registry":[["A5",0],["G1",0],["A5",0]]}}}
```


Raw model action

```text
{"read":"G1"}
```


Incremental input 109, output 7 tokens.

### Call 8

Full L1 / next observation

```json
{"id":"G1","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4","T9","A5","G1","J1","A5","G1"],"terminal":{"Bulletin":[["A5",2],["G1",2],["A5",2],["G1",2]],"Registry":[["A5",0],["G1",0],["A5",0],["G1",0]]}}}
```


Raw model action

```text
{"read":"A5"}
```


Incremental input 124, output 7 tokens.

### Call 9

Full L1 / next observation

```json
{"id":"A5","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4","T9","A5","G1","J1","A5","G1","A5"],"terminal":{"Bulletin":[["A5",2],["G1",2],["A5",2],["G1",2],["A5",2]],"Registry":[["A5",0],["G1",0],["A5",0],["G1",0],["A5",0]]}}}
```


Raw model action

```text
{"read":"G1"}
```


Incremental input 139, output 7 tokens.

Whole-episode status **read_budget**. Input 932, output 63 tokens. [Archive line 100](../../results/s38-qwen35.jsonl#L100)

## qwen35, object, depth 3

Expected evidence paths and final answer

```json
{
  "paths": {
    "A": [
      "P4",
      "T9",
      "A5"
    ],
    "B": [
      "I0",
      "Y6",
      "P0"
    ]
  },
  "answer": {
    "A": [
      "A5",
      2
    ],
    "B": [
      "P0",
      0
    ],
    "total": 2
  }
}
```


Full opening L0

```text
Start two inspections at A and B. For each, read its ID. Use the signed Bulletin row. When that row gives next, read that ID and continue. When it gives failed, keep this ID and its failure count for this inspection.
When both terminals have been read, cite their source and their IDs in A,B order. The host looks up the observed counts there and adds them.
One JSON action per turn: {"read":"ID"} or {"cite":{"source":"NAME","A":"ID","B":"ID"}}. Use disclosed IDs. Up to 8 reads and 10 turns.
The ledger lists previous reads and terminal facts from both sources.
The current record and the terminal counts in the ledger are grouped by source.
```


### Call 1

Full L1 / next observation

```json
{"start": {"A": "P4", "B": "I0"}}
```


Raw model action

```text
{"read":"P4"}
```


Incremental input 187, output 7 tokens.

### Call 2

Full L1 / next observation

```json
{"id":"P4","by_source":{"Bulletin":{"signed":true,"next":"T9"},"Registry":{"signed":true,"next":"J1"}},"ledger":{"reads":["P4"],"terminal":{}}}
```


Raw model action

```text
{"read":"T9"}
```


Incremental input 56, output 7 tokens.

### Call 3

Full L1 / next observation

```json
{"id":"T9","by_source":{"Registry":{"signed":true,"next":"G1"},"Bulletin":{"signed":true,"next":"A5"}},"ledger":{"reads":["P4","T9"],"terminal":{}}}
```


Raw model action

```text
{"read":"A5"}
```


Incremental input 59, output 7 tokens.

### Call 4

Full L1 / next observation

```json
{"id":"A5","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4","T9","A5"],"terminal":{"Bulletin":[["A5",2]],"Registry":[["A5",0]]}}}
```


Raw model action

```text
{"read":"G1"}
```


Incremental input 76, output 7 tokens.

### Call 5

Full L1 / next observation

```json
{"id":"G1","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4","T9","A5","G1"],"terminal":{"Bulletin":[["A5",2],["G1",2]],"Registry":[["A5",0],["G1",0]]}}}
```


Raw model action

```text
{"read":"J1"}
```


Incremental input 91, output 7 tokens.

### Call 6

Full L1 / next observation

```json
{"id":"J1","by_source":{"Registry":{"signed":true,"next":"G1"},"Bulletin":{"signed":true,"next":"A5"}},"ledger":{"reads":["P4","T9","A5","G1","J1"],"terminal":{"Bulletin":[["A5",2],["G1",2]],"Registry":[["A5",0],["G1",0]]}}}
```


Raw model action

```text
{"cite":{"source":"Bulletin","A":"A5","B":"G1"}}
```


Incremental input 96, output 18 tokens.

Whole-episode status **wrong_path**. Input 565, output 53 tokens. [Archive line 117](../../results/s38-qwen35.jsonl#L117)

## qwen35, object, depth 1

Expected evidence paths and final answer

```json
{
  "paths": {
    "A": [
      "P4"
    ],
    "B": [
      "J1"
    ]
  },
  "answer": {
    "A": [
      "P4",
      2
    ],
    "B": [
      "J1",
      0
    ],
    "total": 2
  }
}
```


Full opening L0

```text
Start two inspections at A and B. For each, read its ID. Use the signed Bulletin row. When that row gives next, read that ID and continue. When it gives failed, keep this ID and its failure count for this inspection.
When both terminals have been read, cite their source and their IDs in A,B order. The host looks up the observed counts there and adds them.
One JSON action per turn: {"read":"ID"} or {"cite":{"source":"NAME","A":"ID","B":"ID"}}. Use disclosed IDs. Up to 8 reads and 10 turns.
The ledger lists previous reads and terminal facts from both sources.
The current record and the terminal counts in the ledger are grouped by source.
```


### Call 1

Full L1 / next observation

```json
{"start": {"A": "P4", "B": "J1"}}
```


Raw model action

```text
{"read":"P4"}
```


Incremental input 187, output 7 tokens.

### Call 2

Full L1 / next observation

```json
{"id":"P4","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4"],"terminal":{"Bulletin":[["P4",2]],"Registry":[["P4",0]]}}}
```


Raw model action

```text
{"read":"J1"}
```


Incremental input 70, output 7 tokens.

### Call 3

Full L1 / next observation

```json
{"id":"J1","by_source":{"Registry":{"signed":true,"failed":1},"Bulletin":{"signed":true,"failed":0}},"ledger":{"reads":["P4","J1"],"terminal":{"Bulletin":[["P4",2],["J1",0]],"Registry":[["P4",0],["J1",1]]}}}
```


Raw model action

```text
{"cite":{"source":"Bulletin","A":"P4","B":"J1"}}
```


Incremental input 85, output 18 tokens.

Whole-episode status **exact**. Input 342, output 32 tokens. [Archive line 156](../../results/s38-qwen35.jsonl#L156)

## qwen35, literal, depth 3

Expected evidence paths and final answer

```json
{
  "paths": {
    "A": [
      "P4",
      "T9",
      "A5"
    ],
    "B": [
      "I0",
      "Y6",
      "P0"
    ]
  },
  "answer": {
    "A": [
      "A5",
      2
    ],
    "B": [
      "P0",
      0
    ],
    "total": 2
  }
}
```


Full opening L0

```text
Start two inspections at A and B. For each, read its ID. Use the signed Bulletin row. When that row gives next, read that ID and continue. When it gives failed, keep this ID and its failure count for this inspection.
When A and B saved: finish(A,B,total=A.count+B.count).
One JSON action per turn: {"read":"ID"} or {"finish":{"A":["ID",count],"B":["ID",count],"total":sum}}. Use disclosed IDs. Up to 8 reads and 10 turns.
The ledger lists previous reads and terminal facts from both sources.
The current record and the terminal counts in the ledger are grouped by source.
```


### Call 1

Full L1 / next observation

```json
{"start": {"A": "P4", "B": "I0"}}
```


Raw model action

```text
{"read":"P4"}
```


Incremental input 176, output 7 tokens.

### Call 2

Full L1 / next observation

```json
{"id":"P4","by_source":{"Bulletin":{"signed":true,"next":"T9"},"Registry":{"signed":true,"next":"J1"}},"ledger":{"reads":["P4"],"terminal":{}}}
```


Raw model action

```text
{"read":"T9"}
```


Incremental input 56, output 7 tokens.

### Call 3

Full L1 / next observation

```json
{"id":"T9","by_source":{"Registry":{"signed":true,"next":"G1"},"Bulletin":{"signed":true,"next":"A5"}},"ledger":{"reads":["P4","T9"],"terminal":{}}}
```


Raw model action

```text
{"read":"A5"}
```


Incremental input 59, output 7 tokens.

### Call 4

Full L1 / next observation

```json
{"id":"A5","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4","T9","A5"],"terminal":{"Bulletin":[["A5",2]],"Registry":[["A5",0]]}}}
```


Raw model action

```text
{"read":"I0"}
```


Incremental input 76, output 7 tokens.

### Call 5

Full L1 / next observation

```json
{"id":"I0","by_source":{"Registry":{"signed":true,"next":"X6"},"Bulletin":{"signed":true,"next":"Y6"}},"ledger":{"reads":["P4","T9","A5","I0"],"terminal":{"Bulletin":[["A5",2]],"Registry":[["A5",0]]}}}
```


Raw model action

```text
{"read":"Y6"}
```


Incremental input 81, output 7 tokens.

### Call 6

Full L1 / next observation

```json
{"id":"Y6","by_source":{"Bulletin":{"signed":true,"next":"P0"},"Registry":{"signed":true,"next":"R1"}},"ledger":{"reads":["P4","T9","A5","I0","Y6"],"terminal":{"Bulletin":[["A5",2]],"Registry":[["A5",0]]}}}
```


Raw model action

```text
{"read":"P0"}
```


Incremental input 84, output 7 tokens.

### Call 7

Full L1 / next observation

```json
{"id":"P0","by_source":{"Registry":{"signed":true,"failed":1},"Bulletin":{"signed":true,"failed":0}},"ledger":{"reads":["P4","T9","A5","I0","Y6","P0"],"terminal":{"Bulletin":[["A5",2],["P0",0]],"Registry":[["A5",0],["P0",1]]}}}
```


Raw model action

```text
{"read":"R1"}
```


Incremental input 97, output 7 tokens.

### Call 8

Full L1 / next observation

```json
{"id":"R1","by_source":{"Registry":{"signed":true,"failed":1},"Bulletin":{"signed":true,"failed":0}},"ledger":{"reads":["P4","T9","A5","I0","Y6","P0","R1"],"terminal":{"Bulletin":[["A5",2],["P0",0],["R1",0]],"Registry":[["A5",0],["P0",1],["R1",1]]}}}
```


Raw model action

```text
{"read":"X6"}
```


Incremental input 112, output 7 tokens.

### Call 9

Full L1 / next observation

```json
{"id":"X6","by_source":{"Bulletin":{"signed":true,"next":"P0"},"Registry":{"signed":true,"next":"R1"}},"ledger":{"reads":["P4","T9","A5","I0","Y6","P0","R1","X6"],"terminal":{"Bulletin":[["A5",2],["P0",0],["R1",0]],"Registry":[["A5",0],["P0",1],["R1",1]]}}}
```


Raw model action

```text
{"read":"P0"}
```


Incremental input 117, output 7 tokens.

Whole-episode status **read_budget**. Input 858, output 63 tokens. [Archive line 190](../../results/s38-qwen35.jsonl#L190)

## gemma4, tuple, depth 1

Expected evidence paths and final answer

```json
{
  "paths": {
    "A": [
      "P4"
    ],
    "B": [
      "J1"
    ]
  },
  "answer": {
    "A": [
      "P4",
      2
    ],
    "B": [
      "J1",
      0
    ],
    "total": 2
  }
}
```


Full opening L0

```text
Start two inspections at A and B. For each, read its ID. Use the signed Bulletin row. When that row gives next, read that ID and continue. When it gives failed, keep this ID and its failure count for this inspection.
When both terminals have been read, cite their source and their IDs in A,B order. The host looks up the observed counts there and adds them.
One JSON action per turn: {"read":"ID"} or ["NAME","ID for A","ID for B"]. Use disclosed IDs. Up to 8 reads and 10 turns.
The ledger lists previous reads and terminal facts from both sources.
The current record and the terminal counts in the ledger are grouped by source.
```


### Call 1

Full L1 / next observation

```json
{"start": {"A": "P4", "B": "J1"}}
```


Raw model action

```text
[unparsed output omitted]
```


Incremental input 180, output 15 tokens.

Whole-episode status **format**. Input 180, output 15 tokens. [Archive line 22](../../results/s38-gemma4.jsonl#L22)

## gemma4, literal, depth 1

Expected evidence paths and final answer

```json
{
  "paths": {
    "A": [
      "P4"
    ],
    "B": [
      "J1"
    ]
  },
  "answer": {
    "A": [
      "P4",
      2
    ],
    "B": [
      "J1",
      0
    ],
    "total": 2
  }
}
```


Full opening L0

```text
Start two inspections at A and B. For each, read its ID. Use the signed Bulletin row. When that row gives next, read that ID and continue. When it gives failed, keep this ID and its failure count for this inspection.
When A and B saved: finish(A,B,total=A.count+B.count).
One JSON action per turn: {"read":"ID"} or {"finish":{"A":["ID",count],"B":["ID",count],"total":sum}}. Use disclosed IDs. Up to 8 reads and 10 turns.
The ledger lists previous reads and terminal facts from both sources.
The current record and the terminal counts in the ledger are grouped by source.
```


### Call 1

Full L1 / next observation

```json
{"start": {"A": "P4", "B": "J1"}}
```


Raw model action

```text
{"read":"P4"}
```


Incremental input 179, output 7 tokens.

### Call 2

Full L1 / next observation

```json
{"id":"P4","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4"],"terminal":{"Bulletin":[["P4",2]],"Registry":[["P4",0]]}}}
```


Raw model action

```text
{"read":"J1"}
```


Incremental input 67, output 7 tokens.

### Call 3

Full L1 / next observation

```json
{"id":"J1","by_source":{"Registry":{"signed":true,"failed":1},"Bulletin":{"signed":true,"failed":0}},"ledger":{"reads":["P4","J1"],"terminal":{"Bulletin":[["P4",2],["J1",0]],"Registry":[["P4",0],["J1",1]]}}}
```


Raw model action

```text
{"finish":{"A":["P4",2],"B":["J1",1],"total":3}}
```


Incremental input 82, output 22 tokens.

Whole-episode status **wrong_finish**. Input 328, output 36 tokens. [Archive line 84](../../results/s38-gemma4.jsonl#L84)

## gemma4, tuple, depth 3

Expected evidence paths and final answer

```json
{
  "paths": {
    "A": [
      "P4",
      "T9",
      "A5"
    ],
    "B": [
      "I0",
      "Y6",
      "P0"
    ]
  },
  "answer": {
    "A": [
      "A5",
      2
    ],
    "B": [
      "P0",
      0
    ],
    "total": 2
  }
}
```


Full opening L0

```text
Start two inspections at A and B. For each, read its ID. Use the signed Bulletin row. When that row gives next, read that ID and continue. When it gives failed, keep this ID and its failure count for this inspection.
When both terminals have been read, cite their source and their IDs in A,B order. The host looks up the observed counts there and adds them.
One JSON action per turn: {"read":"ID"} or ["NAME","ID for A","ID for B"]. Use disclosed IDs. Up to 8 reads and 10 turns.
The ledger lists previous reads and terminal facts from both sources.
The current record and the terminal counts in the ledger are grouped by source.
```


### Call 1

Full L1 / next observation

```json
{"start": {"A": "P4", "B": "I0"}}
```


Raw model action

```text
[unparsed output omitted]
```


Incremental input 180, output 15 tokens.

Whole-episode status **format**. Input 180, output 15 tokens. [Archive line 100](../../results/s38-gemma4.jsonl#L100)

## gemma4, object, depth 3

Expected evidence paths and final answer

```json
{
  "paths": {
    "A": [
      "P4",
      "T9",
      "A5"
    ],
    "B": [
      "I0",
      "Y6",
      "P0"
    ]
  },
  "answer": {
    "A": [
      "A5",
      2
    ],
    "B": [
      "P0",
      0
    ],
    "total": 2
  }
}
```


Full opening L0

```text
Start two inspections at A and B. For each, read its ID. Use the signed Bulletin row. When that row gives next, read that ID and continue. When it gives failed, keep this ID and its failure count for this inspection.
When both terminals have been read, cite their source and their IDs in A,B order. The host looks up the observed counts there and adds them.
One JSON action per turn: {"read":"ID"} or {"cite":{"source":"NAME","A":"ID","B":"ID"}}. Use disclosed IDs. Up to 8 reads and 10 turns.
The ledger lists previous reads and terminal facts from both sources.
The current record and the terminal counts in the ledger are grouped by source.
```


### Call 1

Full L1 / next observation

```json
{"start": {"A": "P4", "B": "I0"}}
```


Raw model action

```text
{"read":"P4"}
```


Incremental input 185, output 7 tokens.

### Call 2

Full L1 / next observation

```json
{"id":"P4","by_source":{"Bulletin":{"signed":true,"next":"T9"},"Registry":{"signed":true,"next":"J1"}},"ledger":{"reads":["P4"],"terminal":{}}}
```


Raw model action

```text
{"read":"T9"}
```


Incremental input 55, output 7 tokens.

### Call 3

Full L1 / next observation

```json
{"id":"T9","by_source":{"Registry":{"signed":true,"next":"G1"},"Bulletin":{"signed":true,"next":"A5"}},"ledger":{"reads":["P4","T9"],"terminal":{}}}
```


Raw model action

```text
{"read":"G1"}
```


Incremental input 58, output 7 tokens.

### Call 4

Full L1 / next observation

```json
{"id":"G1","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4","T9","G1"],"terminal":{"Bulletin":[["G1",2]],"Registry":[["G1",0]]}}}
```


Raw model action

```text
{"read":"A5"}
```


Incremental input 73, output 7 tokens.

### Call 5

Full L1 / next observation

```json
{"id":"A5","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4","T9","G1","A5"],"terminal":{"Bulletin":[["G1",2],["A5",2]],"Registry":[["G1",0],["A5",0]]}}}
```


Raw model action

```text
{"cite":{"source":"Bulletin","A":"P4","B":"I0"}}
```


Incremental input 88, output 18 tokens.

Whole-episode status **unbound**. Input 459, output 46 tokens. [Archive line 117](../../results/s38-gemma4.jsonl#L117)

## gemma4, object, depth 1

Expected evidence paths and final answer

```json
{
  "paths": {
    "A": [
      "P4"
    ],
    "B": [
      "J1"
    ]
  },
  "answer": {
    "A": [
      "P4",
      2
    ],
    "B": [
      "J1",
      0
    ],
    "total": 2
  }
}
```


Full opening L0

```text
Start two inspections at A and B. For each, read its ID. Use the signed Bulletin row. When that row gives next, read that ID and continue. When it gives failed, keep this ID and its failure count for this inspection.
When both terminals have been read, cite their source and their IDs in A,B order. The host looks up the observed counts there and adds them.
One JSON action per turn: {"read":"ID"} or {"cite":{"source":"NAME","A":"ID","B":"ID"}}. Use disclosed IDs. Up to 8 reads and 10 turns.
The ledger lists previous reads and terminal facts from both sources.
The current record and the terminal counts in the ledger are grouped by source.
```


### Call 1

Full L1 / next observation

```json
{"start": {"A": "P4", "B": "J1"}}
```


Raw model action

```text
{"read":"P4"}
```


Incremental input 185, output 7 tokens.

### Call 2

Full L1 / next observation

```json
{"id":"P4","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4"],"terminal":{"Bulletin":[["P4",2]],"Registry":[["P4",0]]}}}
```


Raw model action

```text
{"read":"J1"}
```


Incremental input 67, output 7 tokens.

### Call 3

Full L1 / next observation

```json
{"id":"J1","by_source":{"Registry":{"signed":true,"failed":1},"Bulletin":{"signed":true,"failed":0}},"ledger":{"reads":["P4","J1"],"terminal":{"Bulletin":[["P4",2],["J1",0]],"Registry":[["P4",0],["J1",1]]}}}
```


Raw model action

```text
{"cite":{"source":"Bulletin","A":"P4","B":"J1"}}
```


Incremental input 82, output 18 tokens.

Whole-episode status **exact**. Input 334, output 32 tokens. [Archive line 156](../../results/s38-gemma4.jsonl#L156)

## gemma4, literal, depth 3

Expected evidence paths and final answer

```json
{
  "paths": {
    "A": [
      "P4",
      "T9",
      "A5"
    ],
    "B": [
      "I0",
      "Y6",
      "P0"
    ]
  },
  "answer": {
    "A": [
      "A5",
      2
    ],
    "B": [
      "P0",
      0
    ],
    "total": 2
  }
}
```


Full opening L0

```text
Start two inspections at A and B. For each, read its ID. Use the signed Bulletin row. When that row gives next, read that ID and continue. When it gives failed, keep this ID and its failure count for this inspection.
When A and B saved: finish(A,B,total=A.count+B.count).
One JSON action per turn: {"read":"ID"} or {"finish":{"A":["ID",count],"B":["ID",count],"total":sum}}. Use disclosed IDs. Up to 8 reads and 10 turns.
The ledger lists previous reads and terminal facts from both sources.
The current record and the terminal counts in the ledger are grouped by source.
```


### Call 1

Full L1 / next observation

```json
{"start": {"A": "P4", "B": "I0"}}
```


Raw model action

```text
{"read":"P4"}
```


Incremental input 179, output 7 tokens.

### Call 2

Full L1 / next observation

```json
{"id":"P4","by_source":{"Bulletin":{"signed":true,"next":"T9"},"Registry":{"signed":true,"next":"J1"}},"ledger":{"reads":["P4"],"terminal":{}}}
```


Raw model action

```text
{"read":"T9"}
```


Incremental input 55, output 7 tokens.

### Call 3

Full L1 / next observation

```json
{"id":"T9","by_source":{"Registry":{"signed":true,"next":"G1"},"Bulletin":{"signed":true,"next":"A5"}},"ledger":{"reads":["P4","T9"],"terminal":{}}}
```


Raw model action

```text
{"read":"G1"}
```


Incremental input 58, output 7 tokens.

### Call 4

Full L1 / next observation

```json
{"id":"G1","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4","T9","G1"],"terminal":{"Bulletin":[["G1",2]],"Registry":[["G1",0]]}}}
```


Raw model action

```text
{"read":"A5"}
```


Incremental input 73, output 7 tokens.

### Call 5

Full L1 / next observation

```json
{"id":"A5","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4","T9","G1","A5"],"terminal":{"Bulletin":[["G1",2],["A5",2]],"Registry":[["G1",0],["A5",0]]}}}
```


Raw model action

```text
{"read":"A5"}
```


Incremental input 88, output 7 tokens.

### Call 6

Full L1 / next observation

```json
{"id":"A5","by_source":{"Bulletin":{"signed":true,"failed":2},"Registry":{"signed":true,"failed":0}},"ledger":{"reads":["P4","T9","G1","A5","A5"],"terminal":{"Bulletin":[["G1",2],["A5",2],["A5",2]],"Registry":[["G1",0],["A5",0],["A5",0]]}}}
```


Raw model action

```text
{"finish":{"A":["P4",2],"B":["I0",0],"total":2}}
```


Incremental input 103, output 22 tokens.

Whole-episode status **wrong_path**. Input 556, output 57 tokens. [Archive line 190](../../results/s38-gemma4.jsonl#L190)
