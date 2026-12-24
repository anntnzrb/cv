# CLI reference

## Contents

- [Output](#output)
- [Command data](#command-data)
- [Options](#options)
- [Errors](#errors)

## Output

Every command prints one object, including usage errors. `--help` prints plain text.

```json
{"schema": "lynkelyn/v1", "command": "status", "ok": true, "data": {}}
{"schema": "lynkelyn/v1", "command": "read", "ok": false, "error": {"code": "blocked", "message": "..."}}
```

## Command data

| Command | `data` |
| --- | --- |
| `status` | `authenticated`, `blocked`. An expired login is a successful answer, not an error |
| `login` | `next`. The window stays open |
| `privacy` | `settings`, with null for a setting that could not be read |
| `read` | `pages[]` with `section`, `url`, `entries`, `settled`, `maybe_partial`, `text`, `text_truncated` |
| `search` | `url`, `text`, `text_truncated` |
| `form` | `url`, `entry`, `title`, `fields[]`, and `session` with `--keep-open` |
| `close` | `closed` |

- `entries` holds the names from edit controls. It is empty for `profile` and `activity`, which have no entry list. Entries that share a name appear once each. Language controls have no language name, so every language appears as `language`. Use `text` for names, dates, and issuers.
- Each form field has `role`, `label`, `value`, `checked`, and `ref`. `checked` is null for fields that are not boxes. A `ref` is valid only until the page changes.
- `form` prefers an exact entry name, ignoring case, then a unique part of a name. More than one match is an error unless `--nth <n>` picks one, counting from 1 in page order.

Read sections: `profile`, `experience`, `education`, `skills`, `certifications`, `languages`, `projects`, `courses`, `volunteering`, `honors`, `activity`.

Search types: `all`, `people`, `companies`, `jobs`.

## Options

Put options after the command.

| Option | Environment | Default |
| --- | --- | --- |
| `--vanity` | `LYNKELYN_VANITY` | None. Required by `read` and `form` |
| `--browser-cli` | `LYNKELYN_BROWSER_CLI` | `agent-browser/scripts/cli.py` in a known skills directory under the home directory |
| `--profile-dir` | `LYNKELYN_PROFILE_DIR` | `~/.local/state/agent-browser/linkedin` |
| `--session` | | `lynkelyn` |
| `--timeout` | | 90 seconds for each browser command |
| `--settle-ms` | | 4000 milliseconds after each page opens |
| `--max-chars` | | 20000 characters of text for each page |

A flag overrides its environment variable. The login directory holds live session cookies. The CLI refuses one inside a Git repository. Never print, copy, or commit its contents.

Every command first closes an open session with the same name, which discards an unsaved form.

## Errors

| Code | Exit | Response |
| --- | --- | --- |
| `usage_error` | 2 | Correct the arguments |
| `blocked` | 1 | Stop and tell the user. Do not retry |
| `sharing_not_off` | 1 | Do not save. Tell the user |
| `unexpected_origin` | 1 | Stop and inspect the URL |
| `entry_not_found`, `ambiguous_entry` | 1 | Choose a name from the message |
| `form_not_found` | 1 | Retry once with a larger `--settle-ms` |
| `browser_unavailable`, `browser_error` | 1 | Retry once, then report the message |
| `timeout` | 124 | Retry once with a larger `--timeout` |
| `missing_browser` | 127 | Install the `agent-browser` skill or pass `--browser-cli` |
