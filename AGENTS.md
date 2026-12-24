# AGENTS.md

Bilingual CV built with Typst. The repository and its release PDFs are public.

## Content

- `src/profile.yaml` holds facts: dates, employers, skills, awards, and certifications. `src/locales/{en,es}.yaml` holds the text for each language, matched by entry ID. Update both languages in the same change.
- `src/i18n.yaml` holds section headings and labels.
- A certification keeps its official name in `src/profile.yaml`. `certifications.<id>.name` in a locale file overrides only the printed name.
- Read `docs/resume-guidelines.md` before changing CV content or layout. When a new source changes a practice, update that file in the same change.

## Certificate evidence

Store each certificate or award credential in `certs/`, and link it from the `evidence` field of its entry in `src/profile.yaml`. Name it `<date>_<issuer>_<credential>.<extension>`, for example `2026-10-15_espol_power-bi-basico-intermedio.pdf`.

- Use the issue date printed on the certificate. Use `YYYY-MM` only when the day is unknown.
- Use the issuer's short name when it is unambiguous, and a concise credential slug. Leave out the owner's name and the word "certificate".
- If two names collide, append the lowercase credential ID as a fourth field.
- Never edit or replace an evidence file. Store a reissued certificate as a new file.

## Checks

- Run `nix run . -- validate` after a content change. It checks the evidence files and compiles both languages.
- Run `nix fmt`, then `nix flake check`, before delivering. CI runs the same check, which includes validation and formatting.
- Build through Nix. A plain `typst` run uses the fonts of the machine and can change the layout.
- After a visible change, run `nix run . -- build` and look at every page of both PDFs in `out/`. The checks do not detect bad page breaks or spacing.
- Nix ignores untracked files, so run `git add` on a new file before a Nix command needs it.

## Delivery

After the checks pass, a push to `main` can publish a public GitHub release with the PDFs, and CI then pushes a version commit back to `main`. Push only when the user asks, and fetch first.
