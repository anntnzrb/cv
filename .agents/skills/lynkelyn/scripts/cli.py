# /// script
# requires-python = ">=3.14"
# dependencies = []
# ///
"""Read the user's own LinkedIn account through agent-browser.

No command fills a field, saves a form, or sends anything.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import override
from urllib.parse import quote, urlsplit

SCHEMA = "lynkelyn/v1"
ORIGIN = "https://www.linkedin.com"
SETTINGS_URL = f"{ORIGIN}/mypreferences/d/categories/profile-visibility"
SECTIONS = {
    "profile": "",
    "experience": "details/experience/",
    "education": "details/education/",
    "skills": "details/skills/",
    "certifications": "details/certifications/",
    "languages": "details/languages/",
    "projects": "details/projects/",
    "courses": "details/courses/",
    "volunteering": "details/volunteering-experiences/",
    "honors": "details/honors/",
    "activity": "recent-activity/all/",
}
SEARCH_PATHS = {
    "all": "/search/results/all/",
    "people": "/search/results/people/",
    "companies": "/search/results/companies/",
    "jobs": "/jobs/search/",
}
PRIVACY_LABELS = {
    "share_profile_updates": "Share profile updates",
    "profile_viewing": "Visibility when viewing other profiles",
    "page_visits": "Page visit visibility",
    "active_status": "Manage active status",
    "news_mentions": "Notify connections when you're in the news",
    "mentions": "Mentions or tags",
}
BLOCKED_PATHS = frozenset({"login", "uas", "authwall", "checkpoint", "challenge"})
FOOTERS = (
    "\nWho your viewers also viewed",
    "\nPeople you may know",
    "\nAbout\n\nAccessibility",
    "\nSelect language",
)
SKILL_ROOTS = (
    ".agents/skills",
    ".config/opencode/skills",
    ".claude/skills",
    ".codex/skills",
)
VANITY = re.compile(r"[\w%-]+")
NODE = re.compile(
    r"""^(?P<indent>\s*)-\ (?P<role>\w+)
    (?:\ "(?P<name>.*?)")?
    (?:\ \[(?P<attrs>[^\]]*)\])?
    (?P<rest>.*)$""",
    re.VERBOSE,
)
REF = re.compile(r"\bref=(e\d+)")
FIELD_ROLES = frozenset(
    {"textbox", "combobox", "checkbox", "radio", "switch", "spinbutton"}
)
PAGE_SIZE = 10
MAX_SCROLLS = 6
SCROLL_JS = """(async () => {
  const main = document.querySelector('main');
  if (!main) return {lost: true, settled: false};
  let length = -1, same = 0;
  for (let round = 0; round < 8 && same < 3; round++) {
    main.scrollTo(0, main.scrollHeight);
    window.scrollTo(0, document.documentElement.scrollHeight);
    await new Promise((done) => setTimeout(done, 1500));
    same = main.innerText.length === length ? same + 1 : 0;
    length = main.innerText.length;
  }
  return {lost: false, settled: same >= 3};
})()"""


class CliError(Exception):
    """A failure with a stable code and process exit status."""

    def __init__(self, code: str, message: str, exit_code: int = 1) -> None:
        """Store the machine-readable failure."""
        super().__init__(message)
        self.code: str = code
        self.exit_code: int = exit_code


class Args(argparse.Namespace):
    """Typed command-line values."""

    command: str = ""
    sections: tuple[str, ...] = ()
    section: str = ""
    entry: str = ""
    query: str = ""
    type: str = "all"
    vanity: str | None = None
    browser_cli: Path | None = None
    profile_dir: Path | None = None
    session: str = "lynkelyn"
    timeout: float = 90.0
    settle_ms: int = 4000
    max_chars: int = 20000
    keep_open: bool = False
    nth: int | None = None


@dataclass(frozen=True, slots=True, kw_only=True)
class Node:
    """One element line from an interactive snapshot."""

    indent: int
    role: str
    name: str
    attrs: str
    value: str

    @property
    def ref(self) -> str | None:
        """Return the element reference."""
        match = REF.search(self.attrs)
        return match[1] if match else None


@dataclass(slots=True, kw_only=True)
class Browser:
    """Drive one named agent-browser session."""

    command: list[str]
    profile: Path
    session: str
    timeout: float
    settle_ms: int
    live: bool = field(default=False, init=False)

    def call(self, *args: str, launch: tuple[str, ...] = ()) -> str:
        """Run one browser command and return stdout."""
        argv = [*self.command, "--session", self.session, *launch, *args]
        try:
            done = subprocess.run(
                argv,
                capture_output=True,
                encoding="utf-8",
                errors="replace",
                timeout=self.timeout,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            msg = f"browser command timed out: {args[0]}"
            raise CliError("timeout", msg, 124) from exc
        except OSError as exc:
            msg = f"cannot start the browser CLI: {exc}"
            raise CliError("missing_browser", msg, 127) from exc
        if done.returncode:
            detail = (done.stderr.strip() or done.stdout.strip())[-500:]
            raise CliError("browser_error", f"{args[0]} failed: {detail}")
        return done.stdout

    def open(self, url: str, *, headed: bool = False) -> str:
        """Open a URL, relaunching once when the browser comes back blank."""
        for _ in range(2):
            flags = (
                ()
                if self.live
                else (
                    "--profile",
                    str(self.profile),
                    "--headed",
                    "true" if headed else "false",
                )
            )
            _ = self.call("open", url, launch=flags)
            self.live = True
            self.settle()
            current = self.url()
            if current != "about:blank":
                return current
            self.close()
        raise CliError("browser_unavailable", "the browser relaunched blank twice")

    def visit(self, url: str) -> str:
        """Open a LinkedIn page and reject login walls and redirects off-site."""
        current = self.open(url)
        require_page(current)
        return current

    def settle(self) -> None:
        """Wait for client-side rendering."""
        _ = self.call("wait", str(self.settle_ms))

    def url(self) -> str:
        """Return the current URL."""
        lines = self.call("get", "url").strip().splitlines()
        return lines[-1].strip() if lines else "about:blank"

    def nodes(self) -> list[Node]:
        """Return the current interactive snapshot."""
        return parse_snapshot(self.call("snapshot", "-i"))

    def text(self) -> str:
        """Return the main page text."""
        return self.call("get", "text", "main")

    def close(self) -> None:
        """Close this session, tolerating one that is already gone."""
        self.live = False
        try:
            _ = self.call("close")
        except CliError as exc:
            if exc.code != "browser_error":
                raise


def parse_snapshot(text: str) -> list[Node]:
    """Parse element lines and ignore everything else."""
    return [
        Node(
            indent=len(match["indent"]),
            role=match["role"],
            name=match["name"] or "",
            attrs=match["attrs"] or "",
            value=match["rest"].partition(":")[2].strip(),
        )
        for line in text.splitlines()
        if (match := NODE.match(line))
    ]


def is_blocked(url: str) -> bool:
    """Report whether LinkedIn redirected to a login or security page."""
    first = urlsplit(url).path.strip("/").partition("/")[0]
    return first in BLOCKED_PATHS


def require_page(url: str) -> None:
    """Fail unless the URL is a normal LinkedIn page."""
    parts = urlsplit(url)
    if f"{parts.scheme}://{parts.netloc}" != ORIGIN:
        raise CliError("unexpected_origin", f"left LinkedIn: {parts.netloc}")
    if is_blocked(url):
        msg = f"LinkedIn asked for a login or check at {parts.path}; stop here"
        raise CliError("blocked", msg)


def clean_text(text: str) -> str:
    """Drop suggestions and the page footer."""
    ends = [at for marker in FOOTERS if (at := text.find(marker)) >= 0]
    return text[: min(ends, default=len(text))].strip()


def entry_name(label: str) -> str:
    """Turn an edit control label into the entry it edits."""
    name = label.removeprefix("Edit ").removeprefix("license or certification ")
    return name.removesuffix(" skill")


def edit_links(nodes: list[Node]) -> list[Node]:
    """Select the links that edit one profile entry."""
    return [
        node
        for node in nodes
        if node.role == "link"
        and node.name.startswith("Edit ")
        and node.name != "Edit profile language"
    ]


def dialog_fields(nodes: list[Node]) -> tuple[str, list[dict[str, str | bool | None]]]:
    """Return the first dialog's title and its input fields."""
    start = next((i for i, node in enumerate(nodes) if node.role == "dialog"), None)
    if start is None:
        raise CliError("form_not_found", "no dialog opened for this entry")
    dialog = nodes[start]
    fields: list[dict[str, str | bool | None]] = []
    for node in nodes[start + 1 :]:
        if node.indent <= dialog.indent:
            break
        if node.role in FIELD_ROLES:
            checked = (
                "checked=true" in node.attrs
                if node.role in {"checkbox", "radio", "switch"}
                else None
            )
            fields.append(
                {
                    "role": node.role,
                    "label": node.name,
                    "value": node.value,
                    "checked": checked,
                    "ref": node.ref,
                }
            )
    return dialog.name, fields


