# EES Stay Monitor Skill

[![skills.sh](https://skills.sh/b/Ferryyer/ees-stay-monitor-skill?style=flat-square)](https://skills.sh/Ferryyer/ees-stay-monitor-skill)

An open Agent Skill (compatible with Claude Code, Codex, Cursor, Antigravity, Gemini CLI, and OpenCode) for one-time checks and quiet recurring monitoring of the official EU Entry/Exit System (EES) Schengen 90/180-day authorised-stay calculator.

> **中文简介**：面向欧盟出入境系统（EU EES）官方申根停留期计算器的隐私安全 Agent Skill，支持单次剩余停留天数核查与静默周期监控（仅在状态变化或需人工介入时提醒，护照号绝不落库或回显）。

It can:

- check a future trip on the official EU EES page;
- monitor `OK`, `NOT OK`, `NOT AVAILABLE`, remaining days, and errors;
- notify only when the result changes or user action is required;
- stop automatically at a chosen end time;
- keep passport numbers out of source control and user-facing logs.

The EES result is informational. It is not proof of visa approval and not a final decision on entry.

## Install

Install with the Agent Skills CLI (recommended, supports 75+ coding agents):

```bash
npx skills add Ferryyer/ees-stay-monitor-skill
```

Or clone manually into your Codex skills directory:

```bash
git clone https://github.com/Ferryyer/ees-stay-monitor-skill.git ~/.codex/skills/ees-stay-monitor
```

Restart your agent if the skill is not discovered immediately.

## Use

Invoke the skill and provide the trip details privately at runtime:

```text
Use $ees-stay-monitor to monitor my EES result for a future trip.
```

Never commit a real travel-document number. The skill contains placeholders only and submits private data exclusively to the official `travel-europe.europa.eu` form.

## Contents

- `SKILL.md` — routing, privacy, browser, monitoring, and reporting instructions
- `agents/openai.yaml` — Codex UI metadata
- `references/monitor-template.md` — private heartbeat prompt template
- `references/official-behaviour.md` — official result semantics and time-sensitive caveats

## License

MIT
