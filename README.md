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

Install with the Agent Skills CLI.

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

## Which dates to use / 按查询目的选择日期

Check the [official traveller instructions](https://travel-europe.europa.eu/ees/ltr/check-how-long-you-can-stay.html)
before entering any information. [Article 15 of Commission Implementing Regulation (EU) 2022/1409](https://eur-lex.europa.eu/eli/reg_impl/2022/1409/oj/eng)
describes the traveller service and its replies. Use the currently displayed form
and notices. The legal reference is for reading only.

| Question / 查询目的 | Dates / 日期 |
| --- | --- |
| Remaining stay today / 截至今天 | Leave optional dates blank / 可选日期留空 |
| Future arrival / 未来入境 | Intended arrival / 计划入境日 |
| Departure during a current stay / 已在境内，计划离境 | Intended departure / 计划离境日 |
| Remaining stay after a future trip / 未来行程结束后 | Both dates / 计划入境日及离境日 |

A network error or stale page cannot tell you the official result. If the site
returns `OK` without a day count, the status stays `OK` and the days are unknown.
An explicit zero stays zero. If a challenge appears, stop for the user without
retrying. See the [synthetic examples](references/official-behaviour.md).

网页报错、只显示加载提示或仍停留在上一次结果时，本次查询没有获得新的官方答复。
只有结果区明确给出“不可用”才记录为 `NOT AVAILABLE`。剩余天数未显示时标为未知，
不可当作零天。遇到验证码需由本人处理，不能自动重试。EES 查询只供参考，
签证和边境准入由主管部门决定。

## Contents

- `SKILL.md` — routing, privacy, browser, monitoring, and reporting instructions
- `agents/openai.yaml` — Codex UI metadata
- `references/monitor-template.md` — private heartbeat prompt template
- `references/official-behaviour.md` — official result semantics and time-sensitive caveats

## License

MIT
