"""Offline checks only. No browser session, real document data or scheduled runs."""

import json
from pathlib import Path
import re
from urllib.parse import urlsplit

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
SKILL = (ROOT / "SKILL.md").read_text(encoding="utf-8")
TEMPLATE = (ROOT / "references/monitor-template.md").read_text(encoding="utf-8")


def test_discovery_metadata():
    prefix, header, body = SKILL.split("---", 2)
    assert not prefix and body.strip()
    metadata = yaml.safe_load(header)
    name = metadata["name"]
    assert re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*", name)
    assert len(name) <= 64
    assert 0 < len(metadata["description"].strip()) <= 1024
    plugin = json.loads(
        (ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8")
    )
    assert plugin["name"] == name
    assert "." in plugin["skills"]
    ui = yaml.safe_load((ROOT / "agents/openai.yaml").read_text(encoding="utf-8"))
    assert f"${name}" in ui["interface"]["default_prompt"].split()


def test_references_are_bundled():
    targets = set(re.findall(r"\]\((references/[^)#]+)(?:#[^)]*)?\)", SKILL))
    assert {
        "references/clock-check.md",
        "references/monitor-template.md",
        "references/official-behaviour.md",
    } <= targets
    for target in targets:
        path = (ROOT / target).resolve()
        assert path.is_relative_to(ROOT / "references") and path.is_file()


def test_instructions_only_link_to_the_official_https_host():
    for text in (
        SKILL,
        TEMPLATE,
        (ROOT / "references/official-behaviour.md").read_text(encoding="utf-8"),
        (ROOT / "references/clock-check.md").read_text(encoding="utf-8"),
    ):
        urls = re.findall(r"https?://[^\s`)]+", text)
        if not urls:
            pytest.fail("An official EES page link is missing")
        for url in urls:
            parts = urlsplit(url)
            if (parts.scheme, parts.netloc) != ("https", "travel-europe.europa.eu"):
                pytest.fail("Review the destination of the EES link")


def test_monitor_template_keeps_private_inputs_as_placeholders():
    prompt = TEMPLATE.split("```text\n", 1)[1].split("```", 1)[0]
    fields = re.findall(r"^- [^:\n]+: (.*)$", prompt, flags=re.MULTILINE)
    if len(fields) != 6 or not all(
        re.fullmatch(r"<[A-Z_-]+>", field) for field in fields
    ):
        pytest.fail("Use placeholders for all trip inputs", pytrace=False)
    if fields.count("<PRIVATE_INPUT_REFERENCE>") != 1 or "<DOCUMENT_NUMBER>" in prompt:
        pytest.fail(
            "The saved prompt must refer to a protected runtime input", pytrace=False
        )
    assert "<TIMEZONE>" in prompt and "<STOP_TIME_WITH_TIMEZONE>" in prompt


def test_saved_request_can_omit_dates_and_expires_before_opening_or_submitting():
    prompt = " ".join(TEMPLATE.split("```text\n", 1)[1].split("```", 1)[0].split())
    for slot in ("ENTRY_DATE_OR_OMIT", "EXIT_DATE_OR_OMIT", "STOP_TIME_WITH_TIMEZONE"):
        assert prompt.count(f"<{slot}>") == 1
    assert prompt.index("<STOP_TIME_WITH_TIMEZONE>") < prompt.index("https://")
    assert "Check the stop time again before submitting" in prompt
    assert prompt.index("stay paused") < prompt.index("https://")
    assert "at most one submission" in prompt
    assert "references/official-behaviour.md" in prompt


def test_date_table_separates_current_stay_departure_from_future_arrival():
    section = SKILL.split("## Required trip data", 1)[1].split(
        "### Document privacy", 1
    )[0]
    rows = [
        line.split("|")[1:3] for line in section.splitlines() if line.startswith("| ")
    ]
    cases = {name.strip(): text.strip() for name, text in rows[2:]}
    assert len(cases) == 4
    assert "blank" in cases["Remaining stay as of today"]
    assert "arrival date" in cases["Future arrival"]
    assert "departure date" in cases["Current stay with planned departure"]
    assert "both" in cases["Remaining stay after a future trip"]


def test_examples_distinguish_local_failure_missing_days_and_explicit_zero():
    guide = (ROOT / "references/official-behaviour.md").read_text(encoding="utf-8")
    rows = [
        line.split("|")[1:3] for line in guide.splitlines() if line.startswith("| ")
    ]
    examples = {evidence.strip(): reply.strip() for evidence, reply in rows[2:]}
    assert examples["Answer `NOT OK`, remaining days `0`"] == "`NOT OK`, 0 days"
    assert examples["Answer `OK`, day count unavailable"] == "`OK`, days unknown"
    assert examples["Main answer `NOT AVAILABLE`"] == "`NOT AVAILABLE`, days unknown"
    assert any(
        "timeout" in k and "no fresh official reply" in v for k, v in examples.items()
    )
    assert any("CAPTCHA" in k and "no retry" in v for k, v in examples.items())


def test_handoff_does_not_reset_the_clock_or_the_submission_limit():
    prompt = " ".join(TEMPLATE.split("```text\n", 1)[1].split("```", 1)[0].split())
    assert "Compare instants in UTC" in prompt
    assert "after any handoff" in prompt
    assert "local day or the form's displayed date has changed" in prompt
    assert "A handoff completed by the user counts as that submission" in prompt
    assert "last confirmed EES reply unchanged during a clock pause" in prompt
