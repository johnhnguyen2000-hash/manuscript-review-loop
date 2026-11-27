# Phase 5: language passes (added or changed text only)

Run them in this order. After each rewrite, prove nothing factual moved:

```
python ~/.claude/skills/humanize/scripts/check_rewrite_fidelity.py --before before.txt --after after.txt
```

Numbers and citations must be unchanged in count, order and sentence. Export paragraph text to .txt
files for this (python-docx `p.text`).

## 1. Humanize (`/humanize`)

- Run `~/.claude/skills/humanize/scripts/check_sentence_variety.py` on the body text. A missing
  short or long band is a lead to read, not a target.
- These are manual checks (no script exists for them). Remove:
  - signposts ("Notably", "Importantly", "Interestingly");
  - copula avoidance ("represents", "serves as", "stands as");
  - stacked hedges ("may potentially");
  - rule-of-three padding;
  - epigram or aphorism closing lines;
  - "not only… but also" reveals.
- Keep the author's own sentences. A rewrite that touches more than the flagged phrase needs a reason.

## 2. Medical English (`/medical-english-precision-editor`)

- Tense: past for completed studies ("found", "reported"), present perfect for the literature ("has
  been associated"), present for the authors' proposal ("we propose").
- One term per concept (cycle, not cycle/loop/spiral; model, not model/framework).
- Misplaced modifiers and unclear "this"/"it".
- Claim boundaries can only get narrower in editing, never stronger.

## 3. Punctuation and style rules (defaults, replace with the author's own)

- **No semicolons, em dashes, en dashes or "--"** in the abstract or body. Split lists into
  sentences, and write ranges as "3 to 4". Reference-style semicolons and hyphenated page ranges stay.
- Claim-first paragraphs: proposition, then evidence.
- Contributions in simple prose: "JHN: … MJ: …".
- No superlatives ("first", "novel", "groundbreaking") unless Agent C proved it.

## 4. Hedging follows the evidence

Remove *stacked* hedges, but keep exactly one hedge on every causal or interpretive clause the
evidence does not establish. Never remove a hedge to hit a style metric. Never add confidence the
cited study does not have.

## 5. Optional `/polish-language` sweep

Check abbreviations (define them at first use in the abstract and again in the body), US/UK spelling
consistency, "P" vs "p", and number style.
