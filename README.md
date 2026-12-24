# annt's CV

Multilingual CV/résumé generator built with Typst.

## Build

```bash
nix run . -- build-all
```

PDFs are written to `out/`.

Build one language:

```bash
nix run . -- build en
nix run . -- build es
```

Content and layout practices, with their sources, live in [`docs/resume-guidelines.md`](docs/resume-guidelines.md).

Agent and development instructions live in `AGENTS.md`.
