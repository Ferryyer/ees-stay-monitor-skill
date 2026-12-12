# EES Stay Monitor Skill

[![skills.sh](https://skills.sh/b/Ferryyer/ees-stay-monitor-skill?style=flat-square)](https://skills.sh/Ferryyer/ees-stay-monitor-skill)

An open Agent Skill (compatible with Claude Code, Codex, Cursor, Antigravity, Gemini CLI, and OpenCode) for one-time checks and quiet recurring monitoring of the official EU Entry/Exit System (EES) Schengen 90/180-day authorised-stay calculator.

> **中文简介**　用欧盟 EES 官方工具查询申根停留期。单次查询时可在官网自行填写证件号。定期监控需要宿主支持调度和受保护的运行时输入，保存的提示词中只使用引用。

This repository contains instructions for an agent. A one-time check needs an interactive
browser. Unattended checks also need scheduling and a protected runtime input that the
user approves. Installing the skill alone starts no background process.

## Supported actions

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

Start with a one-time request. Enter the document number directly on the
[official EES page](https://travel-europe.europa.eu/ees/check-how-long-you-can-stay)
when possible.

```text
Use $ees-stay-monitor to check a future trip once. I will enter the document number on the official form.
```

For recurring checks, confirm which trip details and protected input reference will
be saved, where they are stored and when checks end. Keep the document number out of
chat, scheduled prompts, files, screenshots and notifications. If the host cannot
supply it privately at runtime, use an interactive check.

定期查询前，先确认保存哪些行程信息、保存位置、受保护的输入引用和截止时间。
请勿将证件号填入聊天、任务提示词、仓库、截图或通知。宿主无法安全提供该输入时，
可由本人在官方页面完成单次查询。

## Contents

- `SKILL.md` — routing, privacy, browser, monitoring, and reporting instructions
- `agents/openai.yaml` — Codex UI metadata
- `references/monitor-template.md` — private heartbeat prompt template
- `references/official-behaviour.md` — official result semantics and time-sensitive caveats

## License

MIT
