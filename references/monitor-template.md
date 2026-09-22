# Heartbeat prompt template

Replace every angle-bracket placeholder before creating the heartbeat. The completed prompt is private automation state and must not be committed to a repository.

```text
On each run, open the official EU EES “Check how long you can stay” page at
https://travel-europe.europa.eu/ees/check-how-long-you-can-stay and submit at
most one query using this exact trip:

- Travel-document type: <DOCUMENT_TYPE>
- Travel-document number: <DOCUMENT_NUMBER>
- Issuing country: <ISSUING_COUNTRY>
- Intended entry date: <DD-MM-YYYY>
- Intended exit date: <DD-MM-YYYY>
- EES destination country: <DESTINATION>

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
