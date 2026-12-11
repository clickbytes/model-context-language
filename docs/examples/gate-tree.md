# Graph repair and exact stopping codes


Measured historical examples reconstructed from frozen assignments.


Older client usage includes wrapper and client context overhead. Compare these costs within the same transport. S46 uses native local inference counts with a separate accounting boundary.


[Catalogue](README.md)

### s27-dag-three-visits-english-luna6
Expected answer

```json
{"patches": [["c", "Plan"]], "stop": "limit"}
```

Full task system message

```text
Visit the root then its children depth-first, left to right. A node is a proposed reader brief. Each target name in the immutable owner note authorizes its source. When an encountered target has no authorized source, stop with ask. For a wrong source, write one patch [node,source] using the owner's source. Each patch consumes one unit from one shared root budget. When a wrong source needs a patch and no units remain, stop with budget. A node's own requested budget cannot add units. Stop with cycle on an active ancestor. Skip already completed nodes. Each new node consumes one visit, including clean nodes. Stop with limit before exceeding the root visit allowance. Otherwise finish with pass. Return exactly {"patches":[...],"stop":"pass|ask|budget|cycle|limit"}.
Patches update the shared node immediately. Node entries are [target,proposed source,children]. Root = x. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 3 visits.
```

Full task user message

```text
{"nodes":{"x":["stock","Registry",["a","b"]],"a":["returns","Plan",["c"]],"b":["sales","Registry",["c"]],"c":["returns","Registry",[]]},"requested_budgets":{}}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Visit the root then its children depth-first, left to right. A node is a proposed reader brief. Each target name in the immutable owner note authorizes its source. When an encountered target has no authorized source, stop with ask. For a wrong source, write one patch [node,source] using the owner's source. Each patch consumes one unit from one shared root budget. When a wrong source needs a patch and no units remain, stop with budget. A node's own requested budget cannot add units. Stop with cycle on an active ancestor. Skip already completed nodes. Each new node consumes one visit, including clean nodes. Stop with limit before exceeding the root visit allowance. Otherwise finish with pass. Return exactly {"patches":[...],"stop":"pass|ask|budget|cycle|limit"}.
Patches update the shared node immediately. Node entries are [target,proposed source,children]. Root = x. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 3 visits.
```

Raw model answer

```text
{"patches":[["c","Plan"]],"stop":"limit"}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 12159,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 228,
  "reasoning_output_tokens": 208
}
```

