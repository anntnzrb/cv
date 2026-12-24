# AGENTS.md

Bilingual CV built with Typst. The repository and its release PDFs are public.

## Content

- `src/profile.yaml` holds facts: dates, employers, skills, and certifications. `src/locales/{en,es}.yaml` holds the text for each language, matched by entry ID. Update both languages in the same change.
- `src/i18n.yaml` holds section headings and labels.
- A certification keeps its official name in `src/profile.yaml`. `certifications.<id>.name` in a locale file overrides only the printed name.
- Read `docs/resume-guidelines.md` before changing CV content or layout. When a new source changes a practice, update that file in the same change.

## Certificate evidence

Store each certificate in `certs/`, and link it from the `evidence` field of its entry in `src/profile.yaml`. Name it `<date>_<issuer>_<credential>.<extension>`, for example `2026-10-15_espol_power-bi-basico-intermedio.pdf`.

- Use the issue date printed on the certificate. Use `YYYY-MM` only when the day is unknown.
- Use the issuer's short name when it is unambiguous, and a concise credential slug. Leave out the owner's name and the word "certificate".
- If two names collide, append the lowercase credential ID as a fourth field.
- Never edit or replace an evidence file. Store a reissued certificate as a new file.

## Checks

- Run `nix run . -- validate` after a content change. It checks the evidence files and compiles both languages.
- Run `nix fmt` and `nix flake check` before delivering. CI runs `nix flake check`.
- After a visible change, run `nix run . -- build-all` and look at every page of both PDFs in `out/`. The checks do not detect bad page breaks or spacing.
- Nix ignores untracked files, so run `git add` on a new file before a Nix command needs it.

# Formatting
nix fmt                        # Format Typst and shell files

# Validation
nix flake check                # Run format check + build all languages
nix run . -- validate          # Validate data consistency

# Help
nix run . -- help              # Show all available commands
```

## Non-Nix Usage

The `bin/cv` script works standalone with these dependencies:
- Bash 4+
- typst
- yq-go
- typstyle (for formatting)
- shfmt (for formatting)

## Architecture and File Structure

### Hybrid Content Management System

The project uses a hybrid approach separating factual data from localized content:

- **`src/profile.yaml`** - Single source of truth for all factual data (dates, companies, skills, etc.)
- **`src/locales/{lang}.yaml`** - Language-specific translations (titles, descriptions, objectives)
- **`src/languages.yaml`** - Central language configuration and metadata
- **`src/i18n.yaml`** - UI strings and section headers for each language

### Key Components

- **`src/cv.typ`** - Thin entry point, resolves the language and instantiates the template
- **`src/data.typ`** - Data loading, validation, localization merging, and contact-link composition
- **`src/sections.typ`** - Section rendering functions for experience, skills, education, languages, certifications
- **`templates/vantage/main.typ`** - Template definition with theme configuration and layout
- **`bin/cv`** - Shell script providing development workflow commands

### Data Flow Architecture

1. **Language Resolution**: `cv.typ` receives the language parameter
2. **Data Loading**: `data.typ` validates the language and loads `profile.yaml` plus `locales/{lang}.yaml`
3. **Data Composition**: Shared merge helpers combine factual data with localized content using ID-based mapping
4. **Template Rendering**: `cv.typ` passes the composed configuration to the Vantage template for PDF generation

### Content ID System

All factual entities (jobs, education, certifications) use unique IDs for cross-language consistency:
- Jobs: `jobs.{id}` maps base facts to `locales.jobs.{id}` translations
- Education: `education.{id}` maps to `locales.education.{id}`
- Certifications: `certifications.{id}` keeps the official name; `locales.certifications.{id}.name` optionally overrides the printed name
- Languages/Skill groups: Similar ID-based mapping pattern

## Resume Guidelines

Read `docs/resume-guidelines.md` before changing CV content or layout. When a new source changes a practice, update that file in the same change.

## Certificate Evidence

Certificate files live in `certs/` as internal evidence linked from `src/profile.yaml`. They are not rendered into the public CV PDFs.

Filename format:

```text
<date>_<issuer>_<credential>.<extension>
```

Example:

```text
2026-10-15_espol_power-bi-basico-intermedio.pdf
```

Rules:

- Use lowercase ASCII only; transliterate accented characters.
- Use the exact certificate issue date as `YYYY-MM-DD`. Use `YYYY-MM` only when the day is unknown.
- Use underscores to separate the date, issuer, and credential fields.
- Use hyphens to separate words inside each field.
- Use the issuer's official short name or acronym when unambiguous, such as `espol`; otherwise use a concise normalized issuer name.
- Use a concise credential slug. Exact titles, hours, credential IDs, and other metadata belong in `src/profile.yaml`, not in the filename.
- Do not include the owner's name, `cert`, or `certificate`; the directory already supplies that context.
- Do not use spaces or punctuation other than `-`, `_`, and the final extension dot.
- If two files would otherwise collide, append the lowercase credential ID as a final underscore-separated field.
- Keep evidence files immutable. If a certificate is reissued, store the reissued file under its own issue date or credential ID.

## Quality Checks & Testing

Use `nix flake check` to run all checks (format + build for all languages).

For manual validation:
- `nix fmt` - Format all Typst and shell files
- `nix run . -- validate` - Check data consistency and file structure
- `nix build .#cv-all` - Full build test for all languages

## Output

Generated PDFs are placed in `out/...-{lang}.pdf` format.
