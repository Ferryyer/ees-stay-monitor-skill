# EES Stay Monitor Skill

A Codex skill for one-time checks and quiet recurring monitoring of the official EU Entry/Exit System (EES) authorised-stay result.

It can:

- check a future trip on the official EU EES page;
- monitor `OK`, `NOT OK`, `NOT AVAILABLE`, remaining days, and errors;
- notify only when the result changes or user action is required;
- stop automatically at a chosen end time;
- keep passport numbers out of source control and user-facing logs.

The EES result is informational. It is not proof of visa approval and not a final decision on entry.

## Install

Clone the repository into your Codex skills directory:

```bash
git clone https://github.com/Ferryyer/ees-stay-monitor-skill.git ~/.codex/skills/ees-stay-monitor
```

Restart Codex if the skill is not discovered immediately.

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
