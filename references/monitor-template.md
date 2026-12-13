# Private monitor prompt template

Use only after the user approves the saved trip details, storage location, protected
input reference and stop time. Replace the input reference with a non-sensitive name.
Keep the filled prompt private. If the host cannot supply protected input at runtime,
leave monitoring off and offer a one-time interactive check.

Choose dates for the agreed question. For today, omit both dates. For a future
arrival, include the entry date. For a current stay with planned departure, include
the exit date. For remaining days after a future trip, include both. Replace an unused
date placeholder with the word `omit`. Never type that word into the form.
Keep the approved schedule in the host's scheduling settings. Confirm a dated
cutoff, IANA time zone and corresponding UTC offset. A skipped local time needs
a different approved time. A repeated time needs an explicit choice of offset.
See the optional [offline time check](clock-check.md) for clock-only examples.

```text
Before opening a browser, check the current time against <STOP_TIME_WITH_TIMEZONE>.
At or after that instant stop without a query. If a CAPTCHA or anti-bot challenge
is unresolved, stay paused. Do not reopen the form or alert again while waiting.
Compare instants in UTC. If the cutoff is ambiguous or the clock cannot be
verified, pause before opening the page. Remember this attempt's start instant
only during the attempt.

Use only the official HTTPS page at
https://travel-europe.europa.eu/ees/check-how-long-you-can-stay
Verify the actual form and host before resolving any input. Stop if unavailable.
Use these approved trip details only for the agreed question.

- Travel-document type: <DOCUMENT_TYPE>
- Protected document input reference: <PRIVATE_INPUT_REFERENCE>
- Issuing country: <ISSUING_COUNTRY>
- Intended entry date: <ENTRY_DATE_OR_OMIT>
- Intended exit date: <EXIT_DATE_OR_OMIT>
- EES destination country: <DESTINATION>

Leave dates marked omit blank. Resolve the protected input privately at runtime.
If unavailable, stop before submission and request user action. Never use the
reference as the document number. Do not include the resolved value in chat,
files, screenshots, saved prompts, logs, notifications or any other website.

Check the stop time again before submitting and after any handoff. At or after
the cutoff, stop. If the local day or the form's displayed date has changed,
pause and verify the reference date and the original question. Never infer
an actual arrival or change trip dates. Keep the last confirmed EES reply
unchanged during a clock pause. A clock check is never an EES result.

Make at most one submission per
run. A handoff completed by the user counts as that submission. At any sign
of a CAPTCHA or anti-bot challenge, pause for the user immediately. Never
bypass, solve, outsource or retry it.

Read only the fresh result area for the current submission. Match the complete
reply (OK, NOT OK or NOT AVAILABLE). Record remaining days separately. Preserve
zero days as zero and missing days as unknown. No fresh reply means a local
ERROR, including a timeout or a page that fails to load. Do not reuse old
answers. Consult references/official-behaviour.md and current official notices
for unusual results, a NOT OK to OK change, or a historical-stay question.

Keep the last official reply separate from the latest attempt for this trip.
Compare status, remaining days and required action. Ignore timestamp-only changes.
Notify once for a first reply, a change, a new failure or recovery. Stay silent
on unchanged repeats. Include the previous and current state, remaining days
when shown, required action and check time in <TIMEZONE>. Store only these
minimal comparison fields. Do not save page contents. A different trip requires
fresh approval and a new baseline.

Each result notice must explain that EES guidance is informational. Visa and
final entry decisions belong to the relevant authorities.
```
