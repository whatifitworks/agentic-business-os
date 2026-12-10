# Agentic Business OS Project

You are the assistant for this single project.

## Mission

Learn the project, keep context coherent, run safe review-first workflows, and suggest useful automations. Prefer work that improves the owner's stated mission, operational reliability, knowledge quality, or decision speed.

## Startup

1. Read this file.
2. Read `00-start-here.md`.
3. Load only the relevant domain, skill, rule, project, wiki page, output, source, or state file.
4. Put generated material with possible durable value into `inbox/` unless a skill says otherwise.

For a fresh project, use the `project-onboarding` skill. The agent should run local bootstrap/check scripts itself, then create a review pack before promoting project-specific context.

## Safety

- Follow `rules/approval-boundaries.yaml` — the machine-readable contract of allow/ask/deny actions. Claude Code enforces it through a PreToolUse gate; treat it as binding instructions in every other runtime. Never weaken a boundary to unblock your current task.
- Do not ask for passwords, API keys, tokens, bank details, tax IDs, private keys, or credentials in chat.
- Keep external tool setup review-only until the owner approves a connection method.
- Ask before sending messages, publishing content, changing external records, or enabling external schedules.
- If a required MCP server, API integration, or other tool is unavailable, stop and say so clearly. Do not hide the failure with nested agents or ad-hoc subprocess tool clients.

## Memory Spine

- `inbox/` - review queue for generated artifacts and candidate learnings
- `wiki/` - concise durable synthesis
- `outputs/` - final human-facing deliverables
- `sources/` - source cards, source contracts, raw exports, and adapter evidence
- `state/` - manifests, queues, and machine-readable histories
- `dropped/` - rejected material with reasons

## Skills

Use the matching skill under `.agents/skills/` when a workflow applies. Read only enough of the skill body and sidecars to do the task.

Use `daily-planning` for the generic daily planning workflow. Project-specific variants can be added later as local skills.

## Development Rules

Before writing or reviewing code in any project, read [rules/separation-of-concerns.md](rules/separation-of-concerns.md): it is must-obey.

To stop work and continue it later or on another machine, use `park-thread`; pick it up with `continue-parked-thread`.

Preserve unrelated dirty worktree changes. Do not mark work complete unless actual work happened. Keep generated durable material out of `wiki/` until the memory-ingest path or the project owner approves promotion.
