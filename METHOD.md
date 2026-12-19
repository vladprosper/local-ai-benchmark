# How the benchmark works

## Recorded example

The demo replays five selected synthetic text cases from the corrected Fieldbook 4.3 experiment. They use the common prompt condition, with no retrieval or tools. The five cases are E3, S1, S2, K2 and K3. All three repetitions for each of the five models are included. All 75 calls ended normally. The published extract contains model tag, task ID, trial number, answer and elapsed milliseconds rounded to one decimal. It omits the underlying machine logs. The demo checks its task and model files against the extract.

The reference machine ran macOS 27.2.1 and Ollama 0.40.22 on an Apple M1 Pro with 16 GiB RAM. [Model digests and batch sizes](models.json) identify the specific Q4_K_M builds. The model filenames in the report are exact tags. No weights are bundled.

The saved answers came from a larger run with additional tasks between calls. The starter kit runs the selected questions in suite order. Rescoring the supplied responses reproduces the table. Fresh inference measures a new run. Compare only like configurations and keep the original results when you change a prompt or scoring rule.

## Live runs

Use a local-only Ollama setup you control. The client connects directly to IPv4 loopback, checks installed tags, rejects known remote model indicators and requires an idle server. A local port alone cannot establish what a server does with input. Use synthetic data and check your server configuration before using sensitive material.

- Each request contains one system message and one user message with the labeled records followed by the question. The runner never appends answers from earlier trials.
- Context is 4,096 tokens, output cap 192 tokens, temperature 0.35, top-p 0.9, thinking disabled and keep-alive 90 seconds. The socket timeout is 90 seconds of inactivity. Keep your records short enough to fit.
- Seed equals the task seed plus 100 times the zero-based repeat index. The same case and repeat use the same seed across models and prompt conditions.
- Models run sequentially. The runner requests unloading after each model. A busy instance, missing model, incomplete stream or runtime error stops the run. In exploration mode an unlisted model uses a batch size of 128.
- Elapsed time starts immediately before the local chat request and ends after the final streamed message. It includes model loading when applicable. Preflight and unload calls are outside that interval. There is no separate warm-up. Compare cold starts separately if that matters for your workload.
- The output folder must be new. It contains the settings and task snapshot in `manifest.json`, one line per measured response in `responses.jsonl`, file checksums in `complete.json`, derived `scores.json` and a browser report. Replay checks the file hashes and complete set of response IDs. A checksum can detect a file change but cannot authenticate an experiment. Keep a copy of the kit version used.

## Scoring

Decide before running whether your workflow needs a machine-readable answer. The included rubric is intentionally narrow.

| Check | Credit |
| --- | --- |
| Values | The three tokens match the key in order, ignoring case and outer spaces. The parser accepts commas or vertical bars between values and removes a recognized trailing bracketed citation block. Explanatory prose or unrecognized layouts can lose credit. |
| Sources | A trailing bracketed ID set matches the required set with no duplicates, extra IDs or missing IDs. Separate bracket groups are allowed for this check. A matching set does not establish that each claim was justified. |
| Format | Three single-token fields separated by vertical bars, a fourth field with one bracketed comma-separated source list, and no additional prose. |
| Full pass | All three checks on the same completed response. |
| Speed | Median elapsed wall time across the selected responses, including failures. No speed bonus. |

A response stopped by the output cap receives no credit. A missing response prevents a completed report. A parser miss can conceal a correct decision. Read the underlying text before diagnosing a failure.

## Your own questions

Copy [suite.json](suite.json) into `private/`. Each task needs a unique ID, job, title, list of records, question, three expected values, required source IDs, rationale and an integer seed. Each record begins with one uppercase letter and digits inside brackets followed by a space. Expected values are uppercase single tokens using letters, digits, periods, underscores, plus or minus signs. The job label controls the report filter. Keep the answer and rationale out of the question.

For a useful comparison, design cases that change one material fact, have another person validate the keys and document your rejection criteria before seeing answers. If you relax the format requirement, apply the revised rule to all responses and label the change. Save fresh tasks for validation.

## Optional example sensitivity check

`python3 bench.py run --probe` measures three variants. The baseline has no appended example. The two other variants add the following sample answers separately.

```text
ALPHA | EAST | 17 | [X1, X2]
BRAVO | WEST | 43 | [Y1, Y2]
```

The order rotates by case and repeat. With three repeats each variant appears in every position for a given case. Five models × five tasks × three repeats × three conditions yields 225 requests. An exact echo is a case-sensitive literal match to the displayed sample after trimming the reply. Baseline has no displayed sample. The example strings are synthetic and this diagnostic is separate from the 75 recorded responses. Inspect coincidental matches, partial echoes and changes in correctness before drawing conclusions.
