# AGENTS.md

## Overview

Repository for the `ees-stay-monitor` Agent Skill (`SKILL.md`), teaching AI agents how to check or quietly monitor official EU Entry/Exit System (EES) Schengen authorised-stay results.

## Key Files

- `SKILL.md` — Primary discovery metadata (`name`, `description`) and execution protocol
- `references/monitor-template.md` — Private recurring monitor prompt template
- `references/official-behaviour.md` — Official EU EES result semantics and caveats
- `agents/openai.yaml` — Codex UI display metadata
- `.claude-plugin/plugin.json` — Claude Code plugin manifest

## Hard Invariants (Never Violate)

- **Privacy**: Never commit, log, echo, screenshot, or transmit a real travel-document / passport number anywhere except the official `travel-europe.europa.eu` form at runtime.
- **Anti-bot / CAPTCHA**: Never attempt to solve, bypass, or loop-retry a CAPTCHA or anti-bot gate; always pause and ask the user to complete it directly.
- **Legal disclaimer**: Always present EES results as informational only, never as visa approval or border-entry guarantee.

## Validation

Verify skill discovery metadata with:

```bash
npx skills add . --list
```
