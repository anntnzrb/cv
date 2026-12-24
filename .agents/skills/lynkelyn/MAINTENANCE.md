# Maintenance

Run this procedure when LinkedIn changes its pages, a command stops finding its controls, or a new workflow is verified.

Facts were observed on 2026-12-23 with agent-browser 0.45.0, headless Chrome on macOS, and the English interface.

| Fact | Used by | Verify with |
| --- | --- | --- |
| Lists grow by 10 entries for each scroll | `PAGE_SIZE`, `load_entries` | `read skills` on a profile with more than 10 skills |
| Edit links are labeled `Edit <entry>`, `Edit license or certification <entry>`, or `Edit <entry> skill` | `entry_name`, `edit_links` | `read experience certifications skills` |
| An edit form is a `dialog` with its fields nested below it | `dialog_fields` | `form experience <entry>` |
| The experience form has a network notification switch | `references/editing.md` | `form experience <entry>` |
| Settings links end with their current value | `privacy` | `privacy` |
| A lost browser reports `about:blank` | `Browser.open` | Fake-browser tests |

## Update the skill

1. Reproduce the failure with the smallest read-only command. Compare it with a fresh `snapshot -i` of the same page.
2. Add a failing test to `tests/test_cli.py` that reproduces the new page shape with invented data.
3. Make the smallest fix in `scripts/cli.py`. Never make a check pass by guessing: an unknown page, setting, or match must still return an error.
4. Correct the reference that describes the behavior, and the fact table and date above. Replace outdated facts instead of adding a history.
5. Run the tests, then repeat the live command that failed.
6. If the fix does not work after two attempts, restore the files you changed, and report the evidence.

Verify a new workflow, such as the first successful save of a form type, before documenting it as working. Then remove the matching "not verified" note.

Follow the user's instructions and the repository's rules for commits. Permission to update the skill does not include permission to push.

## Run the tests

```text
uv run --with pytest pytest <skill-dir>/tests
```

Keep names, profile text, and entry IDs from real accounts out of code, tests, and documentation.
