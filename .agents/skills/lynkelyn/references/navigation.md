# Navigate LinkedIn

## Page URLs

| Page | URL |
| --- | --- |
| Profile | `https://www.linkedin.com/in/<vanity>/` |
| Profile section | `https://www.linkedin.com/in/<vanity>/details/<slug>/` |
| Edit form | `https://www.linkedin.com/in/<vanity>/details/<slug>/edit/forms/<id>/` |
| Own activity | `https://www.linkedin.com/in/<vanity>/recent-activity/all/` |
| Search | `https://www.linkedin.com/search/results/<type>/?keywords=<query>` |
| Visibility settings | `https://www.linkedin.com/mypreferences/d/categories/profile-visibility` |

Section slugs: `experience`, `education`, `skills`, `certifications`, `languages`, `projects`, `courses`, `volunteering-experiences`, `honors`.

Get an edit form URL from the page. Never construct its ID.

## Lists load in pages

Section lists show 10 entries and add 10 more after each scroll. Text read before scrolling is incomplete. `read` scrolls inside the page until its text stops growing.

- Trust that an entry is absent only when `maybe_partial` is false.
- `maybe_partial` is true when loading did not settle or the count is a multiple of 10. Read the section again before drawing a conclusion.

## Drive the browser directly

For a page the CLI does not cover, use `agent-browser` with the same login directory:

```text
agent-browser --session lynkelyn --profile <profile-dir> --headed false open <url>
agent-browser --session lynkelyn snapshot -i
```

- Run `close` first. One login directory supports one browser at a time.
- Pass `--profile` and `--headed` only on the first `open`.
- Check `get url` before reading or clicking.

## Observed failures

| Symptom | Cause | Response |
| --- | --- | --- |
| URL is `about:blank`, or `main` is not found | The browser relaunched without the page | Close the session and open the page again with the launch flags. The CLI does this once |
| `click` fails with "is covered by" | An overlay covers the edit link | Read the link with `get attr @<ref> href`, confirm it is under the user's profile, and `open` it |
| Snapshot has no edit or add controls | The page is still rendering | Wait and take another snapshot. Do not report the section as empty |
| URL contains `login`, `authwall`, or `checkpoint` | The login expired or LinkedIn wants a check | Stop. The user completes it in the `login` window |

The CLI matches English labels. If the account uses another interface language, `form` and `privacy` can fail to find their controls.
