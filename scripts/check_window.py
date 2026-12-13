"""Check a local stop time offline. Never opens the EES form or schedules work."""

import json
import re
import struct
import sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

UTC = timezone.utc
MAX_INPUT = 1024
STAMP = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T(?:[01][0-9]|2[0-3]):[0-5][0-9](?::[0-5][0-9])?"
    r"(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])?"
)


def timestamp(value):
    if (
        not isinstance(value, str)
        or not STAMP.fullmatch(value)
        or value.endswith("-00:00")
    ):
        raise ValueError
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def deadline(value, zone):
    """Resolve a wall time by round-tripping each possible fold through UTC."""
    stamp = timestamp(value)
    local = stamp.replace(tzinfo=None)
    candidates = set()
    for fold in (0, 1):
        instant = local.replace(tzinfo=zone, fold=fold).astimezone(UTC)
        if instant.astimezone(zone).replace(tzinfo=None) == local:
            candidates.add(instant)
    if not candidates:
        return None, "nonexistent_local_time"
    if stamp.tzinfo is not None:
        instant = stamp.astimezone(UTC)
        if instant not in candidates:
            return None, "offset_mismatch"
        return instant, None
    if len(candidates) > 1:
        return None, "ambiguous_local_time"
    return candidates.pop(), None


def check_window(settings, *, now=None):
    """Return only a clock decision and a reason, never a travel result."""
    try:
        if not isinstance(settings, dict) or settings.keys() - {
            "timezone",
            "stop_local",
            "started_at",
        }:
            raise ValueError
        key = settings.get("timezone")
        if not isinstance(key, str) or not re.fullmatch(
            r"UTC|[A-Za-z_+-]+(?:/[A-Za-z0-9_+-]+)+", key
        ):
            return "pause", "invalid_timezone"
        try:
            zone = UTC if key == "UTC" else ZoneInfo(key)
        except (
            ZoneInfoNotFoundError,
            ValueError,
            OSError,
            EOFError,
            struct.error,
            OverflowError,
        ):
            # Missing and malformed local zone files both prevent a reliable comparison.
            return "pause", "timezone_unavailable"
        stop, problem = deadline(settings.get("stop_local"), zone)
        if problem:
            return "pause", problem
        if now is None:
            now = datetime.now(UTC)
        if now.tzinfo is None or now.utcoffset() is None:
            raise ValueError
        current = now.astimezone(UTC)
        if current >= stop:
            return "stop", "deadline_reached"
        if "started_at" in settings:
            start = timestamp(settings["started_at"])
            if start.tzinfo is None:
                return "pause", "start_needs_offset"
            if start.astimezone(UTC) > current:
                return "pause", "clock_order"
            if start.astimezone(zone).date() != current.astimezone(zone).date():
                return "pause", "local_day_changed"
        return "within_window", "before_deadline"
    except (ValueError, OverflowError, OSError):
        return "pause", "invalid_input"


def unique_fields(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError
    return result


def read_window(stream):
    """Reject unknown or duplicate inputs. Avoid echoing malformed data in errors."""
    try:
        raw = stream.read(MAX_INPUT + 1)
        if len(raw) > MAX_INPUT:
            raise ValueError
        return check_window(
            json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields)
        )
    except (ValueError, OSError, RecursionError):
        return "pause", "invalid_input"


def demo():
    """Show one complete synthetic example set, or a single pause result."""
    now = timestamp("2026-10-25T01:00Z")
    examples = []
    for suffix, expected in (
        ("+02:00", ("stop", "deadline_reached")),
        ("+01:00", ("within_window", "before_deadline")),
        ("", ("pause", "ambiguous_local_time")),
    ):
        data = {"timezone": "Europe/Paris", "stop_local": "2026-10-25T02:30" + suffix}
        decision, reason = check_window(data, now=now)
        if (decision, reason) != expected:
            if reason != "timezone_unavailable":
                reason = "demo_rule_mismatch"
            print(
                json.dumps({"demo": "unavailable", "window": "pause", "reason": reason})
            )
            print(
                "Cannot verify the Paris clock examples. Check the system time zone data "
                "or install tzdata in this Python environment, then rerun --demo.",
                file=sys.stderr,
            )
            return 2
        examples.append(
            {"demo": suffix or "unspecified", "window": decision, "reason": reason}
        )
    for example in examples:
        print(json.dumps(example))
    return 0


def main():
    if sys.argv[1:] == ["--demo"]:
        return demo()
    if sys.argv[1:] in (["-h"], ["--help"]):
        print(
            "Supply timezone, stop_local and optional started_at as one JSON object on stdin."
        )
        print("Only clock fields are accepted. Use --demo to try synthetic times.")
        print(
            "Named zones need system IANA data or the tzdata package. Keep the agreed zone."
        )
        return 0
    decision, reason = (
        ("pause", "invalid_input") if sys.argv[1:] else read_window(sys.stdin.buffer)
    )
    print(json.dumps({"window": decision, "reason": reason}))
    return {"within_window": 0, "stop": 1, "pause": 2}[decision]


if __name__ == "__main__":
    raise SystemExit(main())
