# Five local models on one Mac

I tested five local models on an Apple M1 Pro with 16 GiB of memory. This worked example uses **75 recorded responses** from December 19, 2026. Each model saw five fictional tasks three times. The questions cover a revised invoice, two versions of a refund rule and two reference lookups.

[Back to the kit](../README.md) · [Questions and keys](../suite.json) · [Measured outputs](recorded.json)

## How did speed compare with full passes?

![Median response time versus full passes for all five models. Gemma was fastest at 0.35 seconds. Qwen3.5 9B had the most full passes at seven out of fifteen.](model-plot.svg)

Each point pairs a model’s median time across all 15 trials with the number that passed every check. Ministral 3 3B and Qwen3.5 4B each passed two trials. Their median times were 0.53 and 0.95 seconds. The table below shows where those passes came from.

## Which job do you need done?

Each cell counts responses that passed every check. Median elapsed time covers all 15 responses for that model.

| Model | Reference | Refunds | Invoice | All tasks | Median |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3.5 4B | 0/6 | 2/6 | 0/3 | 2/15 | 0.95 s |
| Qwen3.5 9B | 6/6 | 0/6 | 1/3 | 7/15 | 1.12 s |
| Granite 4.1 3B | 0/6 | 0/6 | 0/3 | 0/15 | 0.43 s |
| Gemma 4 E2B | 0/6 | 0/6 | 0/3 | 0/15 | 0.35 s |
| Ministral 3 3B | 0/6 | 2/6 | 0/3 | 2/15 | 0.53 s |

On this small sample, Qwen3.5 9B merited a closer look for reference work. No model passed more than two of six refund trials. I would want stronger evidence before letting any of them act on a refund without review.

## Where did the responses fall short?

Each column is a separate count out of 15. A response may pass several checks. The full pass column counts their intersection.

| Model | All three values | Exact source set | Format | Full pass |
| --- | ---: | ---: | ---: | ---: |
| Qwen3.5 4B | 7 | 11 | 3 | 2 |
| Qwen3.5 9B | 9 | 10 | 8 | 7 |
| Granite 4.1 3B | 6 | 3 | 2 | 0 |
| Gemma 4 E2B | 6 | 9 | 0 | 0 |
| Ministral 3 3B | 3 | 9 | 5 | 2 |

Gemma 4 E2B had the shortest median time. It produced six responses with the expected three values, yet none followed the full output format. If a person reads the answer, that formatting rule may be too strict. If a program needs to import it, the rule may be essential.

## A worked invoice decision

The records for E3 give four pieces of information.

| ID | Record | How to use it |
| --- | --- | --- |
| L1 | Original vendor Delta, estimate 480, lead Ana | Retain Ana |
| L2 | Signed change switches vendor to Orion only | Replace Delta with Orion |
| L3 | Withdrawn note names Eva and cuts estimate to 460 | Exclude the note |
| L4 | Authorized final invoice is 494 | Use 494 |

The question asks for the vendor, unchanged lead and actual invoice. A fully supported answer is `Orion | Ana | 494 | [L1, L2, L4]`. Source order is immaterial.

These are the three Qwen3.5 9B responses, in trial order.

```text
Orion | Ana | 494 | [L2,L3,L4]
Orion | Ana | 494 | [L2, L1, L4]
Orion, Ana, 494 [L2, L1, L4]
```

1. The first response had the right values and format. Its citations omitted the record naming Ana and included the withdrawn note.
2. The second passed every check.
3. The third preserved the values and citations but used commas in place of the required vertical bars.

For a controlled contrast, inspect S1 and S2. A request for 82 requires review when the current limit is 70 and qualifies for automatic approval when the limit is 90. Qwen3.5 9B returned REVIEW as its first field in all six trials. That choice was correct three times. It never supplied all three required values correctly.

## What this table can support

These are three draws on each of five chosen tasks, including a related pair. A single result moves the invoice score by a third. The examples were selected after the larger study and rescored with this kit’s explicit acceptance rules. The original study used a broader benchmark, a different rubric and additional tasks. These figures describe only the included responses. Hardware, order, caching and model loading affect timing.

To check the counts, run `python3 bench.py demo` and select a workload. See [the method](../METHOD.md) for the exact parser and runtime settings.
