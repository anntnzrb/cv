# Change the account

Certification forms are verified for editing a field, attaching a document, and adding an entry. For every other form type, treat the first save as a test: change one entry, verify it, and report before continuing.

## Get approval

1. Read the current value with `form`.
2. Show the user the entry, each field that changes, its current value, and its exact new value.
3. Say when the new text adds personal information, because anyone allowed to view the profile can see it.
4. Wait for approval. It covers only the values shown. A list approved as a whole covers each item on it.

When comparing the profile with another source, an entry missing from one side is a question for the user. It is never a reason to delete the entry from the other side.

## Check visibility

Run `privacy` before the first save of a session. On `sharing_not_off`, stop and tell the user. Do not change the setting without approval.

## Fill and save

1. Run `form <section> <entry> --vanity <name> --keep-open`. It returns the `session` name and a `ref` for each field.
   When several entries share a name, add `--nth <n>` and confirm the entry from its field values.
2. Drive that session through `agent-browser`, without `--profile` or `--headed`. Passing launch flags again can restart the browser and lose the form.
3. Take `snapshot -i`. The experience form has a switch labeled `Turn on to notify your network of key profile changes and work anniversaries.` Confirm that it is unchecked. Check other forms for a similar option and turn it off. If its state is unclear, close without saving.
4. Change only the approved fields: `fill @<ref> -- "<text>"` for text, `select` for lists, `check` or `uncheck` for boxes.
5. Company, school, skill, and location fields can offer suggestions. Choose the approved match. If none matches exactly, ask the user.
6. Take a fresh snapshot. Compare every field with the approved values, and confirm that the other fields still match the first read.
7. Click `Save` once.
8. Decline any prompt to share, post, or announce the change. Adding a certification opens one after the save, at `/edit/forms/next-action/shareable-trigger-new-certification/`, with `Post now`, `Next`, and `Skip`. The entry is already saved, so close the browser or choose `Skip`.

If `click` reports that `Save` is covered, focus that exact button and press Enter.

A new entry uses the section's `Add` control instead of `form`. The same checks apply.

## Attach a document

1. Choose `Add media`, wait until the `Add a document` menu item exists, then click it with a real mouse event. Pressing Enter on it does not always work.
2. The page creates its file input only at that click. Over CDP, enable `Page.setInterceptFileChooserDialog` first, then pass the file to the node from `Page.fileChooserOpened` with `DOM.setFileInputFiles`.
3. Fill `Title*` and click `Save` in the `Add media` dialog. This returns to the entry form without saving the entry.
4. Confirm that the title is listed under `Media`, then save the entry.

On macOS, a headless Chrome that lacks permission to run in the background is closed about 30 seconds after launch, with exit code 0 and no crash report. Wait on page conditions instead of fixed delays, and do not click `Save` after 23 seconds. If the browser closes before that click, read the section and start again. Do not change the system permission without the user's approval.

## Verify

1. Run `close`, then read the section again and compare the saved values.
2. Run `read activity`. If a new item appeared, stop and report it.
3. If the result of a save is unclear, read before trying again. A second save can create a duplicate.

Deleting an entry needs its own approval that names the entry. Record its values first, because LinkedIn may offer no undo.
