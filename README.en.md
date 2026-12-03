# Research Harness for Codex

English | [简体中文](README.md)

Research Harness for Codex is a lightweight, resumable research workspace built around Codex project instructions, skills, and thread-scoped Goals. It helps researchers organize context, track experiments, and verify results across sessions.

The project's ideas and requirements grew out of its creator's machine learning research. Codex designed, implemented, documented, and tested the project under the creator's direction. Codex is also intended to assist with future maintenance, with the creator setting direction and reviewing important changes.

## What it provides

- A short project entry point mapping tasks to their owners, current status, and evidence.
- A reusable `research-resume` skill for recovering context and checking completion claims.
- Templates for project instructions, personal working preferences, and task protocols.
- Two synthetic examples covering a partly completed research task and a misleading completion claim.
- An optional local SQLite reservation ledger for cooperating jobs on one machine.

The architecture supports goal management, context recovery, agent coordination, evaluation, experiment tracking, and resource scheduling. It builds on existing project records and schedulers.

## Quick start

Python 3.8 or later is needed to run the examples. From this directory, run:

```text
python examples/research/lab/calibration/verify.py
python examples/software/check_release.py
```

The first command passes with a three-sample development MAE of approximately 0.3333. The second intentionally exits with code 1, showing an incorrect empty-interval result and a missing release document.

For your own repository:

1. Adapt [the project entry template](templates/project-AGENTS.md) to point to the real module owners, status records, and evidence. Merge it into the existing root `AGENTS.md` or a linked index.
2. Copy `.agents/skills/research-resume/` into the same location in your repository. Compare any existing skill with the same name before replacing it.
3. Use [the task template](templates/task.md) to record a task's scope, acceptance criteria, resources, and evidence in the project's existing records.
4. Open a new Codex session and ask it to resume a named task. Check that it finds the applicable authorization, latest verified progress, next action, and verification method.

Personal conventions can be adapted from [the personal instructions template](templates/personal-AGENTS.md). The detailed operating guide is currently available in [Chinese](README.md), as are the skill instructions and examples.

## Resource reservations and release

[The resource guide](resources.md) describes the optional cooperative ledger. It is a single-host bookkeeping tool and needs a shared database among cooperating jobs. Existing cluster schedulers can continue to manage reservations.

To create and verify a release, choose a new output directory and run:

```text
python tools/release.py <new-output-directory>
```

The script builds an allowlisted ZIP, verifies the extracted files, runs the examples and reservation checks, and writes a SHA-256 digest and verification receipt.

## References

- [OpenAI Harness Engineering](https://openai.com/index/harness-engineering/)
- [Using Goals in Codex](https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex)
- [Iterating Development Workflows with Codex](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex)
- [Codex project instructions](https://developers.openai.com/codex/guides/agents-md) and [skills](https://developers.openai.com/codex/skills)
