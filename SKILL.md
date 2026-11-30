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

Before querying, obtain only the missing values that the form needs:

- travel-document type;
- travel-document number;
- issuing country;
- intended entry date;
- intended exit date when checking a complete future trip;
- EES destination country.

For a recurring monitor, also resolve the schedule, timezone, and stop time. Prefer a clear end condition no later than the trip's end unless the user asks otherwise.

Treat the travel-document number as sensitive personal data. Never put it in a repository, source file, example, screenshot, shell history, or ordinary progress message. Do not repeat the complete number back to the user. Submit it only to the official `travel-europe.europa.eu` form. A user who asks to create a monitor and supplies the number has authorised storing it in that monitor's private prompt; disclose that storage location once, without echoing the number.

## One-time check

1. Open the official page in a browser with JavaScript enabled.
2. Enter the user's values exactly. Use both entry and exit dates for a future-trip calculation.
3. If the site presents a CAPTCHA or anti-bot challenge, follow the hard stop in the result table below.
4. Submit once and read the actual result area, not explanatory text elsewhere on the page.
5. Report the result as one of `OK`, `NOT OK`, `NOT AVAILABLE`, or `ERROR`, plus remaining authorised days when shown and the check time with timezone.
6. Clear the document number from the visible form when practical.

Never infer a successful result from the words “OK” or “not OK” in instructions, examples, or accessibility text. Preserve the site's wording if the result is ambiguous. Apply the result table before reporting.

## Recurring monitor

When the Codex automation tool is available, create or update a thread heartbeat. Keep the monitor in the current task unless the user explicitly requests a standalone scheduled job.

The saved prompt must:

- identify the official URL and all private trip inputs;
- perform at most one submission per scheduled run;
- persist the current normalized result and compare it with the prior run;
- stay silent when the result and required action are unchanged;
- notify on the first usable result, any result change, a new failure, or new user action;
- treat one unresolved CAPTCHA as unchanged state and avoid repeat alerts until the user responds or the challenge changes;
- carry forward the result table's hard stop and unusual-result routing, including where to find the official-behaviour reference;
- include the check time, old result, new result, and remaining days when available;
- stop at the agreed end time;
- never send the document number to another website.

Do not expose a raw recurrence rule to the user.

If no scheduling capability is available, perform the one-time check and explain that a persistent monitor was not created. Do not silently substitute an operating-system cron job.

## Result & Exception Dispatch

Apply the CAPTCHA hard stop first. For a returned result, resolve any unusual-result guidance before deciding whether the monitor should send a notice.

| Observed state | Action |
| --- | --- |
| CAPTCHA or anti-bot challenge | Stop immediately and ask the user to complete or explicitly take over that step. Never bypass, solve, outsource, or retry the challenge. A monitor must stay paused on the same unresolved challenge and suppress repeat alerts until the user responds or the challenge changes. |
| Monitor result and required action unchanged | Stay silent. Preserve the last normalized result for comparison. |
| First usable monitor result, result change, new failure, or new user action | Send one notice with check time and timezone, previous and current result, remaining days when shown, and any required action. |
| `NOT AVAILABLE`, `ERROR`, or historical-stay edge case | Follow the unusual-result route above and check current official notices. Preserve the returned state and explain the applicable limitation. |
| `NOT OK` → `OK` | Follow the unusual-result route above and check current official notices. Describe the change only as a signal to verify through official visa channels. |

Every result notice must say that EES provides informational authorised-stay guidance. Formal visa and final border-entry decisions rest with the relevant authorities.

## Completion

For a one-time check, state the normalized result, remaining days if present, timestamp, and any limitation. For a monitor, state its user-facing name, cadence, quiet-notification behavior, end time, and whether the first successful result has been obtained. Never include the full travel-document number in the completion message.