def load_entries(browser: Browser) -> tuple[list[str], bool]:
    """Scroll until the page stops growing; report whether it settled."""
    settled = False
    for _ in range(MAX_SCROLLS):
        try:
            state: object = json.loads(browser.call("eval", SCROLL_JS))  # pyright: ignore[reportAny] - narrowed by match
        except ValueError as exc:
            raise CliError("browser_error", "unreadable scroll result") from exc
        match state:
            case {"lost": False, "settled": bool(settled)}:
                pass
            case _:
                msg = "the page vanished while loading"
                raise CliError("browser_unavailable", msg)
        if settled:
            break
    names = [entry_name(node.name) for node in edit_links(browser.nodes())]
    return names, settled


def clip(text: str, limit: int) -> dict[str, object]:
    """Limit text and say so."""
    return {"text": text[:limit], "text_truncated": len(text) > limit}


def section_url(vanity: str, section: str) -> str:
    """Build a profile section URL."""
    return f"{ORIGIN}/in/{vanity}/{SECTIONS[section]}"


def need_vanity(args: Args) -> str:
    """Resolve the profile name from the flag, then the environment."""
    vanity = args.vanity or os.environ.get("LYNKELYN_VANITY", "")
    if not VANITY.fullmatch(vanity):
        msg = "pass --vanity or set LYNKELYN_VANITY to the name after /in/"
        raise CliError("usage_error", msg, 2)
    return vanity


