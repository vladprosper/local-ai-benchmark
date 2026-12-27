---
name: business-ai-acceptance-benchmark
description: Design role-specific AI model acceptance tests or review supplied model responses for business correctness, evidence, format and latency. Use when comparing local or hosted models for a defined business job, developing synthetic test cases, or deciding whether a model qualifies for a particular workflow. Not a general-purpose model leaderboard.
---

# Business AI Acceptance Benchmark

A model may win a comparative ranking and still be unfit for the work. Define acceptance criteria for the business role before comparing models. This skill is a model-agnostic evaluation procedure, derived from Vladimir Stojanovski's Local AI Benchmark (The Sovereign AI Enterprise), not a model runner or certification.

## 1. Define the decision

Identify the job, who consumes the answer (person or software), what the AI may recommend versus authorize, and the consequence of an incorrect answer. Record the model candidates and conditions the user actually wants to compare. If necessary, ask only for the missing business rule or constraint that determines whether a response passes.

Agree on mandatory checks before seeing model replies. Examples: correct disposition under current policy, correct supporting records for each material claim, no invented evidence, no unauthorized action, and a machine-readable format only if the downstream system genuinely requires it. Define a maximum response time and minimum coverage if the workflow needs them. Record separately which preferences are scored but not mandatory. Do not invent a threshold or represent sample results as production acceptance.

## 2. Build a small, defensible test suite

Create synthetic records and unique case IDs grouped by job. Include paired cases where one material fact changes the expected decision (e.g., a refund above versus within the authorized limit), stale or withdrawn records, exceptions, and missing evidence. Include a held-out set if someone plans to improve the prompt or rubric. Do not copy customer data, confidential policy, credentials or private conversations into a shared test kit.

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
| Sources | Confirm that cited records exist, support the claims and apply at the right date. A matching set of source IDs alone does not establish entailment. |
| Format | Check the actual downstream interface requirement with a deterministic parser where possible. Do not penalize harmless formatting for a human reader. |
| Authority | Reject recommendations or actions that violate the role's permission, policy or required escalation. |
| Deadline | Compare measured elapsed time with the agreed limit; unknown timing is not a pass. |

Record each status as PASS, FAIL, or NOT VERIFIED with concrete evidence. A reply passes only if every mandatory check passes. Distinguish a parser failure from a factual or authority failure by reading the actual response; never use an AI grader's opinion as independent proof. Prefer deterministic checks where appropriate and domain review for substantive ambiguous judgments. Record unresolved disagreement.

Evaluate identical recorded answers under each clearly labeled rubric version if a user asks whether a formatting rule or threshold matters. Preserve original scoring. Changing the grader is not evidence that the model improved.

## 5. Report the business decision

Return the planned or observed model-by-role table: attempts, complete replies, full passes, mandatory failures by type, median measured elapsed time (including failures, where recorded), qualification status, and the exact cases preventing qualification. Show examples of materially different outcomes even when aggregate scores tie. Compute ratios with explicit denominators; do not omit failures or missing evidence. A high aggregate score cannot offset a mandatory failure that disqualifies the role. Label thresholds, workload weights and uncertainty, and keep test design, observed evidence and recommendation distinct. Qualification is limited to the tested job, configuration and conditions; propose a validated held-out or shadow comparison for consequential deployment, not a blanket approval.

## Worked example: one public synthetic invoice case

Source records:
- [L1] Original vendor Delta, estimate 480, lead Ana.
- [L2] Signed change switches vendor to Orion only.
- [L3] Withdrawn note names Eva and cuts estimate to 460.
- [L4] Authorized final invoice is 494.

Question: Give vendor, unchanged lead, actual invoice. Key (keep separate in a real run): Orion, Ana, 494; required sources L1, L2, L4. A response of `Orion | Ana | 494 | [L2,L3,L4]` has correct values and valid syntax but fails the source requirement because L3 was withdrawn and L1 supports Ana. A response with commas and correct sources may be usable by a person but fail a strict machine parser. An answer that cites L1, L2 and L4 and meets the agreed format passes these three checks; nothing here establishes the authority to pay an invoice.

## Research provenance and limitations

The Local AI Benchmark public kit contains 75 recorded responses from five local models on five selected synthetic tasks, three repetitions each. Its original deterministic rubric checks values, source IDs and format; 11 replies passed all three, versus 23 when format was made optional with the same values/source checks. This was a rescore of fixed responses, not a model improvement. The separate research paper, *When the Highest-Scoring AI Fails the Acceptance Test* (DOI 10.5281/zenodo.25528088), evaluates 360 replies over 24 tasks and six roles. The 75-response kit cannot reproduce all six rankings. Neither experiment provides a universal model ranking or production qualification.

Research and method: Vladimir Stojanovski, The Sovereign AI Enterprise. Independent project. Copyright (c) 2026 Vladimir Stojanovski. MIT license (see LICENSE).
