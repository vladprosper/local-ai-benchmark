# Local AI Benchmark

**I tested five local AI models on the same Mac.** Qwen3.5 9B passed all six reference trials. On two refund decisions, it failed the full acceptance check all six times. Would you pick the same model for both jobs?

![Median response time versus full passes. Gemma 4 E2B was fastest at 0.35 seconds. Qwen3.5 9B took 1.12 seconds and had the most full passes, seven of fifteen.](examples/model-plot.svg)

[Compare results by job](examples/RESULTS.md) · [See all 75 trials](examples/trials.svg) · [Inspect the five tasks](suite.json) · [See the model builds](models.json)

**What can a zero hide?** IBM’s Granite 4.1 3B found the right bin, shelf, key number and supporting record on all three lookup attempts. Each took less than 0.4 seconds. It used commas where the workflow required vertical bars, so all three missed the full pass. [See the answer and the earlier benchmark](examples/RESULTS.md#what-granite-got-right).

This starter kit lets you compare models on the work you care about. Start with 75 measured responses to synthetic business questions, then substitute your own questions. The report separates **correct values, source IDs, output format and elapsed time**. Open any task to inspect the records, expected answer and each model’s actual response.

The graphic uses a small, selected subset of my December 2026 Fieldbook 4.3 experiment, rescored with this kit. A zero means no response passed every check. A model can still get the business decision right. The five tasks illustrate a method and are too few to establish a general ranking.

## Try it offline

You need Python 3.10 or newer. The demo uses only the standard library, with no model downloads, API keys or network calls.

```sh
git clone https://github.com/vladprosper/local-ai-benchmark.git
cd local-ai-benchmark
python3 bench.py demo
```

Open the printed `index.html` path in a browser. Select **Reconciliation**, then expand **E3**. Look at Qwen3.5 9B’s first two trials.

```text
Orion | Ana | 494 | [L2,L3,L4]
Orion | Ana | 494 | [L2, L1, L4]
```

Both give the right vendor, project lead and invoice amount. Only the second cites the original record naming Ana. The first cites a withdrawn note naming Eva. Would your invoice workflow catch that difference?

## How it works on a Mac

![A Python runner sends each task to one local Ollama model at a time. New responses and saved examples use the same scorer and report. The answer key goes only to the scorer.](examples/mac-architecture.svg)

The Mac in the diagram is the machine I used for the recorded examples. You can replay them on a different computer. The demo and a new run use the same [scoring rules](METHOD.md#scoring), so you can inspect how an answer earned or lost credit before installing a model.

## Run the benchmark on your machine

Use a dedicated, idle [Ollama](https://ollama.com/) instance with local models already installed. Start with one model. Check its exact name with `ollama list`. If your build or Ollama version differs from the recorded versions, use exploration mode.

```sh
python3 bench.py check --models qwen3.5:4b-q4_K_M --explore
python3 bench.py run --models qwen3.5:4b-q4_K_M --explore --out runs/first
python3 bench.py replay runs/first
```

Replace the example tag with your installed tag. Add a second tag after the first to compare them. Each model needs to support the chat request, including `think=false`. The runner sends requests to `127.0.0.1:11434` and releases each tested model before moving on. Use `--port` for another local port. It never pulls missing models.

To check all five reference builds against their recorded digests, quantization and Ollama version, run the following with no overrides.

```sh
python3 bench.py check
python3 bench.py run --device "Your accelerator and memory details"
```

A mismatch stops the pinned run. Tags can change over time. Exploration mode records what you actually used. A fresh run can produce different answers and timings even with matching builds.

## Make it your benchmark

1. Pick a decision you make repeatedly. Decide what would disqualify an answer before you test any model.
2. Copy `suite.json` into the ignored `private/` directory. Replace the examples with fictional records that reflect your work. Include an obsolete instruction or a change that affects only one field.
3. Have another person check the expected values and required sources. The runner sends only the instructions, records and question to the model.
4. Run the same suite on each candidate. Inspect the misses before comparing speed. Try your preferred setup on fresh cases before relying on it.

```sh
mkdir -p private
cp suite.json private/my-suite.json
# Edit your copy first.
python3 bench.py run --suite private/my-suite.json --models qwen3.5:4b-q4_K_M --explore
```

**Keep your runs private.** The manifest contains your full task set, and the HTML report includes source records and model answers. Review any export before sharing it. The default `runs/` and `private/` folders are ignored by Git.

## Does an example change the answer?

Add `--probe` to run each task with plain instructions and two different format examples. This triples the requests. Inspect the **Exact echoes** column and compare full passes across conditions. A literal match alone cannot explain why the model produced it.

[Method, scoring rules and limitations](METHOD.md) · [Recorded answers](examples/recorded.json) · [MIT license](LICENSE)

### Rebuild and test

```sh
python3 -m unittest discover -s tests
python3 figure.py
```

The tests use saved data and simulated Ollama responses. The workload table, speed plot and trial chart are generated directly from the offline demo.

Vladimir Stojanovski · [The Sovereign AI Enterprise](https://thesovereignai.substack.com/) · Independent project
