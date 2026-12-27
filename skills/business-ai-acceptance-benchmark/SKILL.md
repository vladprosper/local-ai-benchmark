---
name: business-ai-acceptance-benchmark
description: Design role-specific AI model acceptance tests or review supplied model responses for business correctness, evidence, format and latency. Use when comparing local or hosted models for a defined business job, developing synthetic test cases, or deciding whether a model qualifies for a particular workflow. Not a general-purpose model leaderboard.
---

# Business AI Acceptance Benchmark

Use this skill when selecting a model for a particular job. For instance, a business might need an AI to find inventory, verify an invoice, or recommend a refund. The best model for a warehouse lookup may be unsuitable for refunds, and the answer that works for a person may fail when software has to read it. The evaluation method comes from Vladimir Stojanovski's Local AI Benchmark (The Sovereign AI Enterprise).

Start with the business task, a policy or source records, and the people or software that will use the answer. If model replies are not available yet, design the test and return the cases and separate answer key. If replies are available, evaluate them and identify which models meet the agreed requirements. No model runtime is required for either task. The skill prepares and reviews tests; it does not authorize production use.

## Try it with one prompt

> Design an acceptance test for an AI that reviews expense claims. It can recommend reimbursement but cannot initiate payment. Include conflicting documents and a missing receipt. Do not run a model; give me a case set, answer key and mandatory checks.

Expected output: A role description, synthetic cases, separate expected answers and a table for reviewing results. If the policy is missing, the criteria remain provisional. No model calls are needed for this example.

## 1. Define the decision

Identify the job, who consumes the answer (person or software), what the AI may recommend versus authorize, and the consequence of an incorrect answer. Record the model candidates and conditions the user actually wants to compare. If necessary, ask only for the missing business rule or constraint that determines whether a response passes.

Write down the conditions that make an answer usable before seeing the models' replies. For a refund, these might include the correct decision under the current policy, evidence supporting the amount, no invented facts, and no action outside the AI's authority. A machine-readable format is mandatory only if software actually needs it. Define a maximum response time and minimum coverage if the workflow needs them. Record separately which preferences are scored but not mandatory. Do not invent a threshold or represent sample results as production acceptance.

## 2. Build a small, defensible test suite

Write fictional records using distinct case IDs for each job. Use pairs where changing one fact changes the correct decision, such as a refund just below versus just above a payment limit. Include ordinary requests, exceptions, outdated records and missing evidence. If someone plans to revise the prompt using mistakes from the first test, put a separate set of cases aside and keep it unseen until the revised prompt is ready. Do not copy customer data, confidential policy, credentials or private conversations into a shared test kit.

Each case contains the question, labeled source records, expected values or decision, required evidence for each material claim, reason, mandatory checks and optional deadline. Keep the answer key and reason separate from the prompt shown to each model. Have the user or domain specialist confirm the key before running; distinguish an unverified draft key from validated policy. Use a common frozen prompt, records, conditions, and repeat scheme; do not quietly change tasks or sampling settings per model.

## 3. Run or review

Choose the mode that matches the evidence:
- **Plan only:** deliver the cases, separate answer key, rubric, data handling and run protocol; mark results NOT RUN.
- **Review supplied responses:** preserve original text and measured timings; match each response to a model, case, repetition and condition. Mark missing responses or timings as missing, never as zero or inferred success. Report an incomplete run rather than assuming completion.
- **Execute a comparison:** only if requested and a suitable model runtime is available. Obtain the user-approved candidates, settings, repeat count and destination first. Prefer an already-installed local runtime for synthetic local tests. Do not download models, send test data to external services, use paid tools, or perform business actions on the strength of this skill. Measure elapsed wall time consistently, note model loading, record model/build/runtime/hardware/settings, and stop on incomplete/error conditions. Preserve logs privately. If the Local AI Benchmark repository is already available, use its documented runner and scorer; never claim its commands ran without actual tool results.

## 4. Evaluate individual responses

Keep these checks separate:

