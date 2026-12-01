# Certificate evidence naming

Certificate files in this directory are internal evidence linked from `src/profile.yaml`. They are not rendered into the public CV PDFs.

## Format

```text
<date>_<issuer>_<credential>.<extension>
```

Example:

```text
2026-10-15_espol_power-bi-basico-intermedio.pdf
```

## Rules

- Use lowercase ASCII only; transliterate accented characters.
- Use the exact certificate issue date as `YYYY-MM-DD`. Use `YYYY-MM` only when the day is unknown.
- Use underscores to separate the date, issuer, and credential fields.
- Use hyphens to separate words inside each field.
- Use the issuer's official short name or acronym when unambiguous, such as `espol`; otherwise use a concise normalized issuer name.
- Use a concise credential slug. Exact titles, hours, credential IDs, and other metadata belong in `src/profile.yaml`, not in the filename.
- Do not include the owner's name, `cert`, or `certificate`; this directory already supplies that context.
- Do not use spaces or punctuation other than `-`, `_`, and the final extension dot.
- If two files would otherwise collide, append the lowercase credential ID as a final underscore-separated field.
- Keep evidence files immutable. If a certificate is reissued, store the reissued file under its own issue date or credential ID.
