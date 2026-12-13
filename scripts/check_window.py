"""Check a local stop time offline. Never opens the EES form or schedules work."""

import json
import re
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
        zone = UTC if key == "UTC" else ZoneInfo(key)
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
    except ZoneInfoNotFoundError:
        return "pause", "timezone_unavailable"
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


def main():
    if sys.argv[1:] == ["--demo"]:
        now = timestamp("2026-10-25T01:00Z")
        for suffix in ("+02:00", "+01:00", ""):
            data = {
                "timezone": "Europe/Paris",
                "stop_local": "2026-10-25T02:30" + suffix,
            }
            decision, reason = check_window(data, now=now)
            print(
                json.dumps(
                    {
                        "demo": suffix or "unspecified",
                        "window": decision,
                        "reason": reason,
                    }
                )
            )
            if reason == "timezone_unavailable":
                return 2
        return 0
    if sys.argv[1:] in (["-h"], ["--help"]):
        print(
            "Supply timezone, stop_local and optional started_at as one JSON object on stdin."
        )
        print("Only clock fields are accepted. Use --demo to try synthetic times.")
        return 0
    decision, reason = (
        ("pause", "invalid_input") if sys.argv[1:] else read_window(sys.stdin.buffer)
    )
    print(json.dumps({"window": decision, "reason": reason}))
    return {"within_window": 0, "stop": 1, "pause": 2}[decision]


if __name__ == "__main__":
    raise SystemExit(main())