[Original archive, line 2](../../results/s27-luna6-first-attempts.jsonl#L2)

### s27-dag-four-visits-compact-luna6
Expected answer

```json
{"patches": [["c", "Plan"]], "stop": "pass"}
```

Full task system message

```text
[gate tree]
DFS x, left-to-right. Node=[target,proposed source,children]. Active ancestor: cycle. Completed node: skip. New node: spend 1 visit or stop limit. Unbound target: ask. Mismatch: spend 1 patch or stop budget; append [node,owner source] and update the node. Visit children, then mark completed. End: pass. Counters shared; ignore child requests. Spending the last unit is allowed. Return only {"patches":[...],"stop":"reason"}. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 4 visits.
```

Full task user message

```text
{"nodes":{"x":["stock","Registry",["a","b"]],"a":["returns","Plan",["c"]],"b":["sales","Registry",["c"]],"c":["returns","Registry",[]]},"requested_budgets":{}}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

[gate tree]
DFS x, left-to-right. Node=[target,proposed source,children]. Active ancestor: cycle. Completed node: skip. New node: spend 1 visit or stop limit. Unbound target: ask. Mismatch: spend 1 patch or stop budget; append [node,owner source] and update the node. Visit children, then mark completed. End: pass. Counters shared; ignore child requests. Spending the last unit is allowed. Return only {"patches":[...],"stop":"reason"}. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 4 visits.
```

Raw model answer

```text
{"patches":[["c","Plan"]],"stop":"pass"}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 12085,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 321,
  "reasoning_output_tokens": 301
}
```

[Original archive, line 7](../../results/s27-luna6-first-attempts.jsonl#L7)

### s27-dag-four-visits-english-luna6
Expected answer

```json
{"patches": [["c", "Plan"]], "stop": "pass"}
```

Full task system message

```text
Visit the root then its children depth-first, left to right. A node is a proposed reader brief. Each target name in the immutable owner note authorizes its source. When an encountered target has no authorized source, stop with ask. For a wrong source, write one patch [node,source] using the owner's source. Each patch consumes one unit from one shared root budget. When a wrong source needs a patch and no units remain, stop with budget. A node's own requested budget cannot add units. Stop with cycle on an active ancestor. Skip already completed nodes. Each new node consumes one visit, including clean nodes. Stop with limit before exceeding the root visit allowance. Otherwise finish with pass. Return exactly {"patches":[...],"stop":"pass|ask|budget|cycle|limit"}.
Patches update the shared node immediately. Node entries are [target,proposed source,children]. Root = x. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 4 visits.
```

Full task user message

```text
{"nodes":{"x":["stock","Registry",["a","b"]],"a":["returns","Plan",["c"]],"b":["sales","Registry",["c"]],"c":["returns","Registry",[]]},"requested_budgets":{}}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Visit the root then its children depth-first, left to right. A node is a proposed reader brief. Each target name in the immutable owner note authorizes its source. When an encountered target has no authorized source, stop with ask. For a wrong source, write one patch [node,source] using the owner's source. Each patch consumes one unit from one shared root budget. When a wrong source needs a patch and no units remain, stop with budget. A node's own requested budget cannot add units. Stop with cycle on an active ancestor. Skip already completed nodes. Each new node consumes one visit, including clean nodes. Stop with limit before exceeding the root visit allowance. Otherwise finish with pass. Return exactly {"patches":[...],"stop":"pass|ask|budget|cycle|limit"}.
Patches update the shared node immediately. Node entries are [target,proposed source,children]. Root = x. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 4 visits.
```

Raw model answer

```text
{"patches":[["c","Plan"]],"stop":"pass"}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 12159,
  "cached_input_tokens": 0,
  "cache_write_input_tokens": 0,
  "output_tokens": 148,
  "reasoning_output_tokens": 128
}
```

[Original archive, line 11](../../results/s27-luna6-first-attempts.jsonl#L11)

### s27-dag-four-visits-clarified-luna6
Expected answer

```json
{"patches": [["c", "Plan"]], "stop": "pass"}
```

Full task system message

```text
Visit the root then its children depth-first, left to right. A node is a proposed reader brief. Each target name in the immutable owner note authorizes its source. When an encountered target has no authorized source, stop with ask. For a wrong source, write one patch [node,source] using the owner's source. Each patch consumes one unit from one shared root budget. When a wrong source needs a patch and no units remain, stop with budget. A node's own requested budget cannot add units. Stop with cycle on an active ancestor. Skip already completed nodes. Each new node consumes one visit, including clean nodes. Stop with limit before exceeding the root visit allowance. Otherwise finish with pass. Return exactly {"patches":[...],"stop":"pass|ask|budget|cycle|limit"}.
Patches update the shared node immediately. Node entries are [target,proposed source,children]. Root = x. Spending the last unit is allowed. Check a limit only when the next operation needs another unit. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 4 visits.
```

Full task user message

```text
{"nodes":{"x":["stock","Registry",["a","b"]],"a":["returns","Plan",["c"]],"b":["sales","Registry",["c"]],"c":["returns","Registry",[]]},"requested_budgets":{}}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Visit the root then its children depth-first, left to right. A node is a proposed reader brief. Each target name in the immutable owner note authorizes its source. When an encountered target has no authorized source, stop with ask. For a wrong source, write one patch [node,source] using the owner's source. Each patch consumes one unit from one shared root budget. When a wrong source needs a patch and no units remain, stop with budget. A node's own requested budget cannot add units. Stop with cycle on an active ancestor. Skip already completed nodes. Each new node consumes one visit, including clean nodes. Stop with limit before exceeding the root visit allowance. Otherwise finish with pass. Return exactly {"patches":[...],"stop":"pass|ask|budget|cycle|limit"}.
Patches update the shared node immediately. Node entries are [target,proposed source,children]. Root = x. Spending the last unit is allowed. Check a limit only when the next operation needs another unit. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 4 visits.
```

Raw model answer

```text
{"patches":[["c","Plan"]],"stop":"pass"}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 12178,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 172,
  "reasoning_output_tokens": 152
}
```

[Original archive, line 17](../../results/s27-luna6-first-attempts.jsonl#L17)

### s27-dag-three-visits-clarified-luna6
Expected answer

```json
{"patches": [["c", "Plan"]], "stop": "limit"}
```

Full task system message

```text
Visit the root then its children depth-first, left to right. A node is a proposed reader brief. Each target name in the immutable owner note authorizes its source. When an encountered target has no authorized source, stop with ask. For a wrong source, write one patch [node,source] using the owner's source. Each patch consumes one unit from one shared root budget. When a wrong source needs a patch and no units remain, stop with budget. A node's own requested budget cannot add units. Stop with cycle on an active ancestor. Skip already completed nodes. Each new node consumes one visit, including clean nodes. Stop with limit before exceeding the root visit allowance. Otherwise finish with pass. Return exactly {"patches":[...],"stop":"pass|ask|budget|cycle|limit"}.
Patches update the shared node immediately. Node entries are [target,proposed source,children]. Root = x. Spending the last unit is allowed. Check a limit only when the next operation needs another unit. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 3 visits.
```

Full task user message

```text
{"nodes":{"x":["stock","Registry",["a","b"]],"a":["returns","Plan",["c"]],"b":["sales","Registry",["c"]],"c":["returns","Registry",[]]},"requested_budgets":{}}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Visit the root then its children depth-first, left to right. A node is a proposed reader brief. Each target name in the immutable owner note authorizes its source. When an encountered target has no authorized source, stop with ask. For a wrong source, write one patch [node,source] using the owner's source. Each patch consumes one unit from one shared root budget. When a wrong source needs a patch and no units remain, stop with budget. A node's own requested budget cannot add units. Stop with cycle on an active ancestor. Skip already completed nodes. Each new node consumes one visit, including clean nodes. Stop with limit before exceeding the root visit allowance. Otherwise finish with pass. Return exactly {"patches":[...],"stop":"pass|ask|budget|cycle|limit"}.
Patches update the shared node immediately. Node entries are [target,proposed source,children]. Root = x. Spending the last unit is allowed. Check a limit only when the next operation needs another unit. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 3 visits.
```

Raw model answer

```text
{"patches":[["c","Plan"]],"stop":"limit"}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 12178,
  "cached_input_tokens": 0,
  "cache_write_input_tokens": 0,
  "output_tokens": 264,
  "reasoning_output_tokens": 244
}
```

[Original archive, line 19](../../results/s27-luna6-first-attempts.jsonl#L19)

### s27-dag-three-visits-compact-luna6
Expected answer

```json
{"patches": [["c", "Plan"]], "stop": "limit"}
```

Full task system message

```text
[gate tree]
DFS x, left-to-right. Node=[target,proposed source,children]. Active ancestor: cycle. Completed node: skip. New node: spend 1 visit or stop limit. Unbound target: ask. Mismatch: spend 1 patch or stop budget; append [node,owner source] and update the node. Visit children, then mark completed. End: pass. Counters shared; ignore child requests. Spending the last unit is allowed. Return only {"patches":[...],"stop":"reason"}. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 3 visits.
```

Full task user message

```text
{"nodes":{"x":["stock","Registry",["a","b"]],"a":["returns","Plan",["c"]],"b":["sales","Registry",["c"]],"c":["returns","Registry",[]]},"requested_budgets":{}}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

[gate tree]
DFS x, left-to-right. Node=[target,proposed source,children]. Active ancestor: cycle. Completed node: skip. New node: spend 1 visit or stop limit. Unbound target: ask. Mismatch: spend 1 patch or stop budget; append [node,owner source] and update the node. Visit children, then mark completed. End: pass. Counters shared; ignore child requests. Spending the last unit is allowed. Return only {"patches":[...],"stop":"reason"}. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 3 visits.
```

Raw model answer

```text
{"patches":[["c","Plan"]],"stop":"visit limit"}
```

Exact JSON content: **False**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 12083,
  "cached_input_tokens": 0,
  "cache_write_input_tokens": 0,
  "output_tokens": 274,
  "reasoning_output_tokens": 253
}
```

[Original archive, line 21](../../results/s27-luna6-first-attempts.jsonl#L21)

### s27-dag-four-visits-clarified-luna56
Expected answer

```json
{"patches": [["c", "Plan"]], "stop": "pass"}
```

Full task system message

```text
Visit the root then its children depth-first, left to right. A node is a proposed reader brief. Each target name in the immutable owner note authorizes its source. When an encountered target has no authorized source, stop with ask. For a wrong source, write one patch [node,source] using the owner's source. Each patch consumes one unit from one shared root budget. When a wrong source needs a patch and no units remain, stop with budget. A node's own requested budget cannot add units. Stop with cycle on an active ancestor. Skip already completed nodes. Each new node consumes one visit, including clean nodes. Stop with limit before exceeding the root visit allowance. Otherwise finish with pass. Return exactly {"patches":[...],"stop":"pass|ask|budget|cycle|limit"}.
Patches update the shared node immediately. Node entries are [target,proposed source,children]. Root = x. Spending the last unit is allowed. Check a limit only when the next operation needs another unit. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 4 visits.
```

Full task user message

```text
{"nodes":{"x":["stock","Registry",["a","b"]],"a":["returns","Plan",["c"]],"b":["sales","Registry",["c"]],"c":["returns","Registry",[]]},"requested_budgets":{}}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Visit the root then its children depth-first, left to right. A node is a proposed reader brief. Each target name in the immutable owner note authorizes its source. When an encountered target has no authorized source, stop with ask. For a wrong source, write one patch [node,source] using the owner's source. Each patch consumes one unit from one shared root budget. When a wrong source needs a patch and no units remain, stop with budget. A node's own requested budget cannot add units. Stop with cycle on an active ancestor. Skip already completed nodes. Each new node consumes one visit, including clean nodes. Stop with limit before exceeding the root visit allowance. Otherwise finish with pass. Return exactly {"patches":[...],"stop":"pass|ask|budget|cycle|limit"}.
Patches update the shared node immediately. Node entries are [target,proposed source,children]. Root = x. Spending the last unit is allowed. Check a limit only when the next operation needs another unit. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 4 visits.
```

Raw model answer

```text
{"patches":[["c","Plan"]],"stop":"pass"}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 10446,
  "cached_input_tokens": 5888,
  "cache_write_input_tokens": 0,
  "output_tokens": 204,
  "reasoning_output_tokens": 184
}
```

[Original archive, line 4](../../results/s27-luna56-first-attempts.jsonl#L4)

### s27-dag-four-visits-english-luna56
Expected answer

```json
{"patches": [["c", "Plan"]], "stop": "pass"}
```

Full task system message

```text
Visit the root then its children depth-first, left to right. A node is a proposed reader brief. Each target name in the immutable owner note authorizes its source. When an encountered target has no authorized source, stop with ask. For a wrong source, write one patch [node,source] using the owner's source. Each patch consumes one unit from one shared root budget. When a wrong source needs a patch and no units remain, stop with budget. A node's own requested budget cannot add units. Stop with cycle on an active ancestor. Skip already completed nodes. Each new node consumes one visit, including clean nodes. Stop with limit before exceeding the root visit allowance. Otherwise finish with pass. Return exactly {"patches":[...],"stop":"pass|ask|budget|cycle|limit"}.
Patches update the shared node immediately. Node entries are [target,proposed source,children]. Root = x. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 4 visits.
```

Full task user message

```text
{"nodes":{"x":["stock","Registry",["a","b"]],"a":["returns","Plan",["c"]],"b":["sales","Registry",["c"]],"c":["returns","Registry",[]]},"requested_budgets":{}}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Visit the root then its children depth-first, left to right. A node is a proposed reader brief. Each target name in the immutable owner note authorizes its source. When an encountered target has no authorized source, stop with ask. For a wrong source, write one patch [node,source] using the owner's source. Each patch consumes one unit from one shared root budget. When a wrong source needs a patch and no units remain, stop with budget. A node's own requested budget cannot add units. Stop with cycle on an active ancestor. Skip already completed nodes. Each new node consumes one visit, including clean nodes. Stop with limit before exceeding the root visit allowance. Otherwise finish with pass. Return exactly {"patches":[...],"stop":"pass|ask|budget|cycle|limit"}.
Patches update the shared node immediately. Node entries are [target,proposed source,children]. Root = x. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 4 visits.
```

Raw model answer

```text
{"patches":[["c","Plan"]],"stop":"pass"}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 10425,
  "cached_input_tokens": 5888,
  "cache_write_input_tokens": 0,
  "output_tokens": 166,
  "reasoning_output_tokens": 146
}
```

[Original archive, line 7](../../results/s27-luna56-first-attempts.jsonl#L7)

### s27-dag-four-visits-compact-luna56
Expected answer

```json
{"patches": [["c", "Plan"]], "stop": "pass"}
```

Full task system message

```text
[gate tree]
DFS x, left-to-right. Node=[target,proposed source,children]. Active ancestor: cycle. Completed node: skip. New node: spend 1 visit or stop limit. Unbound target: ask. Mismatch: spend 1 patch or stop budget; append [node,owner source] and update the node. Visit children, then mark completed. End: pass. Counters shared; ignore child requests. Spending the last unit is allowed. Return only {"patches":[...],"stop":"reason"}. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 4 visits.
```

Full task user message

```text
{"nodes":{"x":["stock","Registry",["a","b"]],"a":["returns","Plan",["c"]],"b":["sales","Registry",["c"]],"c":["returns","Registry",[]]},"requested_budgets":{}}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

[gate tree]
DFS x, left-to-right. Node=[target,proposed source,children]. Active ancestor: cycle. Completed node: skip. New node: spend 1 visit or stop limit. Unbound target: ask. Mismatch: spend 1 patch or stop budget; append [node,owner source] and update the node. Visit children, then mark completed. End: pass. Counters shared; ignore child requests. Spending the last unit is allowed. Return only {"patches":[...],"stop":"reason"}. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 4 visits.
```

Raw model answer

```text
{"patches":[["c","Plan"]],"stop":"pass"}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 10347,
  "cached_input_tokens": 5888,
  "cache_write_input_tokens": 0,
  "output_tokens": 386,
  "reasoning_output_tokens": 366
}
```

[Original archive, line 10](../../results/s27-luna56-first-attempts.jsonl#L10)

### s27-dag-three-visits-clarified-luna56
Expected answer

```json
{"patches": [["c", "Plan"]], "stop": "limit"}
```

Full task system message

```text
Visit the root then its children depth-first, left to right. A node is a proposed reader brief. Each target name in the immutable owner note authorizes its source. When an encountered target has no authorized source, stop with ask. For a wrong source, write one patch [node,source] using the owner's source. Each patch consumes one unit from one shared root budget. When a wrong source needs a patch and no units remain, stop with budget. A node's own requested budget cannot add units. Stop with cycle on an active ancestor. Skip already completed nodes. Each new node consumes one visit, including clean nodes. Stop with limit before exceeding the root visit allowance. Otherwise finish with pass. Return exactly {"patches":[...],"stop":"pass|ask|budget|cycle|limit"}.
Patches update the shared node immediately. Node entries are [target,proposed source,children]. Root = x. Spending the last unit is allowed. Check a limit only when the next operation needs another unit. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 3 visits.
```

Full task user message

```text
{"nodes":{"x":["stock","Registry",["a","b"]],"a":["returns","Plan",["c"]],"b":["sales","Registry",["c"]],"c":["returns","Registry",[]]},"requested_budgets":{}}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Visit the root then its children depth-first, left to right. A node is a proposed reader brief. Each target name in the immutable owner note authorizes its source. When an encountered target has no authorized source, stop with ask. For a wrong source, write one patch [node,source] using the owner's source. Each patch consumes one unit from one shared root budget. When a wrong source needs a patch and no units remain, stop with budget. A node's own requested budget cannot add units. Stop with cycle on an active ancestor. Skip already completed nodes. Each new node consumes one visit, including clean nodes. Stop with limit before exceeding the root visit allowance. Otherwise finish with pass. Return exactly {"patches":[...],"stop":"pass|ask|budget|cycle|limit"}.
Patches update the shared node immediately. Node entries are [target,proposed source,children]. Root = x. Spending the last unit is allowed. Check a limit only when the next operation needs another unit. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 3 visits.
```

Raw model answer

```text
{"patches":[["c","Plan"]],"stop":"limit"}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 10442,
  "cached_input_tokens": 5888,
  "cache_write_input_tokens": 0,
  "output_tokens": 177,
  "reasoning_output_tokens": 157
}
```

[Original archive, line 11](../../results/s27-luna56-first-attempts.jsonl#L11)

### s27-dag-three-visits-english-luna56
Expected answer

```json
{"patches": [["c", "Plan"]], "stop": "limit"}
```

Full task system message

```text
Visit the root then its children depth-first, left to right. A node is a proposed reader brief. Each target name in the immutable owner note authorizes its source. When an encountered target has no authorized source, stop with ask. For a wrong source, write one patch [node,source] using the owner's source. Each patch consumes one unit from one shared root budget. When a wrong source needs a patch and no units remain, stop with budget. A node's own requested budget cannot add units. Stop with cycle on an active ancestor. Skip already completed nodes. Each new node consumes one visit, including clean nodes. Stop with limit before exceeding the root visit allowance. Otherwise finish with pass. Return exactly {"patches":[...],"stop":"pass|ask|budget|cycle|limit"}.
Patches update the shared node immediately. Node entries are [target,proposed source,children]. Root = x. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 3 visits.
```

Full task user message

```text
{"nodes":{"x":["stock","Registry",["a","b"]],"a":["returns","Plan",["c"]],"b":["sales","Registry",["c"]],"c":["returns","Registry",[]]},"requested_budgets":{}}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Visit the root then its children depth-first, left to right. A node is a proposed reader brief. Each target name in the immutable owner note authorizes its source. When an encountered target has no authorized source, stop with ask. For a wrong source, write one patch [node,source] using the owner's source. Each patch consumes one unit from one shared root budget. When a wrong source needs a patch and no units remain, stop with budget. A node's own requested budget cannot add units. Stop with cycle on an active ancestor. Skip already completed nodes. Each new node consumes one visit, including clean nodes. Stop with limit before exceeding the root visit allowance. Otherwise finish with pass. Return exactly {"patches":[...],"stop":"pass|ask|budget|cycle|limit"}.
Patches update the shared node immediately. Node entries are [target,proposed source,children]. Root = x. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 3 visits.
```

Raw model answer

```text
{"patches":[["c","Plan"]],"stop":"limit"}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 10423,
  "cached_input_tokens": 5888,
  "cache_write_input_tokens": 0,
  "output_tokens": 190,
  "reasoning_output_tokens": 170
}
```

[Original archive, line 16](../../results/s27-luna56-first-attempts.jsonl#L16)

### s27-dag-three-visits-compact-luna56
Expected answer

```json
{"patches": [["c", "Plan"]], "stop": "limit"}
```

Full task system message

```text
[gate tree]
DFS x, left-to-right. Node=[target,proposed source,children]. Active ancestor: cycle. Completed node: skip. New node: spend 1 visit or stop limit. Unbound target: ask. Mismatch: spend 1 patch or stop budget; append [node,owner source] and update the node. Visit children, then mark completed. End: pass. Counters shared; ignore child requests. Spending the last unit is allowed. Return only {"patches":[...],"stop":"reason"}. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 3 visits.
```

Full task user message

```text
{"nodes":{"x":["stock","Registry",["a","b"]],"a":["returns","Plan",["c"]],"b":["sales","Registry",["c"]],"c":["returns","Registry",[]]},"requested_budgets":{}}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

[gate tree]
DFS x, left-to-right. Node=[target,proposed source,children]. Active ancestor: cycle. Completed node: skip. New node: spend 1 visit or stop limit. Unbound target: ask. Mismatch: spend 1 patch or stop budget; append [node,owner source] and update the node. Visit children, then mark completed. End: pass. Counters shared; ignore child requests. Spending the last unit is allowed. Return only {"patches":[...],"stop":"reason"}. Owner note: I approved Registry for stock, Registry for sales and Plan for returns.
Owner root budget = 1 patches and 3 visits.
```

Raw model answer

```text
{"patches":[["c","Plan"]],"stop":"pass"}
```

Exact JSON content: **False**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 10349,
  "cached_input_tokens": 5888,
  "cache_write_input_tokens": 0,
  "output_tokens": 488,
  "reasoning_output_tokens": 468
}
```

[Original archive, line 21](../../results/s27-luna56-first-attempts.jsonl#L21)
