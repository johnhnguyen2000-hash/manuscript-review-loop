# Review round template

Load `/peer-review` for tone and depth. Adapt it to the article type (`article-types.md`): a letter has
paragraphs, not IMRaD sections. Write `Peer Review - Round N.md` next to the manuscript.

```markdown
# Independent Peer Review, Round N

**Manuscript:** "<exact title>" (<article type>)
**Target journal:** <journal> (<publisher>, JIF, OA model)
**File reviewed:** `<file name>` (saved <timestamp>; body <n> words; abstract <n>; <n> references)
**Reviewer:** <session name or "fresh subagent">, reviewing cold
**How this was checked:** <what was verified and how: Crossref/PubMed, full texts read, journal pages fetched>

## Addendum: constraints reconciled            (only when limits or PI instructions changed)

## Confidential comments to the editor
What it is. Fit. Strengths. Concerns. Recommendation (accept / minor / major / reject).

## Major comments (ranked)
M1. Contribution: what does this add beyond "X is associated with Y"? Is it stated in the opening paragraph and the abstract?
M2. Citation–claim accuracy (from Agent A, with the source's real numbers).
M3. Missing expected evidence (from Agents A and C).
M4. Implications: concrete and testable (design, population, outcome), not generic.
M5. Journal format (from Agent B): limits, abstract, keywords, declarations, reference style.
Each point: the problem, why a reviewer would raise it, **exact suggested wording**, verified citation.

## Minor comments
Definitions, consistency, terminology, numbers, tense.

## Status of previous points                  (Round 2 onward)
| Point | Status | Evidence in file (exact phrase) |
```

## Re-check every round

- Prevention findings are not stretched to treatment, and incidence is not reported as severity.
- Comparators are named ("than controls", "than continued smokers").
- Inferences stay within each study's population and design.
- The abstract matches the body, with the same numbers and the same hedges.
- New text has no semicolons or dashes, and the citation order still runs 1, 2, 3 (`docx_check.py`).

## Sending points to the drafter

Number every point, make each one self-contained, and include the exact replacement wording. Ask the
drafter to push back where it disagrees, with reasons. Disagreement is useful. Silence is not
agreement.
