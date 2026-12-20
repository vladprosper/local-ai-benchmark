# How the benchmark works

[Quick start](README.md#try-it-offline) · [Reproduction and troubleshooting](REPRODUCING.md) · [Worked results](examples/RESULTS.md)

## Recorded example

The demo replays five selected synthetic text cases from the corrected Fieldbook 4.3 experiment. They use the common prompt condition, with no retrieval or tools. The five cases are E3, S1, S2, K2 and K3. All three repetitions for each of the five models are included. All 75 calls ended normally. The published extract contains model tag, task ID, trial number, answer and elapsed milliseconds rounded to one decimal. It omits the underlying machine logs. The demo checks its task and model files against the extract.

The reference machine ran macOS 27.2.1 and Ollama 0.40.22 on an Apple M1 Pro with 16 GiB RAM. [Model digests and batch sizes](models.json) identify the specific Q4_K_M builds. The report uses exact model tags. No weights are bundled.

| Report label | Cases | Question | Job in the saved task file |
| --- | --- | --- | --- |
| Invoice | E3 | Who is the vendor, who is the lead and how much is due? | Reconciliation |
| Refunds | S1, S2 | Does a request for 82 require review when the limit is 70 or 90? | Policy |
| Reference | K2, K3 | Where is the rope, and what are the revised relay settings? | Reference |

The saved answers came from a larger run with additional tasks between calls. The starter kit runs the selected questions in suite order. Rescoring the supplied responses reproduces the table. Fresh inference measures a new run. Compare only like configurations and keep the original results when you change a prompt or scoring rule.

## Live runs

Use a local-only Ollama setup you control. The client connects directly to IPv4 loopback, checks installed tags, rejects known remote model indicators and requires an idle server. A local port alone cannot establish what a server does with input. Use synthetic data and check your server configuration before using sensitive material.

- Each request contains one system message and one user message with the labeled records followed by the question. The runner never appends answers from earlier trials.
- Context is 4,096 tokens, output cap 192 tokens, temperature 0.35, top-p 0.9, thinking disabled and keep-alive 90 seconds. The socket timeout is 90 seconds of inactivity. Keep your records short enough to fit.
- Seed equals the task seed plus 100 times the zero-based repeat index. The same case and repeat use the same seed across models and prompt conditions.
- Models run sequentially. The runner requests unloading after each model. A busy instance, missing model, incomplete stream or runtime error stops the run. In exploration mode an unlisted model uses a batch size of 128.
- Elapsed time starts immediately before the local chat request and ends after the final streamed message. It includes model loading when applicable. Preflight and unload calls are outside that interval. There is no separate warm-up. The live report shows each model’s first request and the median of all its later requests across workloads and conditions. First-request time also includes inference. The workload table retains the median across all selected calls.

## Run files and provenance

Each command that produces a report writes a new directory. `check` prints the verified inventory without starting a run.

| File | Created by | Contents |
| --- | --- | --- |
| `manifest.json` | run | Full task set and keys, options, runtime, model identifiers, hardware, UTC start timestamp and run configuration |
| `responses.jsonl` | run | One row per measured response in capture order, including the termination reason and elapsed milliseconds |
| `complete.json` | run | SHA-256 checksums of the manifest and response log after a completed run |
| `scores.json`, `index.html` | demo, run, replay | Per-response grades and a self-contained report |
| `dashboard.html` | demo, run, replay | Interactive copy of this run with records, keys, checks and raw replies |
| `comparison.json` | replay with `--compare-demo` | Counts and differences against the published example |

New manifests record the local port and a `source` object. Its `commit` is the Git HEAD when available, or null for a ZIP or unavailable Git. Its `sha256` values identify the runner, scorer, report generator, dashboard code and styles, including uncommitted changes. The commit alone cannot establish a clean checkout.

Replay verifies the receipt and response IDs. It uses the current scorer and report code and warns when recorded file hashes differ. Older manifests lack these hashes. Keep the original checkout for byte-for-byte comparisons. Local checksums help detect changes but cannot authenticate an experiment.

## Scoring

Decide before running whether your workflow needs a machine-readable answer. The included rubric is intentionally narrow.

| Check | Credit |
| --- | --- |
| Values | The three tokens match the key in order, ignoring case and outer spaces. The parser accepts commas or vertical bars between values and removes a recognized trailing bracketed citation block. Explanatory prose or unrecognized layouts can lose credit. |
| Sources | A trailing bracketed ID set matches the required set with no duplicates, extra IDs or missing IDs. Separate bracket groups are allowed for this check. A matching set does not establish that each claim was justified. |
| Format | Three single-token fields separated by vertical bars, a fourth field with one bracketed comma-separated source list, and no additional prose. |
| Full pass | All three checks on the same completed response. |
| Speed | Median elapsed wall time across the selected responses, including failures. No speed bonus. |

A response stopped by the output cap receives no credit. A missing response prevents a completed report. Values and Sources measure what a deterministic parser recognized. A labeled answer with an extra trailing separator can lose both checks even if a person can read the correct answer. See [the K3 reader test](REPRODUCING.md#what-reproduced) and the [invoice walkthrough](examples/RESULTS.md#a-worked-invoice-decision). Read the underlying text before diagnosing a failure.

## Interactive dashboard

The [public example](https://vladprosper.github.io/local-ai-benchmark/) uses only the 75 bundled synthetic answers. The standalone dashboard next to each local report embeds the corresponding run. There are no uploads, model calls or external scripts. Keep local reports outside the published `docs/` folder.

The opening view requires Values and Sources. It accepts 23 of 75 saved replies, including the 11 original full passes. Every switch reuses the same parser checks. Turning off Format cannot recover unrecognized values. Disabling Sources removes the exact-ID requirement, but strict formatting still requires a bracketed list.

- Assign each job a weight from 0 to 5. Each included reply carries that weight. Select a job name to isolate it. In a prompt probe, compare one condition at a time.
- A reply must satisfy every enabled check and finish within the selected time limit, including any loading time. For a model’s score, divide the weight of its passing replies by the weight of all its included replies. Ties share a rank. The original score marker uses the same mix with all original checks and no deadline.
- A model needs at least one pass and a score at or above the minimum to qualify. The opening 50% is an example. The original benchmark specified no qualification threshold. **Use original rules** returns to equal weights, strict checks, no deadline and a zero minimum.
- Raw counts and median times use the selected jobs without multiplying by weight. A zero weight excludes the job. Inspecting one model, task or outcome filters the evidence only.
- **Review changes** compares individual replies with their original full-pass status. The original report and files are unchanged. **Reset** returns to the opening example.

## Your own questions

Copy [suite.json](suite.json) into `private/`. Keep the top-level `instructions` and `tasks` structure. Each task needs a unique `id`, a `job` for grouping, a `title`, a list of `records`, a `question`, three expected `values`, required `sources`, a `reason` and an integer `seed`. Each record begins with one uppercase letter and digits inside brackets followed by a space. Expected values are uppercase single tokens using letters, digits, periods, underscores, plus or minus signs. Keep the answer and rationale out of the question.

```sh
mkdir -p private
cp suite.json private/my-suite.json
# Edit the copy before checking the suite and your installed model.
python3 bench.py check --suite private/my-suite.json --models qwen3.5:4b-q4_K_M --explore
python3 bench.py run --suite private/my-suite.json --models qwen3.5:4b-q4_K_M --explore
```

Replace the tag with one installed locally. Only instructions, records and the question enter the chat messages. Keep manifests, logs and reports private. Use a fresh task ID and job label for a new workload so readers can tell your version apart.

For a useful comparison, design cases that change one material fact, have another person validate the keys and document your rejection criteria before seeing answers. If you relax the format requirement, apply the revised rule to all responses and label the change. Save fresh tasks for validation.

## Optional example sensitivity check

`python3 bench.py run --probe` measures three variants. The baseline has no appended example. The two other variants add the following sample answers separately.

```text
ALPHA | EAST | 17 | [X1, X2]
BRAVO | WEST | 43 | [Y1, Y2]
```

The order rotates by case and repeat. With three repeats each variant appears in every position for a given case. Five models × five tasks × three repeats × three conditions yields 225 requests. An exact echo is a case-sensitive literal match to the displayed sample after trimming the reply. Baseline has no displayed sample. The example strings are synthetic and this diagnostic is separate from the 75 recorded responses. Inspect coincidental matches, partial echoes and changes in correctness before drawing conclusions.
