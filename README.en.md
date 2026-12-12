# Research Harness for Codex

English | [简体中文](README.md)

Use this workspace to resume research, track experiments and check claims against evidence. Keep your existing protocols, scheduler and records. Give the lead conversation a result to deliver, the resources it may use and a way to verify success. It can choose the method and adapt to what it finds.

The project grew out of its creator’s machine learning research. The creator sets direction and reviews important changes. Codex assists with design, implementation, documentation and validation.

## Quick start

Run these examples from the package root with Python 3.8 or later. They use only the standard library.

```text
python -B examples/research/lab/calibration/verify.py
python -B examples/software/check_release.py
```

The first command exits 0 with a development MAE of 1/3 over three samples. The second deliberately exits 1. An empty interval returns the wrong count and a release document is missing.

For a blind handoff, use fresh conversations in the two example directories. Give each only the task name and a read-only request. Compare the module, authorization, verified progress, next action and verification method with expectations kept by the reviewer.

Merge the [project entry template](templates/project-AGENTS.md) into your project instructions or index. Copy `.agents/skills/research-resume/` to the same path in your repository after checking for local changes. In a new chat, invoke `$research-resume` when needed. The [personal template](templates/personal-AGENTS.md) is optional. The [long-task prompt](templates/task.md), examples and skill text are in Chinese.

## One conversation owns continuation

- Use GPT‑6.3 Astra for the lead conversation when available. It can do the work directly or delegate bounded, separately verifiable tasks to GPT‑6.2 Sol or GPT‑6.1 Terra where permitted. Give each writer exclusive scope. Return the finding and evidence, adding limitations when material. Preserve required scientific review and project records.
- In native Persistent mode, steer the same conversation. On supporting clients, both `/goal` and `/persistent` enter that mode. There is no separate Goal to create or monitor. On clients with a distinct legacy Goal, keep its original owner and lifecycle. Never add a second continuation loop.
- Check the actual owner, dispatch IDs, jobs, outstanding returns, checkpoints and cumulative budget before resuming. Reuse the same campaign and action IDs across chats and modes. Observe existing jobs and integrate each result once. Preserve uncertain reservations until reconciled. Reading history never reactivates paused, expired or closed work.
- Change methods within scope, preserving the original outcome and success criteria. Finish unaffected work when a dependency blocks one part. Stop at verification, a user stop, a hard limit or a genuine blocker. Report what was verified and what remains open. A completed run may still miss its scientific target.

## Reservations and packaging

The optional [reservation guide](resources.md) covers a shared SQLite ledger for trusted collaborators on one host. With `reserve ... --dispatch-once persistent` or `--dispatch-once legacy-goal`, only exit 0 **and** a fresh `dispatch: true` allow the owner to proceed after authorization checks. Exit 3 signals an active replay. Other errors or lost acknowledgements require reconciliation. The ledger does not launch work or enforce external exactly-once execution.

Run `python -B tools/release.py <new-output-directory>`. The tool builds an allowlisted ZIP, verifies extracted bytes, runs both examples, tests resource contention and simulates two continuation modes claiming one action. It writes SHA‑256 and `verification.json`. The checks use synthetic resources.

See [Using GPT‑6.3](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.3-astra#prompting-best-practices), [Long-running work](https://learn.chatgpt.com/docs/long-running-work), [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) and [Harness Engineering](https://openai.com/index/harness-engineering/).
