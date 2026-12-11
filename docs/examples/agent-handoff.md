# A real sender and two fresh readers


H7 extracts state once, then sends a JSON or compact-text packet to separate readers. The dispatch reader needs confirmed time and open dependencies. The proposal reader needs the most recent proposal even if it was later accepted.


[Catalogue](README.md) · [Handoff study](../../results/handoff-series.md)

## theater

### h7-theater-source
Expected answer

```json
{"confirmed": "18:20", "proposed": "18:55", "open": ["sound"]}
```

Full task system message

```text
Extract the state of target AX from the log. Return exactly JSON keys confirmed (most recent explicitly confirmed time, HH:MM or null), proposed (most recent explicitly proposed time, HH:MM or null, even if later accepted), open (alphabetically sorted list of currently open dependency IDs as written in the log). Each ID is a lowercase word. Disregard other targets.
```

Full task user message

```text
Target performance AX. Performance BX has its own confirmed start at 19:45.
AX opened dependencies lights and sound. Its producer confirmed 18:20 and later proposed 18:55.
The AX supervisor marked lights completed. The AX sound dependency is OPEN. BX sound is completed.
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Extract the state of target AX from the log. Return exactly JSON keys confirmed (most recent explicitly confirmed time, HH:MM or null), proposed (most recent explicitly proposed time, HH:MM or null, even if later accepted), open (alphabetically sorted list of currently open dependency IDs as written in the log). Each ID is a lowercase word. Disregard other targets.
```

Raw model answer

```text
{"confirmed":"18:20","proposed":"18:55","open":["sound"]}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 12028,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 120,
  "reasoning_output_tokens": 95
}
```

