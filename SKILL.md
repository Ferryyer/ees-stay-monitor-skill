---
name: ees-stay-monitor
description: >-
  Check or monitor a non-EU traveller's Schengen 90/180-day authorised stay and remaining days on the official EU Entry/Exit System (EES) calculator at travel-europe.europa.eu/ees/check-how-long-you-can-stay, with strict passport-privacy guardrails.
  Use when the user wants to check EU EES stay limits, calculate Schengen short-stay remaining days for future entry and exit dates, interpret an EES result mid-task, or set up quiet recurring alerts for EES status changes (OK, NOT OK, NOT AVAILABLE, e.g. NOT OK → OK).
  触发词：欧盟 EES 停留天数查询、申根 90/180 天停留期计算、欧洲出入境停留监控、EES 状态变更提醒。
  Do NOT use as legal proof of visa approval or border-entry guarantee, for ETIAS applications, with unofficial third-party calculators, or to bypass CAPTCHAs.
license: MIT
---

# EES Stay Monitor

Use the official EU EES authorised-stay tool to perform a one-time check or create a quiet recurring monitor:

`https://travel-europe.europa.eu/ees/check-how-long-you-can-stay`

## Mode & Reference Routing

Read only the reference matching the active workflow or condition; do not preload all references at startup.

| Active workflow or condition | Next step |
| --- | --- |
| One-time check | Follow `One-time check` directly. |
| Set up or update a recurring monitor or thread heartbeat | Read [the monitor template](references/monitor-template.md) before composing the saved prompt. |
| `NOT AVAILABLE`, `ERROR`, `NOT OK` → `OK`, or a historical-stay edge case | Read [official behaviour and limits](references/official-behaviour.md) before interpreting the result. |

## Required trip data

Choose the question before asking for dates. Use the official form's current labels.
Collect the destination country, document type and issuing country only if missing.
Handle the document input separately under the privacy rules below.

| Question | Dates to supply |
| --- | --- |
| Remaining stay as of today | Leave optional dates blank. Confirm the query date on the form. |
| Future arrival | Supply the intended arrival date. |
| Current stay with planned departure | Supply the intended departure date. Do not invent a new arrival. |
| Remaining stay after a future trip | Supply both arrival and departure dates. |

Ask which question the user means if the scope is unclear. Do not silently substitute
today for a missing future date. Resolve ambiguous dates before submitting. For a
monitor, agree on the schedule, timezone and stop time. Prefer an end time no
later than the end of the trip unless the user asks otherwise. A change of trip
or date scope needs a fresh baseline and approval.

### Time boundaries

Keep the monitor clock separate from the date displayed by the official form.
Record a specific local cutoff with the agreed time zone and its UTC offset.
Resolve a skipped or repeated wall time with the user before saving it. Compare
instants in UTC, including after any delay or user handoff. Do not assume that
every daylight-saving change is one hour.

When available, the optional [offline time check](references/clock-check.md)
can check the cutoff without a browser. Give it clock fields only. An open
window says nothing about EES, document access or the user's approval. If the
clock is uncertain or the local day changes during an attempt, pause and verify
the date and original question. Never silently switch a planned trip to a
current-stay query.

### Document privacy

Let the user enter the document number directly on the official form when possible.
Otherwise use a protected runtime input supplied by the host. Never put the number in
chat, saved prompts, code, files, screenshots, logs, shell arguments or notifications.
Only use it on the official HTTPS form at `travel-europe.europa.eu`. Stop if the form
cannot be verified. Never infer permission to retain trip data from a one-time check.

Before saving a recurring request, explain which trip details and input reference
will be retained, where, and when checks end. Obtain explicit approval for that scope.
The reference must be a non-sensitive name that the host resolves privately at runtime.
If that facility is unavailable, offer an interactive check and leave monitoring off.

## One-time check

1. Open the official page with JavaScript enabled and verify the HTTPS host. If only a loading shell, an error page or an unverified redirect appears, stop before requesting document input.
2. Check for a CAPTCHA or anti-bot challenge at every step. Stop immediately if one appears.
3. Follow the document privacy rules. Enter only the dates selected above. Use the format shown on the form. Recheck the displayed reference date after a delay or handoff.
4. Submit once. Wait for a fresh reply to this submission in the result area. If the user already submitted during a handoff, read that reply without submitting again.
5. Report the status and remaining days separately, with the check time and timezone. Apply the table below. Clear the visible document field when practical.

A previous trip's result, help text, examples, page titles or generic error messages cannot
establish the current reply. If a response cannot be attributed to this submission, report
a check failure without guessing a result or retrying.

## Recurring monitor

Check that both scheduling and the approved protected input are available before enabling a monitor. Keep it in the current task unless the user requests a standalone job.

The saved prompt must:

- identify the official URL, approved trip details and a non-sensitive runtime input reference;
- check the agreed stop time before opening a browser and again before submitting. At or after that instant, stop without another query;
- recheck the clock after a handoff. If the local or displayed date changed, verify the original question before continuing. A time check never counts as a new EES reply.
- stay paused on an unresolved challenge. Do not reopen the form or retry while waiting for the user;
- stop before submission if the reference is missing or cannot be resolved privately;
- perform at most one submission per scheduled run;
- compare only within the same approved trip. Store the last official reply separately from the latest attempt, using only normalized status, remaining days or unknown, required action and check time;
- notify on the first reply, a change of status or remaining days, a new failure, recovery or a change of required action. Stay silent on unchanged repeats. A new timestamp alone is never a change;
- carry forward the result table's hard stop and unusual-result routing, including where to find the official-behaviour reference;
- include the check time, old result, new result, and remaining days when available;
- stop at the agreed end time;
- never send the document number to another website.

Do not expose a raw recurrence rule to the user.

If scheduling is unavailable, explain that monitoring is off and offer an interactive check. Do not substitute an operating-system cron job.

## Result & Exception Dispatch

Apply the CAPTCHA hard stop first. For a returned result, resolve any unusual-result guidance before deciding whether the monitor should send a notice.

| Observed state | Action |
| --- | --- |
| CAPTCHA or anti-bot challenge | Pause immediately for the user. Never bypass, solve, outsource or retry it. Do not send repeated notices about the same pending challenge. |
| No fresh answer or an unverified page | Record a local `ERROR` with a short reason. Say no official reply was obtained. Do not substitute the last reply or label a network failure `NOT AVAILABLE`. |
| Explicit `OK` or `NOT OK` in the current answer | Use the whole status field. `NOT OK` contains `OK`. Report zero days as zero. If only the day count is unavailable, keep the status and mark days unknown. |
| Explicit `NOT AVAILABLE` in the current answer | Preserve that reply. Use the official-behaviour reference and review the notices on the site. Do not infer a denial or a day count. |
| `NOT OK` → `OK` or historical-stay edge case | Review current official notices. For a status change, suggest checking the relevant official channels without drawing a visa conclusion. |
| Repeated check | Apply the comparison rules above after classifying the attempt. A recovered check can match the last official reply and still resolve a previous error. |

Every result notice must say that EES provides informational authorised-stay guidance. Formal visa and final border-entry decisions rest with the relevant authorities.

## Completion

For a one-time check, state the reply or check failure, remaining days if present, timestamp and any limitation. For a monitor, state its user-facing name, cadence, quiet-notification behavior, end time, and whether the first successful result has been obtained. Never include the full travel-document number in the completion message.
