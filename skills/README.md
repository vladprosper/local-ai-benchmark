# Business AI Acceptance Benchmark

Start with a job whose model is not yet chosen. The agent helps turn requirements into a test before comparing any replies. This free skill turns the research into instructions a compatible AI agent can use. It is available independently of the original experiment and needs no model API, paid integration or live access for planning or reviewing supplied replies.

## Install

With an existing compatible agent and the Skills CLI (Node.js and network access are needed for the install):

```sh
npx skills add vladprosper/local-ai-benchmark --skill business-ai-acceptance-benchmark
```

Or copy the [skill directory](./business-ai-acceptance-benchmark/) into the agent's skill folder. Read its [SKILL.md](./business-ai-acceptance-benchmark/SKILL.md) before use. The skill does not run the original lab automatically.

## Try it with a short prompt

> Design an acceptance test for an AI that reviews expense claims. It can recommend reimbursement but cannot initiate payment. Include conflicting documents and a missing receipt. Do not run a model; give me a case set, answer key and mandatory checks.

Expected output: A role description, synthetic cases, separate expected answers and a table for reviewing results. If the policy is missing, the criteria remain provisional.

## Where this fits

- [Business AI Acceptance Benchmark](https://github.com/vladprosper/local-ai-benchmark/tree/main/skills/business-ai-acceptance-benchmark): select a model for an actual job.
- [AI Model Upgrade Review](https://github.com/vladprosper/ai-upgrade-lab/tree/main/skills/ai-model-upgrade-review): compare a current model and a proposed replacement.
- [AI Agent Recovery Review](https://github.com/vladprosper/agent-recovery-lab/tree/main/skills/ai-agent-recovery-review): plan recovery after an interruption or revoked authorization.

The experiments are separately documented at the root of each repository. Their findings come from specific synthetic workloads and are not production acceptance criteria. The skill and its examples are independent guidance; using them does not establish that a model or workflow is safe.

The new skill is MIT-licensed under its own [LICENSE](./business-ai-acceptance-benchmark/LICENSE). The original experiment and Zenodo archive remain unchanged.
