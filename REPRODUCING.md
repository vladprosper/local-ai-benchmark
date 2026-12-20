# Reproduce the benchmark

[Get the kit](README.md#get-the-kit) · [Read the scoring rules](METHOD.md#scoring) · [Inspect the published results](examples/RESULTS.md)

Use the current kit for the commands below. For an offline check, stop after the first section. Generating new answers requires the five local builds.

## Check the saved example

From the directory containing `bench.py`, run these commands with Python 3.10 or newer.

```sh
python3 --version
python3 -m unittest discover -s tests
python3 bench.py demo
python3 figure.py
```

The demo should show five models with 15 responses each. Look for **11 full passes** in total. The tests compare the four generated figures with the saved SVGs. If you cloned the project, `git diff -- examples` should show no changes after regeneration on a clean checkout.

Open `dashboard.html` next to the report. With all three weights at 1 and strict format off, look for **23 accepted replies**. Select **Review changes** to see the 12 extra replies. Enable strict format to return to 11. Check [the dashboard rules](METHOD.md#interactive-dashboard) before interpreting any changes. The standalone version works without a server.

The demo scores the existing extract. To see whether a model will produce the same text today, capture a fresh run.

## Run all five models

Start an idle local Ollama server. Check the exact model names, digests, quantization and runtime in [models.json](models.json). The reference machine was an Apple M1 Pro with 16 GiB of RAM. Close heavy workloads and watch memory pressure. The five models run sequentially. The runner checks residency but does not manage system memory pressure or swap.

```sh
python3 bench.py check
python3 bench.py run --out runs/five
python3 bench.py replay runs/five --compare-demo --out runs/compared
```

Use a new output directory each time. The default port is 11434. If your server uses another port, append the same `--port` value to `check` and `run`. Replay is offline. You can also append a hardware note such as `--device "Apple M1 Pro, 16 GiB unified memory"` to `run`.

A full standard run makes 75 requests. Each uses the same question, evidence and seed as its recorded counterpart. A live run can return different text even with identical model files. Use [exploration mode](README.md#try-one-installed-model) for other installed builds.

## Read the comparison

Open `runs/compared/index.html` for the replayed run. Inspect `runs/compared/comparison.json` for agreement with the bundled example. Each reply is paired by model tag, case, repeat and prompt condition. Both sets use the current scorer.

| Measure | What counts as a match |
| --- | --- |
| Exact answers | The entire visible string matches, including case, punctuation, whitespace and line breaks. |
| Matching grades | Each of Values, Sources, Format and Full pass agrees, for 300 possible matches. The checks overlap. |
| Matching full-pass decisions | Both replies pass or both fail the complete acceptance test. Two failures can contain very different answers. |

The differences list identifies each changed trial and the checks that changed. Compare the actual replies in [recorded.json](examples/recorded.json) and `runs/five/responses.jsonl`. A timing difference alone never counts as a changed answer.

`--compare-demo` requires the same recorded runtime, builds, suite, sampling options, repeats and prompt conditions. It does not verify that your hardware or runner version matches. Use ordinary `replay` for custom runs.

## What reproduced

On December 19, 2026, a clean download of [revision 2a362fc](https://github.com/vladprosper/local-ai-benchmark/tree/2a362fcf070b6accbe1aa3c7f11bb6739b7b86cf) ran on the original Mac with Python 3.12.14 and Ollama 0.40.22. All five model digests matched. The offline demo reproduced all 75 recorded responses and both charts shipped at that revision.

| Fresh run | Exact replies | Full passes in demo | Full passes in fresh run |
| --- | ---: | ---: | ---: |
| Qwen3.5 4B | 15/15 | 2 | 2 |
| Qwen3.5 9B | 15/15 | 7 | 7 |
| Granite 4.1 3B | 15/15 | 0 | 0 |
| Gemma 4 E2B | 15/15 | 0 | 0 |
| Ministral 3 3B | 12/15 | 2 | 2 |
| **Total** | **72/75** | **11** | **11** |

All **75 full-pass decisions** agreed and **299 of 300 grades** matched. Ministral’s second K3 reply lost Format credit. In its third K3 reply the model gave the right relay, room, language and sources, but used a labeled list with a final bar after the citations. The parser could not recognize that layout. Both the original wrong answer and the improved one scored zero. This is why the report shows the original replies.

Replaying the fresh log with the same revision regenerated identical scores and HTML. This check covers one machine and five selected tasks. It does not establish repeatability across hardware. A separate local safeguard monitored resources and kept other jobs off the model server. That safeguard is outside the public kit.

**Timing matters.** The invoice question ran first for every model in the fresh run. Those first requests took 1.87 to 5.93 seconds and included any model loading. The published responses came from a longer sequence. Avoid attributing a difference in median speed to a software improvement. Current live reports show the first request per model separately from the median of later calls.

### Inspect the historical revision

To inspect the exact code used in that check, clone into a separate directory. Leave your current checkout intact.

```sh
git clone https://github.com/vladprosper/local-ai-benchmark.git benchmark-reader-check
cd benchmark-reader-check
git switch --detach 2a362fcf070b6accbe1aa3c7f11bb6739b7b86cf
git rev-parse HEAD
python3 --version
python3 bench.py demo
```

That revision predates the comparison command, the report improvements and the trial matrix. Follow its own README for historical runs. The current kit can replay completed logs from that version. The HTML layout will differ.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Python below 3.10 or an older revision reports a `zip()` error | Check `python3 --version`. Use an installed 3.10+ executable, such as `python3.12`, throughout. |
| No server answered | Check the local server and port. The offline demo needs neither. |
| Missing model or pin mismatch | Use `ollama list` and [models.json](models.json). If you cannot match the reference builds, select installed tags and use `--explore`. |
| A model is already loaded | Wait for the dedicated server to become idle. Keep other applications off that instance during the run. |
| Output folder already exists | Choose a fresh `--out` path or omit the flag for an automatically named folder. |
| Interrupted capture or missing receipt | Preserve the partial log. Only completed live runs can be replayed. Start a new run in a fresh directory when ready. |
| Demo or replay has no manifest | These are derived reports. Replay the original live directory or run `demo` again. |
| Unexpected zero | Expand the task. Check the three values, final source list and separators against the [parser rules](METHOD.md#scoring). |
