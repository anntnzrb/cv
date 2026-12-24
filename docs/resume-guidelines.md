# Resume guidelines

The practices this CV follows, and the sources behind them. Sources were read on 2026-12-24. Check them again before a major redesign.

## Content

| Practice | Basis | Source |
| --- | --- | --- |
| Keep the resume to one or two pages. A separate MIT page prefers one page unless experience is extensive. | Career office advice | [MIT CAPD][mit], [MIT resumes][mit-resumes] |
| Start bullets with an action verb, and omit the first person where the language allows it. | Career office advice | [MIT CAPD][mit] |
| Do not use first-person pronouns (I, me, my). | Career office advice | [MIT resumes][mit-resumes], [Purdue CCO][purdue] |
| Omit references. Provide them when requested. | Career office advice | [MIT CAPD][mit] |
| Mention AI tools only with a specific use and result. A bare list can read as keyword stuffing. | Career article republished by Harvard | [Harvard FAS][harvard] |
| Keep claims concrete and verifiable. AI-polished resumes were the top source of recruiter stress (33%). | Vendor survey, United States | [Employ][employ] |
| Keep titles, dates, and employers consistent with LinkedIn. Its Hiring Assistant shows recruiters the differences between a resume and a profile. | Product documentation | [LinkedIn][linkedin] |
| Name real skills in plain words. 28% of surveyed recruiters use AI to filter by keywords and requirements. | Vendor survey, five Latin American countries including Ecuador | [Bumeran, reported by La Nueva][bumeran] |

Project decisions:

- Write the summary and the bullets in the implied first person: "Built" in English, and "Desarrollo" or "Integré" in Spanish. Do not use the third person.
- Use the past tense for finished work and the present tense for ongoing work.
- Print only the most relevant certifications. Prefer substantial courses that support the experience, and leave out courses of a few hours. Do not repeat a program already listed under Education. Keep every certificate in `src/profile.yaml`, and set `hidden: true` on those that should not print.
- Do not publish contact details of other people.
- Print the ABET and EUR-ACE accreditations of the ESPOL degree. The faculty lists both for its Computer Science program ([FIEC, ESPOL][fiec]).

## Machine readability

| Practice | Basis | Source |
| --- | --- | --- |
| Avoid tables, page headers, page footers, and letter-spaced text. They can cause partial parsing. | Product documentation | [Greenhouse][greenhouse] |
| Publish real text, not an image, in a file under 2.5 MB. | Product documentation | [Greenhouse][greenhouse] |
| Never hide text or instructions for AI reviewers. About 1% of about 200,000 resumes contained them, and detection methods exist. | Peer-reviewed study | [USENIX Security 2026][usenix] |

The layout uses a single column because of a local test, not a published rule. With the previous two columns, `pdftotext` separated a job from its bullets, while `pdftotext -raw` kept the order. With one column, both modes return the sections and jobs in the same order.

After a layout change, compare both modes:

```bash
pdftotext out/jago-cv-en.pdf -
pdftotext -raw out/jago-cv-en.pdf -
```

Every build uses `--pdf-standard ua-1`, so Typst tags headings, lists, and reading order, and fails on accessibility errors that it can detect ([Typst documentation][typst-pdf]). Whether an applicant tracking system reads these tags is unknown.

## Page and typography

| Setting | Value | Published range | Source |
| --- | --- | --- | --- |
| Margins | 1.9 cm (0.75 in) on all sides | 0.75 to 1 in ideal, never below 0.5 in | [Princeton][princeton] |
| Body text | 10.5 pt Source Sans 3 | 10 to 11 pt | [Berkeley][berkeley] |
| Smallest text | 10 pt | No smaller than 10 pt | [MIT resumes][mit-resumes] |

These are project choices without a published value behind them:

- The font is Source Sans 3. The guides ask for a readable, conservative font of 10 to 12 pt and do not require a specific one. It was compared with PT Sans, IBM Plex Sans, Lato, Alegreya Sans, and Fira Sans on the Spanish CV, and it kept the contact line on one row with few short last lines.
- Nix supplies the font, and builds ignore system fonts. Releases up to v0.0.16 used a fallback serif font because CI did not have the requested one.
- PDF names are `jago-cv-<language>.pdf`, in lowercase with hyphens. The owner prefers the short name to the full name.
- The page is A4, the common size outside the United States and Canada.
- Text is left-aligned without hyphenation, so words stay whole when extracted.
- Vertical space grows in steps: lines, groups, entries, then sections. The values are in `space` in `templates/vantage/main.typ`. Change them there instead of adding local spacing.
- Ragged paragraphs use Typst's optimized line breaks for more even lines ([source][typst-par]). They do not always prevent a lone last word, so shorten the sentence when one appears.
- An entry never splits across pages, and a section heading stays with its content.

## Limits

- No single resume standard covers every recruiter or applicant tracking system.
- This CV has not been tested in a commercial applicant tracking system.
- One study found that language models prefer resumes written by themselves ([Xu, Li, and Jiang][selfpref]). This project does not optimize for that bias.

[mit]: https://capd.mit.edu/resources/career-toolkit-crafting-an-effective-resume
[mit-resumes]: https://capd.mit.edu/resources/resumes
[princeton]: https://careerdevelopment.princeton.edu/resume-guide/basic-principles-resume-writing
[berkeley]: https://career.berkeley.edu/prepare-for-success/resumes
[purdue]: https://www.cco.purdue.edu/Students/ResumesAndCVs
[harvard]: https://careerservices.fas.harvard.edu/blog/2026/12/01/including-ai-fluency-on-your-resume
[employ]: https://www.prnewswire.com/news-releases/ai-polished-resumes-are-top-stressor-for-recruiters-employ-report-finds-302908070.html
[linkedin]: https://www.linkedin.com/help/recruiter/answer/a7109476/
[bumeran]: https://lanueva.com/nota/2026-8-31-5-0-47-cuando-la-inteligencia-artificial-decide-que-cv-llega-al-reclutador
[greenhouse]: https://support.greenhouse.io/hc/en-us/articles/200989175-Unsuccessful-resume-parse
[usenix]: https://usenix.org/system/files/usenixsecurity26-zhang-mohan.pdf
[fiec]: https://fiec.espol.edu.ec/en/undergraduate-programs/computer-science
[typst-par]: https://github.com/typst/typst/blob/v0.15.1/crates/typst-library/src/model/par.rs
[typst-pdf]: https://typst.app/docs/reference/pdf/
[selfpref]: https://arxiv.org/abs/2509.00462
