# Phase 1: parallel fact-finding

Launch A, B and C in one message as background agents (`Agent`, `general-purpose`). Each prompt below
is self-contained. Fill the `<…>` fields. Tell every agent: read-only, never send personal data, and
verify every DOI on Crossref or PubMed in this session.

## Agent A: reference and claim audit

> Manuscript: `<path>` (copy it to scratch first; it may be open in Word). For every numbered
> reference:
> 1. Check metadata against Crossref and PubMed (authors, journal, year, volume, issue, pages, DOI).
> 2. Read the abstract (and the full text from Europe PMC or PMC when open access). Quote the
>    manuscript sentence citing it, and rate it **supported / overstated / unsupported**, with the
>    source's real numbers (effect size, CI, population, design, comparator).
> 3. Flag: a review cited where a primary study exists; a claim attributed to a paper that does not
>    contain it; prevention findings stretched to treatment; incidence reported as severity; a missing
>    comparator ("than controls").
> 4. List 3 to 5 papers from the last 5 years that a specialist reviewer would expect, with verified
>    DOIs and one line on what each adds.
> Return a table plus the list. Do not edit any file.

## Agent B: journal rules and fit

> Target journal: `<journal>`. Article type: `<type>`. Report with links:
> - Aims and scope, impact factor, publisher, OA model and fees.
> - Exact rules for this article type: word limit, references, authors, abstract (structured or
>   not, length), keywords, title page, declarations, AI policy and its tiers, reference style.
> - Whether letters must respond to a published article.
> - The **live** publisher page AND any **legacy** author instructions (for example a
>   pre-publisher-transfer PDF). Quote both where they differ.
> - 3 to 5 recent papers on this topic **in this journal**, with DOIs, that the manuscript could cite.
> - Current editors-in-chief (for the cover letter), from the journal's own page.

**Then reconcile it yourself.** Fetch the live page directly. When live and legacy rules conflict,
default to meeting both (a letter under the legacy limit also meets a looser live rule). Tell the author
where their PI's instructions override that.

## Agent C: crowding and novelty

> Load `/search-lit` (Crowding Check mode). Manuscript claim(s): `<1–3 sentence summary of the
> proposition>`. Run PubMed searches on the exact framing (condition + bidirectional/cycle/mechanism +
> exposure) and close variants. Classify each manuscript point:
> - **Covered:** best existing source to acknowledge.
> - **Open:** this is the contribution.
> - **Already in a guideline:** cite the guideline plus evidence of low uptake, and reframe as a
>   guidance-practice gap.
> Also search for the authors' own prior work (every listed author; preprints, narrative
> reviews). Report any overlap, which must be cited and disclosed to avoid duplicate-publication
> concerns.

## Run yourself while the agents work

```
python scripts/refs_crossref.py "<manuscript.docx>"
python scripts/docx_check.py "<manuscript.docx>" --body-limit <n> --abstract-limit <n> --refs-limit <n>
```

The first gives a metadata baseline. The second gives the starting word count, punctuation and
citation order, so Round 1 can cite exact numbers.
