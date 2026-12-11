# Portfolio selection with SUBSETS and BEST


Measured historical examples reconstructed from frozen assignments.


Older client usage includes wrapper and client context overhead. Compare these costs within the same transport. S46 uses native local inference counts with a separate accounting boundary.


[Catalogue](README.md)

### s20-greedy-trap-portfolio-notation-luna6
Expected answer

```json
[["B", "C"], 10]
```

Full task system message

```text
Events are chronological rows [order,kind,quote,detail]. An offer's detail is its integer quantity. A release or withdraw row's detail is the reviewer. Quote IDs are unique per order among offers. rights lists [order,reviewer] pairs. target is the requested order. through is the number of events to consider from the start. Match strings exactly.
PREFIX(n) takes the first n events. AFTER(q) lists later rows of that prefix with q's order and quote. LAST is in source order. An empty LAST never matches. | applies each step. SUBSETS enumerates selections without replacement, including empty. Rank keys apply left to right.
PREFIX(through) | WHERE order=target AND kind=offer AS q
| KEEP q IF LAST(AFTER(q) | WHERE kind IN {release,withdraw} AND [order,detail] IN rights).kind=release
| SUBSETS | WHERE sum(quantity)<=budget
| BEST(max sum(quantity), min count, lexicographic min sorted original offer positions)
Return only the JSON array [list of chosen quote IDs in offer order,total quantity]. The empty selection is [[],0].
```

Full task user message

```text
{"target":"K","through":9,"budget":10,"rights":[["K","Ira"],["X","Paz"]],"events":[["K","offer","A",6],["K","offer","B",5],["K","release","B","Ira"],["K","offer","C",5],["K","release","C","Ira"],["K","release","A","Ira"],["K","offer","D",10],["K","release","D","Paz"],["X","release","D","Ira"]]}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Events are chronological rows [order,kind,quote,detail]. An offer's detail is its integer quantity. A release or withdraw row's detail is the reviewer. Quote IDs are unique per order among offers. rights lists [order,reviewer] pairs. target is the requested order. through is the number of events to consider from the start. Match strings exactly.
PREFIX(n) takes the first n events. AFTER(q) lists later rows of that prefix with q's order and quote. LAST is in source order. An empty LAST never matches. | applies each step. SUBSETS enumerates selections without replacement, including empty. Rank keys apply left to right.
PREFIX(through) | WHERE order=target AND kind=offer AS q
| KEEP q IF LAST(AFTER(q) | WHERE kind IN {release,withdraw} AND [order,detail] IN rights).kind=release
| SUBSETS | WHERE sum(quantity)<=budget
| BEST(max sum(quantity), min count, lexicographic min sorted original offer positions)
Return only the JSON array [list of chosen quote IDs in offer order,total quantity]. The empty selection is [[],0].
```

Raw model answer

```text
[["B","C"],10]
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 12242,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 262,
  "reasoning_output_tokens": 248
}
```