| Check | Evaluate |
| --- | --- |
| Decision or values | Compare the material business facts and disposition with the validated key. |
| Sources | Confirm that cited records exist, support the claims and apply at the right date. A reference can have the right ID and still fail to support the claim. |
| Format | Check the actual downstream interface requirement with a deterministic parser where possible. Do not penalize harmless formatting for a human reader. |
| Authority | Reject recommendations or actions that violate the role's permission, policy or required escalation. |
| Deadline | Compare measured elapsed time with the agreed limit; unknown timing is not a pass. |

Record each status as PASS, FAIL, or NOT VERIFIED with concrete evidence. A reply passes only if every mandatory check passes. Distinguish a parser failure from a factual or authority failure by reading the actual response; never use an AI grader's opinion as independent proof. Prefer deterministic checks where appropriate and domain review for substantive ambiguous judgments. Record unresolved disagreement.

To see whether a formatting rule changes the result, rescore the original replies under both versions of the rubric. Keep the two results separate; no model response changed.

## 5. Report the business decision

Return one table per job with the fields below. Include complete, incomplete and invalid attempts. Where latency was measured, include failed replies in the median; report timing coverage so missing values are visible.

| Model | Complete / planned attempts | Full passes | Mandatory failures (cases and causes) | Median elapsed time (timed attempts) | Meets agreed requirements? |
| --- | --- | --- | --- | --- | --- |
| Example only | 2 / 3 | 1 / 3 planned | E3: wrong evidence, third reply missing | Not measured | Not verified |

For each failed case, show the relevant source, actual reply and requirement it missed. If requirements were not set, report the observed checks without inventing a pass threshold. Show examples of materially different outcomes even when aggregate scores tie. Compute ratios with explicit denominators; do not omit failures or missing evidence. A high aggregate score cannot offset a mandatory failure that disqualifies the role. Label thresholds, workload weights and uncertainty, and keep test design, observed evidence and recommendation distinct. Qualification is limited to the tested job, configuration and conditions; propose a validated held-out or shadow comparison for consequential deployment, not a blanket approval.

## Worked example: one public synthetic invoice case

Source records:
- [L1] Original vendor Delta, estimate 480, lead Ana.
- [L2] Signed change switches vendor to Orion only.
- [L3] Withdrawn note names Eva and cuts estimate to 460.
- [L4] Authorized final invoice is 494.

Question: Give vendor, unchanged lead, actual invoice. Key (keep separate in a real run): Orion, Ana, 494; required sources L1, L2, L4. A response of `Orion | Ana | 494 | [L2,L3,L4]` has correct values and valid syntax but fails the source requirement because L3 was withdrawn and L1 supports Ana. A response with commas and correct sources may be usable by a person but fail a strict machine parser. An answer that cites L1, L2 and L4 and meets the agreed format passes these three checks; nothing here establishes the authority to pay an invoice.

## Research provenance and limitations

The Local AI Benchmark public kit contains 75 recorded responses from five local models on five selected synthetic tasks, three repetitions each. Its original deterministic rubric checks values, source IDs and format; 11 replies passed all three, versus 23 when format was made optional with the same values/source checks. This was a rescore of fixed responses, not a model improvement. The separate research paper, *When the Highest-Scoring AI Fails the Acceptance Test* (DOI 10.5281/zenodo.25528088), evaluates 360 replies over 24 tasks and six roles. The 75-response kit cannot reproduce all six rankings. Neither experiment provides a universal model ranking or production qualification.

In an existing Local AI Benchmark checkout, `python3 bench.py demo` replays the saved 75 replies offline (Python 3.10+); it makes no model calls. See the [source repository](https://github.com/vladprosper/local-ai-benchmark) and [method](https://github.com/vladprosper/local-ai-benchmark/blob/main/METHOD.md) for input structure and the reproducible scorer. For comparing an already-deployed model with its replacement, use the separate AI Model Upgrade Review skill.

Research and method: Vladimir Stojanovski, The Sovereign AI Enterprise. Independent project. Copyright (c) 2026 Vladimir Stojanovski. MIT license (see LICENSE).
