"""Drive the CLI as a subprocess against a scripted browser."""

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import cast

import pytest

CLI = Path(__file__).resolve().parents[1] / "scripts" / "cli.py"
BASE = "https://www.linkedin.com/in/example-user/"
FORM = f"{BASE}details/experience/edit/forms/1/"
SETTINGS = "https://www.linkedin.com/mypreferences/d/categories/profile-visibility"
USAGE = 2
MISSING = 127
FULL_PAGE = 10

FAKE = r"""
import json, os, sys
from pathlib import Path
root = Path(os.environ["FAKE_ROOT"])
pages = json.loads((root / "pages.json").read_text("utf-8"))
state_file = root / "state.json"
state = json.loads(state_file.read_text("utf-8")) if state_file.exists() else {}
argv = sys.argv[1:]
with (root / "log.jsonl").open("a", encoding="utf-8") as log:
    log.write(json.dumps(argv) + "\n")
verbs = {"open", "wait", "get", "snapshot", "scrollintoview", "eval", "close"}
at = next(i for i, arg in enumerate(argv) if arg in verbs)
verb, rest = argv[at], argv[at + 1 :]
page = pages.get(state.get("url", ""), {})
if verb == "open":
    opens = state.get("opens", 0) + 1
    blank = opens <= pages.get("blank_opens", 0)
    url = "about:blank" if blank else pages.get(rest[0], {}).get("goto", rest[0])
    state = {"url": url, "round": 0, "opens": opens}
elif verb == "eval":
    state["round"] = state.get("round", 0) + 1
    last = len(page.get("snapshots", [""])) - 1
    done = state["round"] >= last and not page.get("endless")
    print(json.dumps({"lost": bool(page.get("lost")), "settled": done}))
elif verb == "snapshot":
    shots = page.get("snapshots", [""])
    print(shots[min(state.get("round", 0), len(shots) - 1)])
elif verb == "get" and rest[0] == "url":
    print(state.get("url", "about:blank"))
elif verb == "get" and rest[0] == "text":
    print(page.get("text", ""))
elif verb == "get" and rest[0] == "attr":
    print(page["hrefs"][rest[1]])
state_file.write_text(json.dumps(state), "utf-8")
"""

EXPERIENCE = """- link "Edit profile language" [ref=e1]
  - link "Edit Engineer at Contoso" [ref=e2]
  - link "Edit Senior Engineer at Contoso" [ref=e3]"""
DIALOG = """- textbox "Search" [ref=e9]
- dialog "Edit role" [ref=e10] clickable [onclick]
  - textbox "Job title*" [ref=e11]: Engineer
    - checkbox "I am currently working in this role" [checked=true, ref=e12]
  - textbox "Highlights, maximum 2,000 characters" [ref=e13]:
  - button "Save" [ref=e14]
- combobox "Select language" [expanded=false, ref=e15]: English"""


class Harness:
    """Hold one isolated CLI environment."""

    def __init__(self, root: Path) -> None:
        """Create the fake browser and an empty home."""
        self.root: Path = root
        self.fake: Path = root / "fake.py"
        _ = self.fake.write_text(FAKE, encoding="utf-8")
        (root / "home").mkdir()

    def run(
        self, pages: dict[str, object], *args: str, browser: bool = True
    ) -> tuple[int, dict[str, object]]:
        """Run the CLI and decode its only output object."""
        _ = (self.root / "pages.json").write_text(json.dumps(pages), encoding="utf-8")
        env = {
            key: value
            for key, value in os.environ.items()
            if not key.startswith("LYNKELYN_")
        } | {
            "HOME": str(self.root / "home"),
            "USERPROFILE": str(self.root / "home"),
            "FAKE_ROOT": str(self.root),
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONUTF8": "1",
        }
        if browser:
            env["LYNKELYN_BROWSER_CLI"] = str(self.fake)
        done = subprocess.run(
            [sys.executable, str(CLI), *args],
            capture_output=True,
            encoding="utf-8",
            env=env,
            check=False,
        )
        assert not done.stderr
        payload: object = json.loads(done.stdout)  # pyright: ignore[reportAny] - narrowed below
        assert isinstance(payload, dict)
        return done.returncode, {str(k): v for k, v in payload.items()}  # pyright: ignore[reportUnknownVariableType, reportUnknownArgumentType] - JSON keys

    def calls(self) -> list[list[str]]:
        """Return every argument list the browser received."""
        lines = (self.root / "log.jsonl").read_text(encoding="utf-8").splitlines()
        return [[str(a) for a in json.loads(line)] for line in lines]  # pyright: ignore[reportAny] - JSON log


@pytest.fixture
def harness(tmp_path: Path) -> Harness:
    """Provide a fresh environment."""
    return Harness(tmp_path)


def dig(value: object, *path: str | int) -> object:
    """Walk decoded JSON."""
    for key in path:
        if isinstance(value, dict):
            value = cast("dict[str | int, object]", value)[key]
        else:
            assert isinstance(value, list)
            assert isinstance(key, int)
            value = cast("list[object]", value)[key]
    return value