def read_page(
    browser: Browser, vanity: str, section: str, max_chars: int
) -> dict[str, object]:
    """Read one fully scrolled profile section."""
    url = browser.visit(section_url(vanity, section))
    lists = section not in {"profile", "activity"}
    entries, settled = load_entries(browser) if lists else ([], True)
    return {
        "section": section,
        "url": url,
        "entries": entries,
        "settled": settled,
        "maybe_partial": not settled
        or (bool(entries) and len(entries) % PAGE_SIZE == 0),
    } | clip(clean_text(browser.text()), max_chars)


def read_sections(browser: Browser, args: Args) -> dict[str, object]:
    """Read profile sections."""
    vanity = need_vanity(args)
    pages: list[dict[str, object]] = []
    for section in dict.fromkeys(args.sections):
        try:
            page = read_page(browser, vanity, section, args.max_chars)
        except CliError as exc:
            if exc.code not in {"browser_error", "browser_unavailable"}:
                raise
            browser.close()
            page = read_page(browser, vanity, section, args.max_chars)
        pages.append(page)
    return {"pages": pages}


def search(browser: Browser, args: Args) -> dict[str, object]:
    """Read one page of search results."""
    query = args.query.strip()
    if not query:
        raise CliError("usage_error", "the query is empty", 2)
    url = f"{ORIGIN}{SEARCH_PATHS[args.type]}?keywords={quote(query)}"
    current = browser.visit(url)
    return {"url": current} | clip(clean_text(browser.text()), args.max_chars)


def inspect_form(browser: Browser, args: Args) -> dict[str, object]:
    """Open one entry's edit form and list its fields without filling them."""
    vanity = need_vanity(args)
    _ = browser.visit(section_url(vanity, args.section))
    _ = load_entries(browser)
    wanted = args.entry.casefold()
    links = edit_links(browser.nodes())
    exact = [node for node in links if entry_name(node.name).casefold() == wanted]
    matches = exact or [
        node for node in links if wanted in entry_name(node.name).casefold()
    ]
    if args.nth is not None:
        if not 1 <= args.nth <= len(matches):
            msg = f"--nth {args.nth} is outside the {len(matches)} matches"
            raise CliError("entry_not_found", msg)
        matches = [matches[args.nth - 1]]
    if len(matches) != 1:
        names = [entry_name(node.name) for node in matches or links]
        code = "ambiguous_entry" if matches else "entry_not_found"
        raise CliError(code, f"{args.entry!r} did not select one entry: {names}")
    href = browser.call("get", "attr", f"@{matches[0].ref}", "href").strip()
    target = f"{ORIGIN}{href}" if href.startswith("/") else href
    if not target.startswith(f"{ORIGIN}/in/{vanity}/"):
        raise CliError("unexpected_origin", "the edit link leaves this profile")
    current = browser.visit(target)
    title, fields = dialog_fields(browser.nodes())
    return {
        "url": current,
        "entry": entry_name(matches[0].name),
        "title": title,
        "fields": fields,
        "session": args.session if args.keep_open else None,
    }


def privacy(browser: Browser, _args: Args) -> dict[str, object]:
    """Read visibility settings and fail unless update sharing is off."""
    _ = browser.visit(SETTINGS_URL)
    names = [node.name for node in browser.nodes() if node.role == "link"]
    settings = {
        key: next(
            (
                name.removeprefix(label).strip()
                for name in names
                if name.startswith(label)
            ),
            None,
        )
        for key, label in PRIVACY_LABELS.items()
    }
    sharing = settings["share_profile_updates"]
    if sharing != "Off":
        msg = f"Share profile updates is {sharing or 'unreadable'}, not Off"
        raise CliError("sharing_not_off", msg)
    return {"settings": settings}


