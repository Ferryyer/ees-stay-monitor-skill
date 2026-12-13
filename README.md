# EES Stay Monitor Skill

[![skills.sh](https://skills.sh/b/Ferryyer/ees-stay-monitor-skill?style=flat-square)](https://skills.sh/Ferryyer/ees-stay-monitor-skill)

An open Agent Skill (compatible with Claude Code, Codex, Cursor, Antigravity, Gemini CLI, and OpenCode) for one-time checks and quiet recurring monitoring of the official EU Entry/Exit System (EES) Schengen 90/180-day authorised-stay calculator.

> **中文简介**　用欧盟 EES 官方工具查询申根停留期。单次查询时可在官网自行填写证件号。定期监控需要宿主支持调度和受保护的运行时输入，保存的提示词中只使用引用。

The skill includes agent instructions and an optional offline time check. A one-time EES check needs an interactive
browser. Unattended checks also need scheduling and a protected runtime input that the
user approves. Installing the skill alone starts no background process.

## Try the clock check offline / 离线体验截止时间检查

From a checkout or an unpacked [release ZIP](https://github.com/Ferryyer/ees-stay-monitor-skill/releases),
use Python 3.9+ with IANA time zone data. The demo uses only synthetic clock values.
No browser, account, travel details or network needed.

```sh
python3 -I -B scripts/check_window.py --demo
```

```text
{"demo": "+02:00", "window": "stop", "reason": "deadline_reached"}
{"demo": "+01:00", "window": "within_window", "reason": "before_deadline"}
{"demo": "unspecified", "window": "pause", "reason": "ambiguous_local_time"}
```

The example compares two occurrences of 02:30 in Paris when clocks move back.
It checks only a local deadline. See [inputs, exit codes and midnight examples](references/clock-check.md).

在项目目录或解压后的 `ees-stay-monitor` 目录运行。示例使用巴黎秋季回拨时出现的两个 02:30。第一种已截止，第二种尚未截止，
未指定偏移量时暂停确认。只核对时钟，不查询 EES、不计算停留天数、不创建监控。
实际查询结果仅供参考，签证与入境决定由主管部门作出。

If the example stops at `timezone_unavailable`, check the Python environment that
runs the command. Named zones need system IANA data or the `tzdata` package.
For [missing or inconsistent zone data](references/clock-check.md#time-zone-setup),
keep the clock check paused while you resolve the problem.

若示例提示时区不可用，请在运行命令的 Python 环境中核对 IANA 数据或 `tzdata` 包。
数据有误时保持暂停，不要猜测偏移量或更改已确认的时区。

## Supported actions

- check a future trip on the official EU EES page;
- monitor `OK`, `NOT OK`, `NOT AVAILABLE`, remaining days, and errors;
- notify only when the result changes or user action is required;
- stop automatically at a chosen end time;
- keep passport numbers out of source control and user-facing logs.

The EES result is informational. It is not proof of visa approval and not a final decision on entry.

## Install

For offline inspection, download the skill ZIP and `SHA256SUMS` from the same
[release](https://github.com/Ferryyer/ees-stay-monitor-skill/releases).
Verify the ZIP's SHA-256 digest, then extract it and inspect `SKILL.md`.
下载压缩包后，先对照同版 `SHA256SUMS` 核对摘要，再解压查看。解压不会启动任务。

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
- [`scripts/check_window.py`](scripts/check_window.py) — optional offline deadline and date rollover check
- [`references/clock-check.md`](references/clock-check.md) — clock fields, examples and limits
- `references/monitor-template.md` — private heartbeat prompt template
- `references/official-behaviour.md` — official result semantics and time-sensitive caveats

## License

MIT
