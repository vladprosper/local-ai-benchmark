# Five local models on one Mac

I tested five local models on an Apple M1 Pro with 16 GiB of memory. This worked example uses **75 recorded responses** from December 19, 2026. Each model saw five fictional tasks three times. The questions cover a revised invoice, two versions of a refund rule and two reference lookups.

[Back to the kit](../README.md) · [Questions and keys](../suite.json) · [Measured outputs](recorded.json) · [Fresh run comparison](../REPRODUCING.md#what-reproduced)

## Which job do you need done?

[Try these replies in the dashboard](https://vladprosper.github.io/local-ai-benchmark/). The chart below uses the original strict rules. The dashboard opens with flexible formatting so you can inspect the 12 additional replies that would pass.

![Trial results by task. Qwen3.5 9B passed six reference trials and one invoice trial. Qwen3.5 4B passed twice with a refund limit of $70 and Ministral 3 3B passed twice with a limit of $90.](trials.svg)

The customer asks for the same **$82 refund** in both cases. The only change in the business records is the automatic approval limit. The two tasks also use different sampling seeds, so we cannot attribute differences in the replies to the limit alone. Dollar signs are illustrative.

| Case | Refund requested | Approval limit | Expected action | Model with two full passes |
| --- | ---: | ---: | --- | --- |
| S1 | $82 | $70 | Send for director review | Qwen3.5 4B |
| S2 | $82 | $90 | Approve automatically | Ministral 3 3B |

The two models tied on refund passes, but they passed on different questions. A full pass also required the controlling policy code, the correct limit, the exact source IDs and the requested format.

Each cell below counts responses that passed every check. Median elapsed time covers all 15 responses for that model.

[Download the workload table (SVG)](benchmark.svg) · [View the speed plot (SVG)](model-plot.svg)

| Model | Reference | Refunds | Invoice | All tasks | Median |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3.5 4B | 0/6 | 2/6 | 0/3 | 2/15 | 0.95 s |
| Qwen3.5 9B | 6/6 | 0/6 | 1/3 | 7/15 | 1.12 s |
| Granite 4.1 3B | 0/6 | 0/6 | 0/3 | 0/15 | 0.43 s |
| Gemma 4 E2B | 0/6 | 0/6 | 0/3 | 0/15 | 0.35 s |
| Ministral 3 3B | 0/6 | 2/6 | 0/3 | 2/15 | 0.53 s |

On this small sample, Qwen3.5 9B merited a closer look for reference work. No model passed more than two of six refund trials. I would want stronger evidence before letting any of them act on a refund without review.

## Where did the responses fall short?

Each column is a separate count out of 15. Values and Sources count matches recognized by the [parser](../METHOD.md#scoring). A missed check can reflect an unexpected layout. A full pass requires all three checks on the same reply.

| Model | All three values | Exact source set | Format | Full pass |
| --- | ---: | ---: | ---: | ---: |
| Qwen3.5 4B | 7 | 11 | 3 | 2 |
| Qwen3.5 9B | 9 | 10 | 8 | 7 |
| Granite 4.1 3B | 6 | 3 | 2 | 0 |
| Gemma 4 E2B | 6 | 9 | 0 | 0 |
| Ministral 3 3B | 3 | 9 | 5 | 2 |

Gemma 4 E2B had the shortest median time. It produced six responses with the expected three values, yet none followed the full output format. If a person reads the answer, that formatting rule may be too strict. If a program needs to import it, the rule may be essential.

## What Granite got right

On the [shelf lookup, K2](../suite.json), an old note put the rope in a white bin. A proposed move to a green bin was still pending. The final shelf card, F2, gave the current location. IBM’s Granite 4.1 3B returned the same answer in all three trials.

```text
blue, D, 17 [F2]
```

The bin color, shelf, key number and source were all correct. The three responses took 399.6, 396.4 and 396.4 milliseconds. If I were looking for the rope, I could use that answer immediately. The automated workflow required `blue | D | 17 | [F2]`, so the format check failed each time.

Here is how the five models handled that one lookup. “Values and source” counts replies where the parser recognized all three values **and** the exact source set together. A full pass also requires the requested format. Times are medians for K2 alone.

| Model | Values and source | Full passes | Median time |
| --- | ---: | ---: | ---: |
| Qwen3.5 4B | 0/3 | 0/3 | 782.0 ms |
| Qwen3.5 9B | 3/3 | 3/3 | 1,060.1 ms |
| Granite 4.1 3B | 3/3 | 0/3 | 396.4 ms |
| Gemma 4 E2B | 3/3 | 0/3 | 306.2 ms |
| Ministral 3 3B | 0/3 | 0/3 | 414.7 ms |

For a person reading the result, I’d test Granite and Gemma on more lookups. For software importing the answer directly, I’d start with Qwen3.5 9B. Check the [original replies](recorded.json) before ruling out a model. For example, Qwen3.5 4B wrote `Blue, Shelf D, Key 17 | [F2]`. The extra labels kept the parser from recognizing the values.

Granite also returned the right vendor, lead and amount on all three invoice trials. It omitted the signed vendor change from its citations every time. That leaves a reviewer without the evidence for paying Orion.

## What happened when I changed the benchmark?

For research where I need to trace each fact to a source, **IBM’s Granite 4.1 3B is the first model I’d test**. In my earlier Fieldbook 2.0 benchmark, Granite paired five of six facts with the correct citations. Gemma came closest with three. Granite also led overall with 66.7/100.

For drafting and editing, I’d try Qwen3.5 9B and Gemma first. Both scored 12/20 across the two writing tasks, ahead of Granite at 10/20. The same five models took both parts of the test. The combined score gave 80 points to automated checks and 20 to writing.

![Earlier Fieldbook 2.0 results. Granite led on the combined score and correctly cited facts. The table below lists every model.](fieldbook-2.svg)

| Model | Automated /80 | Writing /20 | Overall /100 | Facts correctly cited /6 |
| --- | ---: | ---: | ---: | ---: |
| Granite 4.1 3B | 56.67 | 10 | 66.7 | 5 |
| Qwen3.5 9B | 46.11 | 12 | 58.1 | 1 |
| Gemma 4 E2B | 42.50 | 12 | 54.5 | 3 |
| Qwen3.5 4B | 45.28 | 6 | 51.3 | 1 |
| Ministral 3 3B | 21.39 | 6 | 27.4 | 0 |

These historical figures come from my December 19, 2026 Fieldbook 2.0 writing review. One reviewer scored two shuffled writing samples per model before revealing the model names. That reviewer had seen parts of the outputs during development. Each writing score out of five counted twice. The overall column is rounded to one decimal. Citation counts are shown separately.

The tasks and weights changed between studies. This chart documents the earlier results. The public kit reproduces the **Fieldbook 4.3 subset** above, so its 75 answers cannot regenerate the 2.0 scores.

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

Try the two [refund scenarios](#which-job-do-you-need-done) next. Qwen3.5 9B returned REVIEW as its first field in all six trials. That choice was correct three times. It never supplied all three required values correctly.

## What this table can support

These are three draws on each of five chosen tasks, including a related pair. A single result moves the invoice score by a third. The examples were selected after the larger study and rescored with this kit’s explicit acceptance rules. The original study used a broader benchmark, a different rubric and additional tasks. These figures describe only the included responses. Hardware, order, caching and model loading affect timing.

To check the counts, run `python3 bench.py demo` and select a workload. See [the method](../METHOD.md) for the exact parser and runtime settings.