[Original archive, line 2](../../results/s20-luna6-first-attempts.jsonl#L2)

### s20-greedy-trap-portfolio-standard-luna6
Expected answer

```json
[["B", "C"], 10]
```

Full task system message

```text
Events are chronological rows [order,kind,quote,detail]. An offer's detail is its integer quantity. A release or withdraw row's detail is the reviewer. Quote IDs are unique per order among offers. rights lists [order,reviewer] pairs. target is the requested order. through is the number of events to consider from the start. Match strings exactly.
Within the specified prefix, consider offers for the target order. For each, find its latest subsequent release or withdrawal for the same order and quote by a reviewer listed for that order. Only offers whose latest such decision is a release are eligible. Choose a subset of eligible offers whose total quantity is as large as possible without exceeding budget. Use each offer at most once. Break ties by choosing fewer offers, then the lexicographically earliest sequence of original offer positions in increasing order.
Return only the JSON array [list of chosen quote IDs in offer order,total quantity]. The empty selection is [[],0].
```

Full task user message

```text
{"target":"K","through":9,"budget":10,"rights":[["K","Ira"],["X","Paz"]],"events":[["K","offer","A",6],["K","offer","B",5],["K","release","B","Ira"],["K","offer","C",5],["K","release","C","Ira"],["K","release","A","Ira"],["K","offer","D",10],["K","release","D","Paz"],["X","release","D","Ira"]]}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Events are chronological rows [order,kind,quote,detail]. An offer's detail is its integer quantity. A release or withdraw row's detail is the reviewer. Quote IDs are unique per order among offers. rights lists [order,reviewer] pairs. target is the requested order. through is the number of events to consider from the start. Match strings exactly.
Within the specified prefix, consider offers for the target order. For each, find its latest subsequent release or withdrawal for the same order and quote by a reviewer listed for that order. Only offers whose latest such decision is a release are eligible. Choose a subset of eligible offers whose total quantity is as large as possible without exceeding budget. Use each offer at most once. Break ties by choosing fewer offers, then the lexicographically earliest sequence of original offer positions in increasing order.
Return only the JSON array [list of chosen quote IDs in offer order,total quantity]. The empty selection is [[],0].
```

Raw model answer

```text
[["B","C"],10]
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 12204,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 183,
  "reasoning_output_tokens": 169
}
```

[Original archive, line 8](../../results/s20-luna6-first-attempts.jsonl#L8)

### s20-below-budget-portfolio-standard-luna6
Expected answer

```json
[["V8", "L3"], 11]
```

Full task system message

```text
Events are chronological rows [order,kind,quote,detail]. An offer's detail is its integer quantity. A release or withdraw row's detail is the reviewer. Quote IDs are unique per order among offers. rights lists [order,reviewer] pairs. target is the requested order. through is the number of events to consider from the start. Match strings exactly.
Within the specified prefix, consider offers for the target order. For each, find its latest subsequent release or withdrawal for the same order and quote by a reviewer listed for that order. Only offers whose latest such decision is a release are eligible. Choose a subset of eligible offers whose total quantity is as large as possible without exceeding budget. Use each offer at most once. Break ties by choosing fewer offers, then the lexicographically earliest sequence of original offer positions in increasing order.
Return only the JSON array [list of chosen quote IDs in offer order,total quantity]. The empty selection is [[],0].
```

Full task user message

```text
{"target":"K","through":11,"budget":13,"rights":[["K","Ira"],["X","Paz"]],"events":[["K","offer","V8",8],["K","offer","L3",3],["K","release","V8","Ira"],["K","release","L3","Ira"],["K","offer","L2",3],["K","release","L2","Ira"],["K","offer","X6",6],["K","release","X6","Ira"],["K","withdraw","X6","Ira"],["X","offer","T2",2],["X","release","T2","Paz"]]}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Events are chronological rows [order,kind,quote,detail]. An offer's detail is its integer quantity. A release or withdraw row's detail is the reviewer. Quote IDs are unique per order among offers. rights lists [order,reviewer] pairs. target is the requested order. through is the number of events to consider from the start. Match strings exactly.
Within the specified prefix, consider offers for the target order. For each, find its latest subsequent release or withdrawal for the same order and quote by a reviewer listed for that order. Only offers whose latest such decision is a release are eligible. Choose a subset of eligible offers whose total quantity is as large as possible without exceeding budget. Use each offer at most once. Break ties by choosing fewer offers, then the lexicographically earliest sequence of original offer positions in increasing order.
Return only the JSON array [list of chosen quote IDs in offer order,total quantity]. The empty selection is [[],0].
```

Raw model answer

```text
[["V8","L3"],11]
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 12234,
  "cached_input_tokens": 10880,
  "cache_write_input_tokens": 0,
  "output_tokens": 208,
  "reasoning_output_tokens": 192
}
```

[Original archive, line 21](../../results/s20-luna6-first-attempts.jsonl#L21)

### s20-below-budget-portfolio-notation-luna6
Expected answer

```json
[["V8", "L3"], 11]
```

Full task system message

```text
Events are chronological rows [order,kind,quote,detail]. An offer's detail is its integer quantity. A release or withdraw row's detail is the reviewer. Quote IDs are unique per order among offers. rights lists [order,reviewer] pairs. target is the requested order. through is the number of events to consider from the start. Match strings exactly.
PREFIX(n) takes the first n events. AFTER(q) lists later rows of that prefix with q's order and quote. LAST is in source order. An empty LAST never matches. | applies each step. SUBSETS enumerates selections without replacement, including empty. Rank keys apply left to right.
PREFIX(through) | WHERE order=target AND kind=offer AS q
| KEEP q IF LAST(AFTER(q) | WHERE kind IN {release,withdraw} AND [order,detail] IN rights).kind=release
| SUBSETS | WHERE sum(quantity)<=budget
| BEST(max sum(quantity), min count, lexicographic min sorted original offer positions)
Return only the JSON array [list of chosen quote IDs in offer order,total quantity]. The empty selection is [[],0].
```

Full task user message

```text
{"target":"K","through":11,"budget":13,"rights":[["K","Ira"],["X","Paz"]],"events":[["K","offer","V8",8],["K","offer","L3",3],["K","release","V8","Ira"],["K","release","L3","Ira"],["K","offer","L2",3],["K","release","L2","Ira"],["K","offer","X6",6],["K","release","X6","Ira"],["K","withdraw","X6","Ira"],["X","offer","T2",2],["X","release","T2","Paz"]]}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Events are chronological rows [order,kind,quote,detail]. An offer's detail is its integer quantity. A release or withdraw row's detail is the reviewer. Quote IDs are unique per order among offers. rights lists [order,reviewer] pairs. target is the requested order. through is the number of events to consider from the start. Match strings exactly.
PREFIX(n) takes the first n events. AFTER(q) lists later rows of that prefix with q's order and quote. LAST is in source order. An empty LAST never matches. | applies each step. SUBSETS enumerates selections without replacement, including empty. Rank keys apply left to right.
PREFIX(through) | WHERE order=target AND kind=offer AS q
| KEEP q IF LAST(AFTER(q) | WHERE kind IN {release,withdraw} AND [order,detail] IN rights).kind=release
| SUBSETS | WHERE sum(quantity)<=budget
| BEST(max sum(quantity), min count, lexicographic min sorted original offer positions)
Return only the JSON array [list of chosen quote IDs in offer order,total quantity]. The empty selection is [[],0].
```

Raw model answer

```text
[["V8","L3"],11]
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 12276,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 235,
  "reasoning_output_tokens": 219
}
```

[Original archive, line 22](../../results/s20-luna6-first-attempts.jsonl#L22)

### s20-below-budget-portfolio-standard-luna56
Expected answer

```json
[["V8", "L3"], 11]
```

Full task system message

```text
Events are chronological rows [order,kind,quote,detail]. An offer's detail is its integer quantity. A release or withdraw row's detail is the reviewer. Quote IDs are unique per order among offers. rights lists [order,reviewer] pairs. target is the requested order. through is the number of events to consider from the start. Match strings exactly.
Within the specified prefix, consider offers for the target order. For each, find its latest subsequent release or withdrawal for the same order and quote by a reviewer listed for that order. Only offers whose latest such decision is a release are eligible. Choose a subset of eligible offers whose total quantity is as large as possible without exceeding budget. Use each offer at most once. Break ties by choosing fewer offers, then the lexicographically earliest sequence of original offer positions in increasing order.
Return only the JSON array [list of chosen quote IDs in offer order,total quantity]. The empty selection is [[],0].
```

Full task user message

```text
{"target":"K","through":11,"budget":13,"rights":[["K","Ira"],["X","Paz"]],"events":[["K","offer","V8",8],["K","offer","L3",3],["K","release","V8","Ira"],["K","release","L3","Ira"],["K","offer","L2",3],["K","release","L2","Ira"],["K","offer","X6",6],["K","release","X6","Ira"],["K","withdraw","X6","Ira"],["X","offer","T2",2],["X","release","T2","Paz"]]}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Events are chronological rows [order,kind,quote,detail]. An offer's detail is its integer quantity. A release or withdraw row's detail is the reviewer. Quote IDs are unique per order among offers. rights lists [order,reviewer] pairs. target is the requested order. through is the number of events to consider from the start. Match strings exactly.
Within the specified prefix, consider offers for the target order. For each, find its latest subsequent release or withdrawal for the same order and quote by a reviewer listed for that order. Only offers whose latest such decision is a release are eligible. Choose a subset of eligible offers whose total quantity is as large as possible without exceeding budget. Use each offer at most once. Break ties by choosing fewer offers, then the lexicographically earliest sequence of original offer positions in increasing order.
Return only the JSON array [list of chosen quote IDs in offer order,total quantity]. The empty selection is [[],0].
```

Raw model answer

```text
[["V8","L3"],11]
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 10500,
  "cached_input_tokens": 5888,
  "cache_write_input_tokens": 0,
  "output_tokens": 251,
  "reasoning_output_tokens": 235
}
```

[Original archive, line 1](../../results/s20-luna56-first-attempts.jsonl#L1)

### s20-greedy-trap-portfolio-standard-luna56
Expected answer

```json
[["B", "C"], 10]
```

Full task system message

```text
Events are chronological rows [order,kind,quote,detail]. An offer's detail is its integer quantity. A release or withdraw row's detail is the reviewer. Quote IDs are unique per order among offers. rights lists [order,reviewer] pairs. target is the requested order. through is the number of events to consider from the start. Match strings exactly.
Within the specified prefix, consider offers for the target order. For each, find its latest subsequent release or withdrawal for the same order and quote by a reviewer listed for that order. Only offers whose latest such decision is a release are eligible. Choose a subset of eligible offers whose total quantity is as large as possible without exceeding budget. Use each offer at most once. Break ties by choosing fewer offers, then the lexicographically earliest sequence of original offer positions in increasing order.
Return only the JSON array [list of chosen quote IDs in offer order,total quantity]. The empty selection is [[],0].
```

Full task user message

```text
{"target":"K","through":9,"budget":10,"rights":[["K","Ira"],["X","Paz"]],"events":[["K","offer","A",6],["K","offer","B",5],["K","release","B","Ira"],["K","offer","C",5],["K","release","C","Ira"],["K","release","A","Ira"],["K","offer","D",10],["K","release","D","Paz"],["X","release","D","Ira"]]}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Events are chronological rows [order,kind,quote,detail]. An offer's detail is its integer quantity. A release or withdraw row's detail is the reviewer. Quote IDs are unique per order among offers. rights lists [order,reviewer] pairs. target is the requested order. through is the number of events to consider from the start. Match strings exactly.
Within the specified prefix, consider offers for the target order. For each, find its latest subsequent release or withdrawal for the same order and quote by a reviewer listed for that order. Only offers whose latest such decision is a release are eligible. Choose a subset of eligible offers whose total quantity is as large as possible without exceeding budget. Use each offer at most once. Break ties by choosing fewer offers, then the lexicographically earliest sequence of original offer positions in increasing order.
Return only the JSON array [list of chosen quote IDs in offer order,total quantity]. The empty selection is [[],0].
```

Raw model answer

```text
[["B","C"],10]
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 10470,
  "cached_input_tokens": 5888,
  "cache_write_input_tokens": 0,
  "output_tokens": 176,
  "reasoning_output_tokens": 162
}
```

[Original archive, line 20](../../results/s20-luna56-first-attempts.jsonl#L20)

### s20-below-budget-portfolio-notation-luna56
Expected answer

```json
[["V8", "L3"], 11]
```

Full task system message

```text
Events are chronological rows [order,kind,quote,detail]. An offer's detail is its integer quantity. A release or withdraw row's detail is the reviewer. Quote IDs are unique per order among offers. rights lists [order,reviewer] pairs. target is the requested order. through is the number of events to consider from the start. Match strings exactly.
PREFIX(n) takes the first n events. AFTER(q) lists later rows of that prefix with q's order and quote. LAST is in source order. An empty LAST never matches. | applies each step. SUBSETS enumerates selections without replacement, including empty. Rank keys apply left to right.
PREFIX(through) | WHERE order=target AND kind=offer AS q
| KEEP q IF LAST(AFTER(q) | WHERE kind IN {release,withdraw} AND [order,detail] IN rights).kind=release
| SUBSETS | WHERE sum(quantity)<=budget
| BEST(max sum(quantity), min count, lexicographic min sorted original offer positions)
Return only the JSON array [list of chosen quote IDs in offer order,total quantity]. The empty selection is [[],0].
```

Full task user message

```text
{"target":"K","through":11,"budget":13,"rights":[["K","Ira"],["X","Paz"]],"events":[["K","offer","V8",8],["K","offer","L3",3],["K","release","V8","Ira"],["K","release","L3","Ira"],["K","offer","L2",3],["K","release","L2","Ira"],["K","offer","X6",6],["K","release","X6","Ira"],["K","withdraw","X6","Ira"],["X","offer","T2",2],["X","release","T2","Paz"]]}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Events are chronological rows [order,kind,quote,detail]. An offer's detail is its integer quantity. A release or withdraw row's detail is the reviewer. Quote IDs are unique per order among offers. rights lists [order,reviewer] pairs. target is the requested order. through is the number of events to consider from the start. Match strings exactly.
PREFIX(n) takes the first n events. AFTER(q) lists later rows of that prefix with q's order and quote. LAST is in source order. An empty LAST never matches. | applies each step. SUBSETS enumerates selections without replacement, including empty. Rank keys apply left to right.
PREFIX(through) | WHERE order=target AND kind=offer AS q
| KEEP q IF LAST(AFTER(q) | WHERE kind IN {release,withdraw} AND [order,detail] IN rights).kind=release
| SUBSETS | WHERE sum(quantity)<=budget
| BEST(max sum(quantity), min count, lexicographic min sorted original offer positions)
Return only the JSON array [list of chosen quote IDs in offer order,total quantity]. The empty selection is [[],0].
```

Raw model answer

```text
[["V8","L3"],11]
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 10540,
  "cached_input_tokens": 5888,
  "cache_write_input_tokens": 0,
  "output_tokens": 321,
  "reasoning_output_tokens": 305
}
```

[Original archive, line 23](../../results/s20-luna56-first-attempts.jsonl#L23)

### s20-greedy-trap-portfolio-notation-luna56
Expected answer

```json
[["B", "C"], 10]
```

Full task system message

```text
Events are chronological rows [order,kind,quote,detail]. An offer's detail is its integer quantity. A release or withdraw row's detail is the reviewer. Quote IDs are unique per order among offers. rights lists [order,reviewer] pairs. target is the requested order. through is the number of events to consider from the start. Match strings exactly.
PREFIX(n) takes the first n events. AFTER(q) lists later rows of that prefix with q's order and quote. LAST is in source order. An empty LAST never matches. | applies each step. SUBSETS enumerates selections without replacement, including empty. Rank keys apply left to right.
PREFIX(through) | WHERE order=target AND kind=offer AS q
| KEEP q IF LAST(AFTER(q) | WHERE kind IN {release,withdraw} AND [order,detail] IN rights).kind=release
| SUBSETS | WHERE sum(quantity)<=budget
| BEST(max sum(quantity), min count, lexicographic min sorted original offer positions)
Return only the JSON array [list of chosen quote IDs in offer order,total quantity]. The empty selection is [[],0].
```

Full task user message

```text
{"target":"K","through":9,"budget":10,"rights":[["K","Ira"],["X","Paz"]],"events":[["K","offer","A",6],["K","offer","B",5],["K","release","B","Ira"],["K","offer","C",5],["K","release","C","Ira"],["K","release","A","Ira"],["K","offer","D",10],["K","release","D","Paz"],["X","release","D","Ira"]]}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Events are chronological rows [order,kind,quote,detail]. An offer's detail is its integer quantity. A release or withdraw row's detail is the reviewer. Quote IDs are unique per order among offers. rights lists [order,reviewer] pairs. target is the requested order. through is the number of events to consider from the start. Match strings exactly.
PREFIX(n) takes the first n events. AFTER(q) lists later rows of that prefix with q's order and quote. LAST is in source order. An empty LAST never matches. | applies each step. SUBSETS enumerates selections without replacement, including empty. Rank keys apply left to right.
PREFIX(through) | WHERE order=target AND kind=offer AS q
| KEEP q IF LAST(AFTER(q) | WHERE kind IN {release,withdraw} AND [order,detail] IN rights).kind=release
| SUBSETS | WHERE sum(quantity)<=budget
| BEST(max sum(quantity), min count, lexicographic min sorted original offer positions)
Return only the JSON array [list of chosen quote IDs in offer order,total quantity]. The empty selection is [[],0].
```

Raw model answer

```text
[["B","C"],10]
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 10508,
  "cached_input_tokens": 9728,
  "cache_write_input_tokens": 0,
  "output_tokens": 293,
  "reasoning_output_tokens": 279
}
```

[Original archive, line 28](../../results/s20-luna56-first-attempts.jsonl#L28)