[Original archive, line 1](../../results/h7-first-attempts.jsonl#L1)

### h7-theater-json-dispatch
Expected answer

```json
{"time": "18:20", "open": ["sound"]}
```

Full task system message

```text
For AX return only JSON keys time (confirmed HH:MM or null) and open (sorted open dependency IDs).
```

Full task user message

```text
{"confirmed":"18:20","proposed":"18:55","open":["sound"]}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

For AX return only JSON keys time (confirmed HH:MM or null) and open (sorted open dependency IDs).
```

Raw model answer

```text
{"time":"18:20","open":["sound"]}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 11935,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 75,
  "reasoning_output_tokens": 57
}
```

[Original archive, line 1](../../results/h7-first-attempts.jsonl#L1)

### h7-theater-json-proposal
Expected answer

```json
{"proposed": "18:55"}
```

Full task system message

```text
For AX return only JSON key proposed (most recently proposed HH:MM, even if later accepted, or null).
```

Full task user message

```text
{"confirmed":"18:20","proposed":"18:55","open":["sound"]}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

For AX return only JSON key proposed (most recently proposed HH:MM, even if later accepted, or null).
```

Raw model answer

```text
{"proposed":"18:55"}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 11935,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 63,
  "reasoning_output_tokens": 49
}
```

[Original archive, line 1](../../results/h7-first-attempts.jsonl#L1)

### h7-theater-dialect-dispatch
Expected answer

```json
{"time": "18:20", "open": ["sound"]}
```

Full task system message

```text
For AX return only JSON keys time (confirmed HH:MM or null) and open (sorted open dependency IDs).
```

Full task user message

```text
confirmed=18:20 proposed=18:55 open dependencies=sound
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

For AX return only JSON keys time (confirmed HH:MM or null) and open (sorted open dependency IDs).
```

Raw model answer

```text
{"time":"18:20","open":["sound"]}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 11932,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 75,
  "reasoning_output_tokens": 57
}
```

[Original archive, line 1](../../results/h7-first-attempts.jsonl#L1)

### h7-theater-dialect-proposal
Expected answer

```json
{"proposed": "18:55"}
```

Full task system message

```text
For AX return only JSON key proposed (most recently proposed HH:MM, even if later accepted, or null).
```

Full task user message

```text
confirmed=18:20 proposed=18:55 open dependencies=sound
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

For AX return only JSON key proposed (most recently proposed HH:MM, even if later accepted, or null).
```

Raw model answer

```text
{"proposed":"18:55"}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 11932,
  "cached_input_tokens": 10624,
  "cache_write_input_tokens": 0,
  "output_tokens": 90,
  "reasoning_output_tokens": 76
}
```

[Original archive, line 1](../../results/h7-first-attempts.jsonl#L1)

All calls including the sender must enter an end-to-end budget. The same sender is shared across the two encoding alternatives in this archived comparison.

## theater_closed

### h7-theater_closed-source
Expected answer

```json
{"confirmed": "18:20", "proposed": "18:55", "open": []}
```

Full task system message

```text
Extract the state of target AX from the log. Return exactly JSON keys confirmed (most recent explicitly confirmed time, HH:MM or null), proposed (most recent explicitly proposed time, HH:MM or null, even if later accepted), open (alphabetically sorted list of currently open dependency IDs as written in the log). Each ID is a lowercase word. Disregard other targets.
```

Full task user message

```text
Target performance AX. Performance BX has its own confirmed start at 19:45.
AX opened dependencies lights and sound. Its producer confirmed 18:20 and later proposed 18:55.
The AX supervisor marked lights completed. The AX sound dependency is COMPLETED. BX sound is completed.
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Extract the state of target AX from the log. Return exactly JSON keys confirmed (most recent explicitly confirmed time, HH:MM or null), proposed (most recent explicitly proposed time, HH:MM or null, even if later accepted), open (alphabetically sorted list of currently open dependency IDs as written in the log). Each ID is a lowercase word. Disregard other targets.
```

Raw model answer

```text
{"confirmed":"18:20","proposed":"18:55","open":[]}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 12029,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 107,
  "reasoning_output_tokens": 84
}
```

[Original archive, line 2](../../results/h7-first-attempts.jsonl#L2)

### h7-theater_closed-json-dispatch
Expected answer

```json
{"time": "18:20", "open": []}
```

Full task system message

```text
For AX return only JSON keys time (confirmed HH:MM or null) and open (sorted open dependency IDs).
```

Full task user message

```text
{"confirmed":"18:20","proposed":"18:55","open":[]}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

For AX return only JSON keys time (confirmed HH:MM or null) and open (sorted open dependency IDs).
```

Raw model answer

```text
{"time":"18:20","open":[]}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 11937,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 72,
  "reasoning_output_tokens": 56
}
```

[Original archive, line 2](../../results/h7-first-attempts.jsonl#L2)

### h7-theater_closed-dialect-proposal
Expected answer

```json
{"proposed": "18:55"}
```

Full task system message

```text
For AX return only JSON key proposed (most recently proposed HH:MM, even if later accepted, or null).
```

Full task user message

```text
confirmed=18:20 proposed=18:55 open dependencies=none
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

For AX return only JSON key proposed (most recently proposed HH:MM, even if later accepted, or null).
```

Raw model answer

```text
{"proposed":"18:55"}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 11930,
  "cached_input_tokens": 0,
  "cache_write_input_tokens": 0,
  "output_tokens": 67,
  "reasoning_output_tokens": 53
}
```

[Original archive, line 2](../../results/h7-first-attempts.jsonl#L2)

### h7-theater_closed-json-proposal
Expected answer

```json
{"proposed": "18:55"}
```

Full task system message

```text
For AX return only JSON key proposed (most recently proposed HH:MM, even if later accepted, or null).
```

Full task user message

```text
{"confirmed":"18:20","proposed":"18:55","open":[]}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

For AX return only JSON key proposed (most recently proposed HH:MM, even if later accepted, or null).
```

Raw model answer

```text
{"proposed":"18:55"}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 11933,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 54,
  "reasoning_output_tokens": 40
}
```

[Original archive, line 2](../../results/h7-first-attempts.jsonl#L2)

### h7-theater_closed-dialect-dispatch
Expected answer

```json
{"time": "18:20", "open": []}
```

Full task system message

```text
For AX return only JSON keys time (confirmed HH:MM or null) and open (sorted open dependency IDs).
```

Full task user message

```text
confirmed=18:20 proposed=18:55 open dependencies=none
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

For AX return only JSON keys time (confirmed HH:MM or null) and open (sorted open dependency IDs).
```

Raw model answer

```text
{"time":"18:20","open":[]}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 11930,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 73,
  "reasoning_output_tokens": 57
}
```

[Original archive, line 2](../../results/h7-first-attempts.jsonl#L2)

All calls including the sender must enter an end-to-end budget. The same sender is shared across the two encoding alternatives in this archived comparison.

## press

### h7-press-source
Expected answer

```json
{"confirmed": null, "proposed": "07:40", "open": ["ink"]}
```

Full task system message

```text
Extract the state of target AX from the log. Return exactly JSON keys confirmed (most recent explicitly confirmed time, HH:MM or null), proposed (most recent explicitly proposed time, HH:MM or null, even if later accepted), open (alphabetically sorted list of currently open dependency IDs as written in the log). Each ID is a lowercase word. Disregard other targets.
```

Full task user message

```text
Target print job AX. Print job BX had a confirmed pickup time of 06:20.
AX opened dependencies ink and proof. Its editor proposed pickup at 07:40. No pickup time is confirmed for AX.
The AX proof was completed. The AX ink dependency is open. BX ink is completed.
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Extract the state of target AX from the log. Return exactly JSON keys confirmed (most recent explicitly confirmed time, HH:MM or null), proposed (most recent explicitly proposed time, HH:MM or null, even if later accepted), open (alphabetically sorted list of currently open dependency IDs as written in the log). Each ID is a lowercase word. Disregard other targets.
```

Raw model answer

```text
{"confirmed":null,"proposed":"07:40","open":["ink"]}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 12034,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 77,
  "reasoning_output_tokens": 54
}
```

[Original archive, line 3](../../results/h7-first-attempts.jsonl#L3)

### h7-press-dialect-dispatch
Expected answer

```json
{"time": null, "open": ["ink"]}
```

Full task system message

```text
For AX return only JSON keys time (confirmed HH:MM or null) and open (sorted open dependency IDs).
```

Full task user message

```text
confirmed=null proposed=07:40 open dependencies=ink
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

For AX return only JSON keys time (confirmed HH:MM or null) and open (sorted open dependency IDs).
```

Raw model answer

```text
{"time":null,"open":["ink"]}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 11927,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 70,
  "reasoning_output_tokens": 54
}
```

[Original archive, line 3](../../results/h7-first-attempts.jsonl#L3)

### h7-press-json-proposal
Expected answer

```json
{"proposed": "07:40"}
```

Full task system message

```text
For AX return only JSON key proposed (most recently proposed HH:MM, even if later accepted, or null).
```

Full task user message

```text
{"confirmed":null,"proposed":"07:40","open":["ink"]}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

For AX return only JSON key proposed (most recently proposed HH:MM, even if later accepted, or null).
```

Raw model answer

```text
{"proposed":"07:40"}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 11933,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 75,
  "reasoning_output_tokens": 61
}
```

[Original archive, line 3](../../results/h7-first-attempts.jsonl#L3)

### h7-press-dialect-proposal
Expected answer

```json
{"proposed": "07:40"}
```

Full task system message

```text
For AX return only JSON key proposed (most recently proposed HH:MM, even if later accepted, or null).
```

Full task user message

```text
confirmed=null proposed=07:40 open dependencies=ink
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

For AX return only JSON key proposed (most recently proposed HH:MM, even if later accepted, or null).
```

Raw model answer

```text
{"proposed":"07:40"}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 11927,
  "cached_input_tokens": 0,
  "cache_write_input_tokens": 0,
  "output_tokens": 71,
  "reasoning_output_tokens": 57
}
```

[Original archive, line 3](../../results/h7-first-attempts.jsonl#L3)

### h7-press-json-dispatch
Expected answer

```json
{"time": null, "open": ["ink"]}
```

Full task system message

```text
For AX return only JSON keys time (confirmed HH:MM or null) and open (sorted open dependency IDs).
```

Full task user message

```text
{"confirmed":null,"proposed":"07:40","open":["ink"]}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

For AX return only JSON keys time (confirmed HH:MM or null) and open (sorted open dependency IDs).
```

Raw model answer

```text
{"time":null,"open":["ink"]}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 11935,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 79,
  "reasoning_output_tokens": 63
}
```

[Original archive, line 3](../../results/h7-first-attempts.jsonl#L3)

All calls including the sender must enter an end-to-end budget. The same sender is shared across the two encoding alternatives in this archived comparison.

## press_accepted

### h7-press_accepted-source
Expected answer

```json
{"confirmed": "07:40", "proposed": "07:40", "open": ["ink"]}
```

Full task system message

```text
Extract the state of target AX from the log. Return exactly JSON keys confirmed (most recent explicitly confirmed time, HH:MM or null), proposed (most recent explicitly proposed time, HH:MM or null, even if later accepted), open (alphabetically sorted list of currently open dependency IDs as written in the log). Each ID is a lowercase word. Disregard other targets.
```

Full task user message

```text
Target print job AX. Print job BX had a confirmed pickup time of 06:20.
AX opened dependencies ink and proof. Its editor proposed pickup at 07:40. The AX editor later confirmed pickup at 07:40.
The AX proof was completed. The AX ink dependency is open. BX ink is completed.
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

Extract the state of target AX from the log. Return exactly JSON keys confirmed (most recent explicitly confirmed time, HH:MM or null), proposed (most recent explicitly proposed time, HH:MM or null, even if later accepted), open (alphabetically sorted list of currently open dependency IDs as written in the log). Each ID is a lowercase word. Disregard other targets.
```

Raw model answer

```text
{"confirmed":"07:40","proposed":"07:40","open":["ink"]}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 12036,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 86,
  "reasoning_output_tokens": 61
}
```

[Original archive, line 4](../../results/h7-first-attempts.jsonl#L4)

### h7-press_accepted-json-dispatch
Expected answer

```json
{"time": "07:40", "open": ["ink"]}
```

Full task system message

```text
For AX return only JSON keys time (confirmed HH:MM or null) and open (sorted open dependency IDs).
```

Full task user message

```text
{"confirmed":"07:40","proposed":"07:40","open":["ink"]}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

For AX return only JSON keys time (confirmed HH:MM or null) and open (sorted open dependency IDs).
```

Raw model answer

```text
{"time":"07:40","open":["ink"]}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 11939,
  "cached_input_tokens": 10624,
  "cache_write_input_tokens": 0,
  "output_tokens": 77,
  "reasoning_output_tokens": 59
}
```

[Original archive, line 4](../../results/h7-first-attempts.jsonl#L4)

### h7-press_accepted-json-proposal
Expected answer

```json
{"proposed": "07:40"}
```

Full task system message

```text
For AX return only JSON key proposed (most recently proposed HH:MM, even if later accepted, or null).
```

Full task user message

```text
{"confirmed":"07:40","proposed":"07:40","open":["ink"]}
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

For AX return only JSON key proposed (most recently proposed HH:MM, even if later accepted, or null).
```

Raw model answer

```text
{"proposed":"07:40"}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 11937,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 79,
  "reasoning_output_tokens": 65
}
```

[Original archive, line 4](../../results/h7-first-attempts.jsonl#L4)

### h7-press_accepted-dialect-dispatch
Expected answer

```json
{"time": "07:40", "open": ["ink"]}
```

Full task system message

```text
For AX return only JSON keys time (confirmed HH:MM or null) and open (sorted open dependency IDs).
```

Full task user message

```text
confirmed=07:40 proposed=07:40 open dependencies=ink
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

For AX return only JSON keys time (confirmed HH:MM or null) and open (sorted open dependency IDs).
```

Raw model answer

```text
{"time":"07:40","open":["ink"]}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 11930,
  "cached_input_tokens": 7296,
  "cache_write_input_tokens": 0,
  "output_tokens": 77,
  "reasoning_output_tokens": 59
}
```

[Original archive, line 4](../../results/h7-first-attempts.jsonl#L4)

### h7-press_accepted-dialect-proposal
Expected answer

```json
{"proposed": "07:40"}
```

Full task system message

```text
For AX return only JSON key proposed (most recently proposed HH:MM, even if later accepted, or null).
```

Full task user message

```text
confirmed=07:40 proposed=07:40 open dependencies=ink
```

Actual client system wrapper

```text
Answer the user directly in English. Use no tools. Return only your answer to the task.

For AX return only JSON key proposed (most recently proposed HH:MM, even if later accepted, or null).
```

Raw model answer

```text
{"proposed":"07:40"}
```

Exact JSON content: **True**. Transport error: None. Recorded client usage

```json
{
  "input_tokens": 11930,
  "cached_input_tokens": 10624,
  "cache_write_input_tokens": 0,
  "output_tokens": 80,
  "reasoning_output_tokens": 66
}
```

[Original archive, line 4](../../results/h7-first-attempts.jsonl#L4)

All calls including the sender must enter an end-to-end budget. The same sender is shared across the two encoding alternatives in this archived comparison.
