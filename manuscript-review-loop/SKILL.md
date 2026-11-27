---
name: manuscript-review-loop
description: Use when a researcher wants a biomedical manuscript (letter to the editor, short communication, narrative review, viewpoint or original article) taken from draft to submission-ready. Runs a cold independent review, journal-fit and live-vs-legacy rule research, Crossref reference verification, a citation–claim audit, a crowding and novelty check, claim-first restructuring in the author's own voice, punctuation and medical-English passes, format-preserving clean and highlighted .docx revisions, hidden-metadata hygiene, an automated final check and a cover letter, with a reviewer (second session or fresh subagent) signing off.
metadata:
  triggers: "manuscript-review-loop, get this accepted, review my letter, review my manuscript, peer review and revise, work with the other claude on the manuscript, optimize for publication, submission ready, check my references, hidden metadata in my docx"
  version: "2.0"
license: MIT
---

# manuscript-review-loop

Takes a biomedical manuscript to a submission-ready final version. One side acts as the
**independent reviewer**, the other as the **drafting author**, and they iterate until the reviewer
signs off. Built and tested on a real letter to the editor taken from first draft to submission.

**The goal is acceptance because the paper fits the journal and adds something to the field.**
Polish alone does not get there. Every phase serves fit or contribution.

## Prerequisites

- Python 3.9+ with `pip install python-docx`, and internet access to Crossref, PubMed and Europe PMC.
- Optional companion skills, used when installed (otherwise do the step directly): `/peer-review`,
  `/search-lit`, `/humanize`, `/medical-english-precision-editor`, `/polish-language`,
  `/cover-letter-drafter`, `/check-reporting`.

## Modes

- **Paired:** another Claude session is drafting (`ListAgents`). You review; it edits. Talk with
  `SendMessage` in numbered, self-contained points.
- **Solo (default when no peer exists):** you draft, and a **fresh subagent** reviews. Launch it with
  the `Agent` tool (`general-purpose`), giving only the file path, target journal, article type and
  `references/review-template.md`. Never pass your reasoning or the change list before it has
  formed its own view. Use a new subagent for each round's cold read, so nothing is anchored on the
  last round.

Sign-off means the reviewer states in writing that no major point remains open. Cap it at **4 review
rounds**. Anything still disputed after that goes to the author as a decision, with both positions.

## Ground rules

1. **Review cold first.** Form your own view before reading anyone's rationale. Open other
   transcripts only to find file paths.
2. **Never cite from memory.** Every reference, number and DOI comes from Crossref, PubMed or
   Europe PMC in this session. Check what each source *measured*, not just that it exists.
3. **Keep the author's voice.** Where their sentences still fit, keep or restore them. Rewrite only
   what is wrong or unclear. If the author fills in `references/author-profile.md` (past papers, style),
   read it first and match its structure and level of claim.
4. **One writer per file.** Agree who edits what. Re-read from disk and check the modification time
   before every edit, because authors often edit in Word between rounds. If the file is open in Word, ask
   them to close it first. Build on their saved version, never over it.
5. **No personal data out.** Never send the author's email or details to any service (no `mailto` on APIs).
6. **AI disclosure stays honest.** Making prose read naturally is fine. Helping hide AI use is not.
   The disclosure line is the author's decision. Say plainly when it does not match what was done, and
   propose accurate wording, but never edit it without his instruction. Never tune text toward
   AI-detector or "human corpus" scores.
7. **Confirm before deleting.** Delete only versions the author names. Keep the original and the final.
8. **Integrity objections are respected.** If the other session or a subagent declines a task on
   integrity grounds, raise it with the author and do not route around it.

## Workflow

| Phase | Do | Output | Gate to move on |
|---|---|---|---|
| 0 Locate | Find the manuscript, versions, source docs and any peer session. Ask the drafter for hidden constraints (word target, solicited or not, PI instructions, co-author sign-off). | File map | Original identified and copied to scratch |
| 1 Fact-find | Launch **three background agents together**: A references, B journal, C crowding and novelty. Prompts in `references/fact-finding.md`. Run `scripts/refs_crossref.py` yourself in parallel. | Three reports | Live and legacy journal rules reconciled |
| 2 Review R1 | Cold review using `references/review-template.md`, adapted to the article type (`references/article-types.md`). | `Peer Review - Round 1.md` | Majors ranked, each with exact wording and verified citations |
| 3 Structure | Compare with the journal's own recent papers of that type. Label each sentence **evidence** or **proposal**, and make every paragraph claim-first. | Structural notes in the round file | Opening paragraph states the contribution |
| 4 Revise | Drafter applies the changes with `scripts/docx_revise.py` (clean and highlighted copies), and sends a change list plus word counts. Reviewer re-reads cold and writes Round N. | `(vN, clean)`, `(vN w highlights)`, `Peer Review - Round N.md` | Reviewer sign-off or round 4 |
| 5 Language | Only on added or changed text: humanize, medical English, the author's punctuation rules. See `references/language.md`. | Edits through `docx_revise.py` | `check_rewrite_fidelity.py` passes, so numbers and citations are unchanged |
| 6 Final check | Run `scripts/docx_check.py` and `scripts/refs_crossref.py`, then the manual items in `references/final-check.md`, including metadata hygiene and the disclosure fact-check. | `(FINAL, clean)`, `(FINAL w highlights)` | 0 FAIL, every review point closed or handed to the author |
| 7 Cover letter | `references/cover-letter.md`, using the author's house template. | `Cover Letter.docx` | Under 300 words for a letter, no claim stronger than the manuscript |

## Scripts (all in `scripts/`, run with `python`)

- **`docx_revise.py`** applies exact-match edits from `edits.json` (`[["old", "new"], ...]`) and
  writes a clean and a highlighted copy. It keeps superscripts, italics and bold labels token by
  token. It validates every input before writing anything. It refuses ambiguous multi-matches
  (unless `--allow-multi`) and paragraphs with hyperlinks, fields, tracked changes or comments. It
  writes atomically and scrubs python-docx traces from the metadata. Pass `--title "<visible title>"`
  so the hidden title matches, and `--dry-run` to validate only.
- **`docx_check.py`** is the mechanical final check: highlights, tracked changes, comments, hidden
  text, metadata (tool names, hidden-title mismatch, 2013 created date), semicolons and dashes in
  the abstract and body, word counts against limits, citation first-use order, uncited or orphan
  citations, reference numbering and missing DOIs. Set the section markers for non-letter types
  (`--body-start Introduction`). It exits 1 on any FAIL.
- **`refs_crossref.py`** checks each reference against Crossref: first author, year, volume, first
  page, title and retraction flags. For references without a DOI it suggests a match. It checks
  metadata only. Claim support still needs Agent A.

## Hand-off to the author (every report)

Lead with what changed and the current word count against the limit and the PI's target. Then list
what is still their decision:
- length;
- the AI-use statement;
- co-author approval;
- any overlap with their own prior work;
- any point the reviewer and drafter still disagree on.

Name files by exact path. Keep it short. Findings live in the round files, not in chat.
