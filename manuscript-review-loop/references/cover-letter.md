# Phase 7: cover letter

Load `/cover-letter-drafter`. Write `Cover Letter.docx` next to the manuscript.

- **House template:** the author's previous cover letter (.docx), if they have one. Copy it and replace the paragraph text with `docx_revise.py`, so fonts and spacing carry over. Then
  scrub the metadata (`--title`), because the template's properties belong to the old paper.
- **Layout:** date, then "Dear Editors of *Journal*," (journal name in italics), then gap and fit,
  proposal, implications, declarations, and "Thank you for considering our manuscript." End with the
  corresponding author's block: name, role, department, institution, address, ORCID, phone, email.
- **Length:** under 300 words for a letter or brief report, and under 400 for a review or article.
- **Address:** the current editors-in-chief, verified on the journal's own page (Agent B).
- **Paragraph 1:** exact title, article type, one concrete fit statement. Cite the journal's own
  related paper if there is one.
- **Paragraph 2:** the gap and the proposal, in the manuscript's own hedged terms.
- **Paragraph 3:** what readers can use (implications, a testable design) and an honest note that the
  framework is a hypothesis where it is one.
- **Declarations:** originality, approval by all authors, competing interests copied from the
  manuscript, ethics status, and a pointer to the AI-use statement. Any overlap with the authors'
  prior work goes in a highlighted `[Authors to confirm]` bracket, never silently left out.
- **Style rules:** no semicolons or dashes, no superlatives, no claim stronger than the manuscript,
  and never "We are pleased to submit".
- **Sign-off:** the corresponding author, on behalf of all authors.
- Run `docx_check.py --clean` on it (the punctuation and metadata sections apply. Ignore the citation
  section).
