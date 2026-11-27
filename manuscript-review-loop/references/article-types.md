# Article types

Pick the row first. It sets the structure the reviewer expects, the `docx_check.py` markers and the
reporting guideline (`/check-reporting`).

| Type | Expected shape | `docx_check.py` markers | Guideline | Classic reviewer objections |
|---|---|---|---|---|
| **Letter, comment on a published article** | Names the article in sentence 1, one focused point, a constructive close | `--body-start "Dear Editor"` | none | Doesn't engage the article's actual data; too long |
| **Letter, standalone (hypothesis / literature-based)** | Proposition in paragraph 1, 2–3 claim-first paragraphs, a testable implication, a limitation sentence | `--body-start "Dear Editor"` | none | "Reads like a mini review"; no contribution beyond association; out-of-date evidence |
| **Narrative review** | Scope and search described, themes, synthesis rather than a list, limitations, future directions | `--body-start Introduction --body-end References` (or "Conflicts") | SANRA (quality), PRISMA-style flow if a search is reported | Selective citation; no stated search; summary instead of synthesis |
| **Viewpoint / perspective** | A clear thesis, separated concepts, evidence for and against, explicit "what evidence does not show", recommendations | `--body-start` first heading after the abstract | none | Overclaiming; a hypothesis presented as a finding |
| **Original research** | IMRaD; the methods let someone repeat it; results without interpretation; discussion in proportion to the results | `--body-start Introduction --body-end References` | STROBE, CONSORT, STARD, TRIPOD+AI and so on | Confounding, leakage, missing comparator, overreach |
| **Case report** | Timeline, intervention, outcome, consent, learning point | `--body-start Introduction` | CARE | No new learning point; consent missing |

## Match the author's track record

If `references/author-profile.md` lists the author's past papers, read the closest one before drafting
new text, so the voice, structure and level of claim match.
