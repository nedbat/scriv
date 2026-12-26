"""Tests of scriv/changelog.py"""

from textwrap import dedent

import pytest

from scriv.changelog import Changelog, Fragment
from scriv.config import Config

A = dedent("""\
    Hello
    Goodbye
    """)

B = dedent("""\
    Now
    more than
    ever.
    """)

BODY = dedent("""\
    2022-09-13
    ==========

    Added
    -----

    - Wrote tests for Changelog.

    2022-02-25
    ==========

    Added
    -----

    - Now you can send email with this tool.

    Fixed
    -----

    - Launching missiles no longer targets ourselves.

    - Typos corrected.
    """)

BODY_SECTIONS = {
    "2022-09-13": [
        "Added\n-----",
        "- Wrote tests for Changelog.",
    ],
    "2022-02-25": [
        "Added\n-----",
        "- Now you can send email with this tool.",
        "Fixed\n-----",
        "- Launching missiles no longer targets ourselves.",
        "- Typos corrected.",
    ],
}


@pytest.mark.parametrize(
    "text",
    [
        BODY,
        ".. INSERT\n" + BODY,
        A + "(INSERT)\n" + BODY,
        A + "INSERT\n" + BODY + ".. END\n",
        A + ".. INSERT\n" + BODY + "(END)\n" + B,
        BODY + ".. END\n",
        BODY + ".. END\n" + B,
    ],
)
def test_round_trip(text, temp_dir):
    path = temp_dir / "foo.rst"
    config = Config(start_marker="INSERT", end_marker="END")
    path.write_text(text)
    changelog = Changelog(path, config)
    changelog.read()
    assert changelog.entries() == BODY_SECTIONS
    changelog.write()
    assert path.read_text() == text


def test_fragment_read_utf8(temp_dir):
    path = temp_dir / "change.rst"
    path.write_bytes("- Fixed café ☕".encode("utf-8"))
    fragment = Fragment(path)
    fragment.read()
    assert fragment.content == "- Fixed café ☕"


def test_fragment_write_utf8(temp_dir):
    path = temp_dir / "change.rst"
    fragment = Fragment(path, content="- Fixed café ☕")
    fragment.write()
    assert path.read_bytes() == "- Fixed café ☕".encode("utf-8")