def status(browser: Browser, _args: Args) -> dict[str, object]:
    """Report whether the stored login works headless."""
    current = browser.open(f"{ORIGIN}/feed/")
    return {
        "authenticated": current.startswith(f"{ORIGIN}/feed"),
        "blocked": is_blocked(current),
    }


def login(browser: Browser, _args: Args) -> dict[str, object]:
    """Show the login page and leave the window for the user."""
    _ = browser.open(f"{ORIGIN}/login", headed=True)
    return {"next": "the user signs in in the window; then run status"}


HANDLERS = {
    "login": login,
    "status": status,
    "privacy": privacy,
    "read": read_sections,
    "search": search,
    "form": inspect_form,
}


def find_browser(explicit: Path | None) -> list[str]:
    """Resolve the agent-browser entrypoint: flag, environment, skill homes."""
    configured = os.environ.get("LYNKELYN_BROWSER_CLI")
    chosen = explicit or (Path(configured) if configured else None)
    candidates = (
        [chosen]
        if chosen
        else [
            Path.home() / root / "agent-browser/scripts/cli.py" for root in SKILL_ROOTS
        ]
    )
    for path in candidates:
        if path.expanduser().is_file():
            return [sys.executable, str(path.expanduser())]
    msg = "agent-browser cli.py not found; pass --browser-cli"
    raise CliError("missing_browser", msg, 127)


def profile_dir(explicit: Path | None) -> Path:
    """Resolve and create the private login directory outside any repository."""
    configured = os.environ.get("LYNKELYN_PROFILE_DIR")
    default = Path.home() / ".local/state/agent-browser/linkedin"
    path = (explicit or (Path(configured) if configured else default)).expanduser()
    path = path.resolve()
    if any((parent / ".git").exists() for parent in (path, *path.parents)):
        msg = "the login directory must be outside a Git repository"
        raise CliError("usage_error", msg, 2)
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    return path


class Parser(argparse.ArgumentParser):
    """Report usage failures through the JSON contract."""

    @override
    def error(self, message: str) -> None:  # pyright: ignore[reportIncompatibleMethodOverride] - always raises
        """Raise instead of printing plain text."""
        raise CliError("usage_error", message, 2)


def build_parser() -> Parser:
    """Define the commands."""
    shared = Parser(add_help=False)
    _ = shared.add_argument("--vanity", help="profile name after /in/")
    _ = shared.add_argument("--browser-cli", type=Path, help="agent-browser cli.py")
    _ = shared.add_argument("--profile-dir", type=Path, help="private login directory")
    _ = shared.add_argument("--session", default="lynkelyn")
    _ = shared.add_argument("--timeout", type=float, default=90.0)
    _ = shared.add_argument("--settle-ms", type=int, default=4000)
    _ = shared.add_argument("--max-chars", type=int, default=20000)
    parser = Parser(prog="lynkelyn", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, handler in HANDLERS.items():
        summary = (handler.__doc__ or "").strip()
        sub = commands.add_parser(
            name, parents=[shared], help=summary, description=summary
        )
        match name:
            case "read":
                _ = sub.add_argument("sections", nargs="+", choices=SECTIONS)
            case "search":
                _ = sub.add_argument("query")
                _ = sub.add_argument("--type", choices=SEARCH_PATHS, default="all")
            case "form":
                lists = [s for s in SECTIONS if s not in {"profile", "activity"}]
                _ = sub.add_argument("section", choices=lists)
                _ = sub.add_argument("entry", help="entry name or unique part of it")
                _ = sub.add_argument("--keep-open", action="store_true")
                _ = sub.add_argument(
                    "--nth", type=int, help="pick one of several matches"
                )
            case _:
                pass
    summary = "Close a session left open by login or form --keep-open."
    _ = commands.add_parser(
        "close", parents=[shared], help=summary, description=summary
    )
    return parser


def execute(args: Args) -> dict[str, object]:
    """Run one command and release the browser unless it must stay open."""
    browser = Browser(
        command=find_browser(args.browser_cli),
        profile=profile_dir(args.profile_dir),
        session=args.session,
        timeout=args.timeout,
        settle_ms=args.settle_ms,
    )
    browser.close()
    if args.command == "close":
        return {"closed": True}
    keep = False
    try:
        data = HANDLERS[args.command](browser, args)
        keep = args.command == "login" or args.keep_open
        return data
    finally:
        if not keep:
            browser.close()


def main() -> int:
    """Print one JSON object and return the documented exit code."""
    args = Args()
    try:
        _ = build_parser().parse_args(namespace=args)
        result: dict[str, object] = {"ok": True, "data": execute(args)}
        exit_code = 0
    except CliError as exc:
        result = {"ok": False, "error": {"code": exc.code, "message": str(exc)}}
        exit_code = exc.exit_code
    payload = {"schema": SCHEMA, "command": args.command or None} | result
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
