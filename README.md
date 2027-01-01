# Local AI Benchmark

**Would you trust the same AI model to answer an employee's question and feed a business system?**

A person can often work around an awkwardly formatted answer. Software expecting specific fields may reject the very same reply. A correct invoice total supported by the wrong source is another problem altogether. The useful test is whether the reply meets the requirements of the job.

I tested five local models on five fictional tasks covering invoice reconciliation, refund decisions and reference lookups, three times each on an Apple M1 Pro with 16 GB of memory. Under the original requirements for values, exact source IDs and output format, just **11 of 75 replies passed**. Allowing other formats that the parser could still read increased that number to 23, with the answers unchanged.

One of the questions asked for the bin, shelf and key needed to find a rope. IBM Granite 4.1 3B gave the correct location and source in under 0.4 seconds on all three attempts. It used commas rather than the requested vertical bars, so every reply failed the original format check. A person could have found the rope immediately. Software requiring the original format would have rejected the reply.

[**Try the five-model dashboard (no setup) →**](https://vladprosper.github.io/local-ai-benchmark/) · [Replay offline](#try-it-offline) · [See results by job](examples/RESULTS.md) · [Download the kit](https://github.com/vladprosper/local-ai-benchmark/archive/refs/heads/main.zip)

[![Compare the five models. With the same recorded answers, accepting other formats increases the pass count from 11 to 23. Open the interactive dashboard.](examples/dashboard.svg)](https://vladprosper.github.io/local-ai-benchmark/)

The dashboard and offline kit use the 75 saved replies; neither needs an AI model running. The five fictional tasks make the differences easy to inspect, but are not sufficient to qualify any model for production work. The kit also lets you replace those tasks with your own synthetic acceptance tests and generate fresh replies from installed models.

## Try a decision in one minute

1. **Choose the reader.** The dashboard starts with exact source IDs required and flexible formatting. It accepts 23 of 75 saved replies. Select **Review changes** and filter by **Granite 4.1 3B** to see the shelf lookup.
2. **Require machine-readable output.** Choose **Use original rules**. With strict formatting, only 11 replies pass. You changed the acceptance criteria while keeping the answers fixed.
3. **Change the job.** Select **Refunds** under workload weights. On a phone, expand **Time, minimum score & weights** first. Under the original checks, Qwen3.5 9B passed all six reference trials and none of the refund trials. See [which models handled each refund](examples/RESULTS.md#which-job-do-you-need-done).

No installation or live inference is needed for the dashboard. To try your own work, [write a synthetic task and its answer key](METHOD.md#your-own-questions), then [run an installed model](#try-one-installed-model). [How scoring works](METHOD.md#interactive-dashboard)

**[Download the editable worksheet (Word)](https://raw.githubusercontent.com/vladprosper/local-ai-benchmark/main/worksheets/ai-acceptance-test.docx)** to set your acceptance criteria before comparing models. The one-page worksheet includes a worked invoice example, space for your own test and a log for each reply, including the time it takes a person to verify it.

**What qualified a model for a job?** In my Zenodo working paper, [*When the Highest-Scoring AI Fails the Acceptance Test*, v1.1](https://doi.org/10.5281/zenodo.25863272) ([original v1.0](https://doi.org/10.5281/zenodo.25528088)), I scored 360 replies to 24 tasks for six roles. Qwen3.5 9B led every ranking and failed a mandatory check for every role. This kit replays 75 replies to five of those tasks under its own pass criteria. It cannot reproduce the six rankings.

**Already comparing a replacement?** [AI Upgrade Lab](https://github.com/vladprosper/ai-upgrade-lab) shows which individual decisions change when two models tie and whether a checklist helps. It uses a separate set of 12 refund cases.

## Use the method in your AI agent

The free [Business AI Acceptance Benchmark skill](skills/business-ai-acceptance-benchmark/SKILL.md) helps you define role-specific acceptance criteria, build synthetic cases and audit model responses using the same evaluation principles. It is a guided workflow, not the deterministic runner below, and does not make model calls by default.

With the open-source Skills CLI:

```sh
npx skills add vladprosper/local-ai-benchmark --skill business-ai-acceptance-benchmark
````

The skill and the existing reproducible benchmark remain MIT-licensed. The skill's instructions are separate from the recorded experiment and its Zenodo archive.

## How fast were the five models?

The Fieldbook 4.3 sample covers two reference lookups, two refund decisions and one invoice. Each model tried each task three times on an Apple M1 Pro with 16 GB of memory. Compare speed alongside the pass counts for your workload.

![Gemma 4 E2B had the shortest median response time at 0.35 seconds. Qwen3.5 9B took 1.12 seconds and had the most full passes, seven of fifteen.](examples/model-plot.svg)

[Results by job](examples/RESULTS.md) · [All 75 trials](examples/trials.svg) · [How to reproduce the test](REPRODUCING.md) · [Method and scoring](METHOD.md)

## Choose the model for the job

**Checking sources.** In my [earlier Fieldbook 2.0 test](examples/RESULTS.md#what-happened-when-i-changed-the-benchmark), **Granite paired 5 of 6 facts with the right citations**. Gemma came closest with 3. On the two writing tasks in that same test, Gemma and Qwen3.5 9B each scored 12/20 to Granite’s 10/20.

**Feeding a software workflow.** On the [4.3 shelf lookup](examples/RESULTS.md#what-granite-got-right), Qwen3.5 9B met every requirement on all three attempts. Granite got the contents right each time but missed the format. The two benchmark suites used different tasks and scoring, so compare models within each suite.

The acceptance criteria depend on who uses the answer and which errors would make it unusable. The demo shows each reply and the checks it failed, so you can judge whether those checks fit your work.

## Start here

| Goal | Command | What you need |
| --- | --- | --- |
| Inspect the published answers in a browser | [Open the dashboard](https://vladprosper.github.io/local-ai-benchmark/) | No setup |
| Rescore the published answers offline | `python3 bench.py demo` | Python 3.10+ |
| Check installed builds | `python3 bench.py check` | Python and an idle local Ollama server with the [five pinned models](models.json) |
| Generate new answers | `python3 bench.py run` | Same setup as `check` |
| Rescore a completed run | `python3 bench.py replay runs/first` | Python and a completed live run at that path |

### Get the kit

[Download the ZIP](https://github.com/vladprosper/local-ai-benchmark/archive/refs/heads/main.zip), extract it and open a terminal in the folder containing `bench.py`. Or use Git.

```sh
git clone https://github.com/vladprosper/local-ai-benchmark.git
cd local-ai-benchmark
```

### Try it offline

Check the interpreter first. The demo uses only the Python standard library. It makes no model calls and needs no account or API key.

```sh
python3 --version
python3 bench.py demo
```

If the version is below 3.10, select a newer interpreter for every command. For example, use `python3.12 bench.py demo` if Python 3.12 is installed. On Windows, try `py -3.12` in place of `python3`.

**What to expect.** The terminal prints five model summaries and the path to a local `index.html`. Open it in a browser and follow **Explore the interactive dashboard**, or open the adjacent `dashboard.html` directly. Both work offline. Every new run and replay also gets its own standalone dashboard. Local reports include the answers and records, so keep them private.

The original report covers **75 recorded responses, including 11 full passes**. Values and Sources measure what the parser recognizes. Read the replies before treating a missed check as a reasoning error.

Select **Invoice** and expand **E3**. Compare Qwen3.5 9B’s first two replies.

```text
Orion | Ana | 494 | [L2,L3,L4]
Orion | Ana | 494 | [L2, L1, L4]
```

Both give the right vendor, project lead and invoice amount. Only the second cites the original record naming Ana. The first cites a withdrawn note naming Eva. Would your invoice workflow catch that difference?

## How it works on a Mac

![A Python runner sends each task to one local Ollama model at a time. Saved responses and fresh responses use the same scorer and report. The answer key goes only to the scorer.](examples/mac-architecture.svg)

The diagram shows the original Mac. You can replay the saved answers on another computer. [The reader test](REPRODUCING.md#what-reproduced) explains exactly what matched when I downloaded the kit and ran the five models again.

## Try one installed model

Use a dedicated, idle [Ollama](https://ollama.com/) instance. Use `ollama list` to find the exact local tag and substitute it below. The kit never downloads a model. Exploration mode accepts other builds and records their identifiers.

```sh
python3 bench.py check --models qwen3.5:4b-q4_K_M --explore
python3 bench.py run --models qwen3.5:4b-q4_K_M --explore --out runs/first
python3 bench.py replay runs/first
```

Add more tags after `--models` to compare them. The runner uses one model at a time. A model must accept the chat request, including `think=false`. The default is `127.0.0.1:11434`. Add `--port 11435` to both `check` and `run` if your server uses that port.

**Keep your runs private.** The manifest contains the full task set. The HTML includes source records and model replies. The default `runs/` and `private/` folders are ignored by Git. Review exports before sharing.

## Choose your next experiment

- [Reproduce the five-model comparison](REPRODUCING.md#run-all-five-models) and compare exact replies, individual checks and full passes with the demo.
- [Design your own tasks](METHOD.md#your-own-questions) by adapting a copy of [suite.json](suite.json). Define the acceptance criteria first.
- [Test prompt sensitivity](METHOD.md#optional-example-sensitivity-check) with `--probe`. This triples the number of requests.
- [Troubleshoot a run](REPRODUCING.md#troubleshooting) or use `python3 bench.py run --help` for all live options.

## Rebuild and test

```sh
python3 -m unittest discover -s tests
python3 figure.py
```

Tests use saved data and simulated Ollama responses. The figure script rebuilds the dashboard preview, workload table, speed plot and trial chart from [the 75 recorded replies](examples/recorded.json). The architecture diagram and historical Fieldbook 2.0 chart are separate static illustrations.

For contributors, `python3 dashboard.py` rebuilds only the public example data. Run `node --test tests/dashboard.test.js` to check the interactive scoring logic if you have Node.js 20 or newer. Using the dashboard does not require Node.js.

Vladimir Stojanovski · [The Sovereign AI Enterprise](https://thesovereignai.substack.com/) · Independent project · [MIT license](LICENSE)