def skill_lines(count: int) -> str:
    """Build a skills snapshot."""
    return "\n".join(
        f'- link "Edit Skill {n} skill" [ref=e{n}]' for n in range(1, count + 1)
    )


def test_read_collects_lazy_entries_and_drops_footer(harness: Harness) -> None:
    """Entries that appear after scrolling are kept; suggestions are not."""
    page = {
        "snapshots": [skill_lines(10), skill_lines(13)],
        "text": "Skills\n\nSkill 1\n\nWho your viewers also viewed\n\nStranger",
    }
    code, out = harness.run(
        {f"{BASE}details/skills/": page}, "read", "skills", "--vanity", "example-user"
    )
    assert code == 0
    assert dig(out, "data", "pages", 0, "entries") == [
        f"Skill {n}" for n in range(1, 14)
    ]
    assert dig(out, "data", "pages", 0, "maybe_partial") is False
    assert dig(out, "data", "pages", 0, "text") == "Skills\n\nSkill 1"


def test_full_page_is_flagged_as_maybe_partial(harness: Harness) -> None:
    """A list that stops at a page boundary is not reported as complete."""
    page = {"snapshots": [skill_lines(FULL_PAGE)], "text": "Skills"}
    _, out = harness.run(
        {f"{BASE}details/skills/": page}, "read", "skills", "--vanity", "example-user"
    )
    assert dig(out, "data", "pages", 0, "maybe_partial") is True


def test_list_that_never_settles_is_partial(harness: Harness) -> None:
    """Scrolling has a limit, and reaching it is reported."""
    page = {"snapshots": [skill_lines(3)], "text": "Skills", "endless": True}
    code, out = harness.run(
        {f"{BASE}details/skills/": page}, "read", "skills", "--vanity", "example-user"
    )
    assert code == 0
    assert dig(out, "data", "pages", 0, "settled") is False
    assert dig(out, "data", "pages", 0, "maybe_partial") is True


def test_page_lost_while_scrolling_is_not_a_short_list(harness: Harness) -> None:
    """A vanished page is retried once and never reported as complete."""
    page = {"snapshots": [skill_lines(3)], "text": "Skills", "lost": True}
    code, out = harness.run(
        {f"{BASE}details/skills/": page}, "read", "skills", "--vanity", "example-user"
    )
    assert code == 1
    assert dig(out, "error", "code") == "browser_unavailable"
    assert sum("open" in call for call in harness.calls()) == USAGE


def test_launch_flags_only_on_first_open_and_session_closes(harness: Harness) -> None:
    """Later opens reuse the browser, and the session is released."""
    code, _ = harness.run(
        {}, "read", "courses", "honors", "--vanity", "example-user", "--settle-ms", "1"
    )
    opens = [call for call in harness.calls() if "open" in call]
    assert code == 0
    assert ["--profile" in call for call in opens] == [True, False]
    assert harness.calls()[-1][-1] == "close"


def test_blank_relaunch_recovers_once(harness: Harness) -> None:
    """One blank relaunch is retried with the login profile."""
    pages: dict[str, object] = {"blank_opens": 1}
    code, _ = harness.run(pages, "read", "profile", "--vanity", "example-user")
    opens = [call for call in harness.calls() if "open" in call]
    assert code == 0
    assert all("--profile" in call for call in opens)


def test_repeated_blank_relaunch_fails(harness: Harness) -> None:
    """The retry has a limit."""
    code, out = harness.run(
        {"blank_opens": 9}, "read", "profile", "--vanity", "example-user"
    )
    assert code == 1
    assert dig(out, "error", "code") == "browser_unavailable"


@pytest.mark.parametrize(
    ("target", "expected"),
    [
        ("https://www.linkedin.com/checkpoint/challenge/x", "blocked"),
        ("https://www.linkedin.com/authwall?x=1", "blocked"),
        ("https://www.linkedin.com.example.test/in/example-user/", "unexpected_origin"),
    ],
)
def test_walls_stop_without_retry(harness: Harness, target: str, expected: str) -> None:
    """A wall ends the command after one open and still closes the session."""
    code, out = harness.run(
        {BASE: {"goto": target}}, "read", "profile", "--vanity", "example-user"
    )
    calls = harness.calls()
    assert code == 1
    assert dig(out, "error", "code") == expected
    assert sum("open" in call for call in calls) == 1
    assert calls[-1][-1] == "close"


def form_pages(href: str) -> dict[str, object]:
    """Build an experience list and one form."""
    return {
        f"{BASE}details/experience/": {
            "snapshots": [EXPERIENCE],
            "hrefs": {"@e2": href},
        },
        FORM: {"snapshots": [DIALOG]},
    }


def test_form_lists_dialog_fields_only(harness: Harness) -> None:
    """An exact name wins, and fields outside the dialog are excluded."""
    code, out = harness.run(
        form_pages(FORM),
        "form",
        "experience",
        "engineer at contoso",
        "--vanity",
        "example-user",
    )
    assert code == 0
    assert dig(out, "data", "entry") == "Engineer at Contoso"
    fields = cast("list[object]", dig(out, "data", "fields"))
    assert [dig(item, "label") for item in fields] == [
        "Job title*",
        "I am currently working in this role",
        "Highlights, maximum 2,000 characters",
    ]
    assert dig(out, "data", "fields", 0, "value") == "Engineer"
    assert dig(out, "data", "fields", 1, "checked") is True


