# Heartbeat prompt template

Use only after the user approves the saved trip details, storage location, protected
input reference and stop time. Replace `<PRIVATE_INPUT_REFERENCE>` with the name of
a protected runtime input. Never paste the document number into this template. Keep
the filled prompt private. If the host cannot supply a protected input, leave the
monitor off and offer a one-time interactive check.

```text
On each run, open the official EU EES “Check how long you can stay” page at
https://travel-europe.europa.eu/ees/check-how-long-you-can-stay and submit at
most one query using this exact trip:

- Travel-document type: <DOCUMENT_TYPE>
- Protected document input reference: <PRIVATE_INPUT_REFERENCE>
- Issuing country: <ISSUING_COUNTRY>
- Intended entry date: <DD-MM-YYYY>
- Intended exit date: <DD-MM-YYYY>
- EES destination country: <DESTINATION>

Resolve the input privately only for the official form. If it is unavailable, or the
official host cannot be verified, stop before submitting and request user action.
Never show the resolved value or use the reference itself as a document number.

Read and normalize the result as OK, NOT OK, NOT AVAILABLE, or ERROR, including
remaining authorised days when displayed. Compare it with the last saved result.
Stay quiet when both the result and required action are unchanged. Notify only on
the first usable result, a result change, a new failure, or new required user
action. Include the check time in <TIMEZONE>, old result, new result, and remaining
days when available.

If a CAPTCHA or anti-bot challenge appears, do not bypass or solve it. Ask the user
to complete or explicitly take over that step. Treat the same unresolved challenge
as unchanged state and do not repeat the alert until the user responds or the
challenge changes.

Submit the travel-document number only to the official travel-europe.europa.eu
page. Do not expose it in progress messages, screenshots, logs, files, or any other
website. Stop checking after <STOP_TIME_WITH_TIMEZONE>.

Every result notice must say that EES is informational: it is not a formal visa
approval and not a final permission to enter. An OK result or a NOT OK → OK change
is only a signal to verify through official visa channels.
```

For a future trip, include both entry and exit dates. Keep the schedule outside the
prompt in the automation's recurrence setting.
