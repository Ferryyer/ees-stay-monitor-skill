"""Synthetic clock checks. No traveller details, browser, network or scheduler."""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from unittest.mock import patch
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "check_window.py"
spec = importlib.util.spec_from_file_location("check_window", SCRIPT)
window = importlib.util.module_from_spec(spec)
spec.loader.exec_module(window)


class WindowTests(unittest.TestCase):
    def check(self, stop, now, *, zone="Europe/Paris", start=None):
        data = {"timezone": zone, "stop_local": stop}
        if start is not None:
            data["started_at"] = start
        return window.check_window(data, now=datetime.fromisoformat(now))

    def test_end_is_exclusive_and_compared_as_an_instant(self):
        stop = "2026-12-20T18:00+01:00"
        self.assertEqual(
            self.check(stop, "2026-12-20T16:59:59+00:00")[0], "within_window"
        )
        for clock in (
            "2026-12-20T09:00-08:00",
            "2026-12-21T01:00+08:00",
            "2026-12-21T10:00+00:00",
        ):
            self.assertEqual(self.check(stop, clock), ("stop", "deadline_reached"))

    def test_repeated_time_needs_the_approved_offset(self):
        stop = "2026-10-25T02:30"
        now = "2026-10-25T01:00+00:00"
        self.assertEqual(self.check(stop, now), ("pause", "ambiguous_local_time"))
        self.assertEqual(self.check(stop + "+02:00", now)[0], "stop")
        self.assertEqual(self.check(stop + "+01:00", now)[0], "within_window")
        self.assertEqual(self.check(stop + "+03:00", now), ("pause", "offset_mismatch"))

        # The second 02:10 is later than the first 02:30.
        current = datetime(2026, 10, 25, 2, 10, tzinfo=ZoneInfo("Europe/Paris"), fold=1)
        settings = {"timezone": "Europe/Paris", "stop_local": stop + "+02:00"}
        self.assertEqual(window.check_window(settings, now=current)[0], "stop")

    def test_forward_gap_and_skipped_day_do_not_roll_forward(self):
        now = "2026-03-28T01:00+00:00"
        for stop in (
            "2026-03-29T02:30",
            "2026-03-29T02:30+01:00",
            "2026-03-29T02:30+02:00",
        ):
            self.assertEqual(self.check(stop, now), ("pause", "nonexistent_local_time"))
        self.assertEqual(
            self.check(
                "2011-12-30T12:00", "2011-12-29T10:00+00:00", zone="Pacific/Apia"
            ),
            ("pause", "nonexistent_local_time"),
        )

    def test_transition_does_not_assume_a_one_hour_change(self):
        repeated = "2026-04-05T01:45"
        now = "2026-04-04T15:00+00:00"
        zone = "Australia/Lord_Howe"
        self.assertEqual(
            self.check(repeated, now, zone=zone)[1], "ambiguous_local_time"
        )
        self.assertEqual(self.check(repeated + "+11:00", now, zone=zone)[0], "stop")
        self.assertEqual(
            self.check(repeated + "+10:30", now, zone=zone)[0], "within_window"
        )
        self.assertEqual(
            self.check("2026-10-04T02:15", now, zone=zone)[1], "nonexistent_local_time"
        )

    def test_local_midnight_rechecks_the_date_without_changing_the_deadline(self):
        start, now = "2026-06-01T21:59:59Z", "2026-06-01T22:00+00:00"
        self.assertEqual(
            self.check("2026-06-02T07:00", now, start=start),
            ("pause", "local_day_changed"),
        )
        self.assertEqual(
            self.check("2026-06-02T00:00", now, start=start),
            ("stop", "deadline_reached"),
        )
        self.assertEqual(
            self.check(
                "2026-06-02T07:00", "2026-06-02T00:00+00:00", start="2026-06-01T23:59Z"
            )[0],
            "within_window",
        )

    def test_clock_order_and_unzoned_start(self):
        stop, now = "2026-05-20T16:00", "2026-05-20T13:00+00:00"
        self.assertEqual(
            self.check(stop, now, start="2026-05-20T13:01Z")[1], "clock_order"
        )
        self.assertEqual(
            self.check(stop, now, start="2026-05-20T12:00")[1], "start_needs_offset"
        )
        self.assertEqual(
            self.check(stop, "2026-05-20T12:00"), ("pause", "invalid_input")
        )

    def test_invalid_time_and_missing_zone_data_pause(self):
        now = "2026-01-01T00:00+00:00"
        for bad in (
            "today",
            None,
            True,
            [],
            "2026-02-29T12:00",
            "2026-10-25T02:30+00:60",
            "2026-04-01T00:00-00:00",
            "2026-04-01T24:00",
            "2026-04-01T24:00:00",
            "2026-04-01T02:00+25:00",
        ):
            with self.subTest(value=bad):
                self.assertEqual(self.check(bad, now)[0], "pause")
        stop = "2026-04-01T02:00"
        for zone in (None, "", "CST", "../localtime", "Europe/Unknown"):
            self.assertEqual(self.check(stop, now, zone=zone)[0], "pause")
        with patch.object(window, "ZoneInfo", side_effect=ZoneInfoNotFoundError):
            self.assertEqual(self.check(stop, now), ("pause", "timezone_unavailable"))
            self.assertEqual(
                self.check(stop + "Z", now, zone="UTC")[0], "within_window"
            )

    def test_unknown_and_duplicate_keys_are_rejected(self):
        for data in (
            b"{}",
            b"null",
            b"[]",
            b"\xff",
            b"[" * 1100,
            b'{"timezone":"UTC","timezone":"UTC","stop_local":"2000-01-01T00:00Z"}',
            b'{"timezone":"UTC","stop_local":"2000-01-01T00:00Z","now":"1990-01-01T00:00Z"}',
        ):
            self.assertEqual(window.read_window(BytesIO(data))[0], "pause")
        self.assertEqual(
            window.check_window({}, now=datetime.now(timezone.utc))[0], "pause"
        )

    def test_offline_demo_matches_the_readme(self):
        result = subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(SCRIPT), "--demo"],
            capture_output=True,
            check=True,
            encoding="utf-8",
        )
        self.assertEqual(result.stderr, "")
        self.assertIn(result.stdout, (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertEqual(
            [json.loads(line)["window"] for line in result.stdout.splitlines()],
            ["stop", "within_window", "pause"],
        )

    def test_cli_is_offline_and_never_echoes_unexpected_input(self):
        with tempfile.TemporaryDirectory() as root:
            for params, payload, expected, decision in (
                ([], b'{"timezone":"UTC","stop_local":"2000-01-01T00:00Z"}', 1, "stop"),
                (
                    [],
                    b'{"timezone":"UTC","stop_local":"9998-01-01T00:00Z"}',
                    0,
                    "within_window",
                ),
                ([], b'{"extra":"omit-this-value"}', 2, "pause"),
                (["omit-this-value"], b"", 2, "pause"),
            ):
                result = subprocess.run(
                    [sys.executable, "-I", "-S", "-B", str(SCRIPT), *params],
                    input=payload,
                    check=False,
                    capture_output=True,
                    cwd=root,
                )
                self.assertEqual(result.returncode, expected)
                self.assertEqual(result.stderr, b"")
                self.assertNotIn(b"omit-this-value", result.stdout)
                body = json.loads(result.stdout)
                self.assertEqual(set(body), {"window", "reason"})
                self.assertEqual(body["window"], decision)
            self.assertEqual(list(Path(root).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