@pytest.mark.parametrize(
    ("entry", "expected"),
    [("contoso", "ambiguous_entry"), ("fabrikam", "entry_not_found")],
)
def test_form_never_guesses(harness: Harness, entry: str, expected: str) -> None:
    """Anything but one match fails."""
    code, out = harness.run(
        form_pages(FORM), "form", "experience", entry, "--vanity", "example-user"
    )
    assert code == 1
    assert dig(out, "error", "code") == expected


def test_same_name_entries_stay_separate(harness: Harness) -> None:
    """Entries that share a label are counted and selected one by one."""
    url = f"{BASE}details/education/"
    form = f"{BASE}details/education/edit/forms/2/"
    links = "\n".join(f'- link "Edit Example School" [ref=e{n}]' for n in (1, 2))
    pages: dict[str, object] = {
        url: {"snapshots": [links], "hrefs": {"@e2": form}},
        form: {"snapshots": [DIALOG]},
    }
    who = ("--vanity", "example-user")
    _, out = harness.run(pages, "read", "education", *who)
    assert dig(out, "data", "pages", 0, "entries") == ["Example School"] * 2
    chosen = ("form", "education", "Example School", *who)
    _, out = harness.run(pages, *chosen)
    assert dig(out, "error", "code") == "ambiguous_entry"
    _, out = harness.run(pages, *chosen, "--nth", "2")
    assert dig(out, "data", "url") == form
    code, out = harness.run(pages, *chosen, "--nth", "3")
    assert code == 1
    assert dig(out, "error", "code") == "entry_not_found"


def test_form_rejects_another_profile(harness: Harness) -> None:
    """An edit link must stay under the selected profile."""
    code, out = harness.run(
        form_pages("/in/someone-else/details/experience/edit/forms/1/"),
        "form",
        "experience",
        "Engineer at Contoso",
        "--vanity",
        "example-user",
    )
    assert code == 1
    assert dig(out, "error", "code") == "unexpected_origin"


@pytest.mark.parametrize(
    ("snapshot", "expected"),
    [
        ('- link "Share profile updates Off" [ref=e1]', 0),
        ('- link "Share profile updates On" [ref=e1]', 1),
        ('- link "Something else" [ref=e1]', 1),
    ],
)
def test_privacy_fails_closed(harness: Harness, snapshot: str, expected: int) -> None:
    """Only a readable Off passes."""
    code, _ = harness.run({SETTINGS: {"snapshots": [snapshot]}}, "privacy")
    assert code == expected


def test_status_reports_a_login_wall_as_data(harness: Harness) -> None:
    """Status answers instead of failing when the login expired."""
    pages: dict[str, object] = {
        "https://www.linkedin.com/feed/": {"goto": "https://www.linkedin.com/login"}
    }
    code, out = harness.run(pages, "status")
    assert code == 0
    assert dig(out, "data") == {"authenticated": False, "blocked": True}


def test_login_is_headed_and_stays_open(harness: Harness) -> None:
    """The user needs the window after the command returns."""
    code, _ = harness.run({}, "login")
    calls = harness.calls()
    opened = next(call for call in calls if "open" in call)
    assert code == 0
    assert opened[opened.index("--headed") + 1] == "true"
    assert calls[-1][-1] != "close"


def test_search_encodes_the_query(harness: Harness) -> None:
    """Query text cannot add URL parameters."""
    _, out = harness.run({}, "search", "a&b=c d", "--type", "people")
    assert dig(out, "data", "url") == (
        "https://www.linkedin.com/search/results/people/?keywords=a%26b%3Dc%20d"
    )


@pytest.mark.parametrize(
    "args",
    [
        ("read", "profile"),
        ("read", "profile", "--vanity", "../feed"),
        ("read", "nope", "--vanity", "example-user"),
        ("search", " "),
        ("save",),
        (),
    ],
)
def test_usage_errors_are_json(harness: Harness, args: tuple[str, ...]) -> None:
    """Bad input exits 2 without opening a page."""
    code, out = harness.run({}, *args)
    assert code == USAGE
    assert dig(out, "error", "code") == "usage_error"


def test_login_directory_inside_a_repository_is_refused(harness: Harness) -> None:
    """Session cookies must not land in a checkout."""
    (harness.root / "repo" / ".git").mkdir(parents=True)
    code, _ = harness.run(
        {}, "status", "--profile-dir", str(harness.root / "repo" / "login")
    )
    assert code == USAGE
    assert not (harness.root / "repo" / "login").exists()


def test_missing_browser(harness: Harness) -> None:
    """A missing dependency has its own exit code."""
    code, out = harness.run({}, "status", browser=False)
    assert code == MISSING
    assert dig(out, "error", "code") == "missing_browser"
