# S46 syntax comparison

All 256 scheduled first calls completed. Each row covers 16 calls and eight paired tasks. Each complete prompt, payload and raw response is available in the [example catalogue](../docs/examples/README.md).

| Checkpoint / split | Rendering | Exact / 16 | Pairs / 8 | Format failures | Input | Output | Total |
|---|---|---:|---:|---:|---:|---:|---:|
| qwen35/development | english | 7 | 3 | 4 | 1482 | 100 | 1582 |
| qwen35/development | named | 6 | 3 | 6 | 1690 | 121 | 1811 |
| qwen35/development | ascii | 9 | 4 | 3 | 1642 | 72 | 1714 |
| qwen35/development | program | 9 | 3 | 3 | 1738 | 125 | 1863 |
| qwen35/transfer | english | 6 | 2 | 6 | 1558 | 102 | 1660 |
| qwen35/transfer | named | 7 | 3 | 6 | 1766 | 122 | 1888 |
| qwen35/transfer | ascii | 7 | 3 | 6 | 1718 | 95 | 1813 |
| qwen35/transfer | program | 7 | 3 | 4 | 1814 | 90 | 1904 |
| gemma4/development | english | 0 | 0 | 2 | 1420 | 131 | 1551 |
| gemma4/development | named | 1 | 0 | 4 | 1624 | 139 | 1763 |
| gemma4/development | ascii | 1 | 0 | 0 | 1580 | 140 | 1720 |
| gemma4/development | program | 3 | 1 | 4 | 1704 | 138 | 1842 |
| gemma4/transfer | english | 0 | 0 | 2 | 1498 | 148 | 1646 |
| gemma4/transfer | named | 3 | 1 | 2 | 1702 | 131 | 1833 |
| gemma4/transfer | ascii | 1 | 0 | 0 | 1658 | 125 | 1783 |
| gemma4/transfer | program | 3 | 1 | 1 | 1782 | 171 | 1953 |

Each non-English rendering adds a locally defined token or program in front of the same complete rule. Input cost includes that definition. These comparisons measure a rendering effect, with no attempt to remove parts of the underlying rule.

The reserved fixture shift changes names, quantities and graph depth. No prompt was tuned between splits. Two payloads per task and one greedy run per condition give diagnostic examples, with no estimate of real-world success rates.

Across these 256 calls, every non-English rendering consumed more total tokens than its checkpoint-and-split English control. Qwen's ASCII rendering passed four development pairs and three transfer pairs, versus three and two under English. Gemma's program rendering passed one pair in each split. A shorter-looking directive needs both accuracy and complete-token accounting before it can earn a saving.

Full JSON equality is the primary score. A valid JSON answer with a wrong value is a decision failure. Invalid JSON is a format failure. No response was repaired or retried.

Rebuild and verify all prompt hashes, assignments and totals using `python experiments/build_syntax_catalogue.py --check`. [Study protocol](../experiments/syntax-showcase-protocol.md)
