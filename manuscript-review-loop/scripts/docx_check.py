"""Mechanical final check for a manuscript .docx. Prints a PASS/WARN/FAIL report; exits 1 on any FAIL.

Usage:
  python docx_check.py Manuscript.docx [--body-limit 450] [--abstract-limit 250] [--refs-limit 5]
      [--abstract-start Abstract] [--body-start "Dear Editor,"]
      [--body-end "Statements and Declarations"] [--refs-start References] [--clean]

Checks:
  hygiene    highlight runs (with --clean), tracked changes, comments, hidden text
  metadata   "python-docx" or AI-tool names in metadata, hidden title vs visible title,
             python-docx 2013 created date, author fields
  punctuation semicolons, em/en dashes and "--" in abstract and body (default rule: zero)
  counts     abstract and body words against limits
  citations  [n] / superscript numbers: first-use order, every reference cited, no orphan citations
Section boundaries are found by the start markers; adjust them for article types without "Dear Editor,".
"""
import argparse, re, sys, zipfile
import docx
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

AI_WORDS = ("python-docx", "python", "chatgpt", "openai", "claude", "anthropic", "gemini", "copilot")
results = []


def report(level, area, msg):
    results.append(level); print(f"{level:4}  {area:11} {msg}")


def find(paras, marker, start=0):
    for i in range(start, len(paras)):
        if paras[i].strip().lower().startswith(marker.lower()):
            return i
    return None


def words(texts):
    return sum(len(re.findall(r"\S+", t)) for t in texts)


def expand(spec):
    out = []
    for part in re.split(r"[,\s]+", spec.strip()):
        m = re.fullmatch(r"(\d+)[-–](\d+)", part)
        if m:
            a, b = int(m[1]), int(m[2])
            out += list(range(a, b + 1)) if 0 < b - a < 50 else []
        elif part.isdigit():
            out.append(int(part))
    return out


def citations(doc_paras):
    """Numbers cited in body paragraphs, in order: [1], [2,3], [4-6] and superscript digit runs."""
    seq = []
    for p in doc_paras:
        for m in re.finditer(r"\[(\d+(?:\s*[-–,]\s*\d+)*)\]", p.text):
            seq += expand(m[1])
        buf = ""  # Word may split one superscript citation across several runs ("1" + "6")
        for r in list(p.runs) + [None]:
            if r is not None and r.font.superscript:
                buf += r.text or ""
                continue
            for m in re.finditer(r"\d+(?:\s*[-–,]\s*\d+)*", buf):
                seq += expand(m[0])
            buf = ""
    return seq


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--body-limit", type=int); ap.add_argument("--abstract-limit", type=int)
    ap.add_argument("--refs-limit", type=int)
    ap.add_argument("--abstract-start", default="Abstract")
    ap.add_argument("--body-start", default="Dear Editor")
    ap.add_argument("--body-end", default="Statements and Declarations")
    ap.add_argument("--refs-start", default="References")
    ap.add_argument("--clean", action="store_true", help="file must have no highlights")
    a = ap.parse_args()

    d = docx.Document(a.path)
    z = zipfile.ZipFile(a.path)
    names = z.namelist()
    body_xml = z.read("word/document.xml").decode("utf8")
    P = [Paragraph(x, d._body) for x in d.element.body.iter(qn("w:p"))]  # body + tables, document order
    T = [p.text for p in P]
    print(f"== {a.path}")

    # hygiene
    hl = sum(1 for p in P for r in p.runs if r.font.highlight_color is not None)
    if a.clean:
        report("PASS" if hl == 0 else "FAIL", "hygiene", f"highlight runs: {hl}")
    else:
        report("INFO", "hygiene", f"highlight runs: {hl}")
    tc = body_xml.count("<w:ins ") + body_xml.count("<w:del ")
    report("PASS" if tc == 0 else "FAIL", "hygiene", f"tracked changes: {tc}")
    com = "word/comments.xml" in names or "commentReference" in body_xml
    report("FAIL" if com else "PASS", "hygiene", f"comments part present: {com}")
    vanish = body_xml.count("<w:vanish")
    report("PASS" if vanish == 0 else "WARN", "hygiene", f"hidden-text runs: {vanish}")

    # metadata
    cp = d.core_properties
    meta = " ".join(z.read(n).decode("utf8", "ignore") for n in names if n.startswith("docProps/")).lower()
    hits = [w for w in AI_WORDS if w in meta]
    report("FAIL" if hits else "PASS", "metadata", f"tool names in metadata: {hits or 'none'}")
    report("FAIL" if (cp.comments or "").strip() else "PASS", "metadata", f"comments/description: {cp.comments!r}")
    visible = next((t.strip() for p, t in zip(P, T) if t.strip() and p.runs and p.runs[0].bold and len(t) > 20), "")
    if cp.title and visible and cp.title.strip() != visible:
        report("WARN", "metadata", f"hidden title differs from visible.\n                  hidden:  {cp.title!r}\n                  visible: {visible!r}")
    else:
        report("PASS", "metadata", f"hidden title: {cp.title!r}")
    if cp.created and cp.created.year == 2013:
        report("WARN", "metadata", "created date is 2013 (python-docx default template)")
    report("INFO", "metadata", f"author: {cp.author!r}, last modified by: {cp.last_modified_by!r}, revision {cp.revision}")

    # sections
    ia = find(T, a.abstract_start)
    ib = find(T, a.body_start)
    ie = find(T, a.body_end, ib or 0) or find(T, a.refs_start, ib or 0)
    ir = find(T, a.refs_start, ib or 0)
    abstract = []
    if ia is not None:  # from the heading to Keywords / the body start / the next bold heading
        stop = next((i for i in range(ia + 1, len(T)) if T[i].lower().startswith(("keywords", "key words"))
                     or (ib is not None and i >= ib)), min(len(T), ia + 12))
        abstract = [T[ia][len(a.abstract_start):].lstrip(": ")] + [t for t in T[ia + 1:stop] if t.strip()]
        abstract = [t for t in abstract if t.strip()]
    body = T[ib + 1:ie] if ib is not None and ie else []
    if ib is None:
        report("WARN", "counts", f"body start {a.body_start!r} not found; pass --body-start")

    # punctuation (abstract + body only; references may keep their style punctuation)
    text = "\n".join(abstract + body)
    for name, pat in (("semicolons", ";"), ("em dashes", "—"), ("en dashes", "–"), ('"--"', "--")):
        n = text.count(pat)
        report("PASS" if n == 0 else "FAIL", "punctuation", f"{name} in abstract+body: {n}")

    # counts
    if abstract:
        n = words(abstract)
        lvl = "WARN" if n == 0 else ("PASS" if not a.abstract_limit or n <= a.abstract_limit else "FAIL")
        report(lvl, "counts", f"abstract words: {n}" + (f" / {a.abstract_limit}" if a.abstract_limit else ""))
    if body:
        n = words(body)
        lvl = "PASS" if not a.body_limit or n <= a.body_limit else "FAIL"
        report(lvl, "counts", f"body words: {n}" + (f" / {a.body_limit}" if a.body_limit else "") + "  (salutation and headings excluded)")

    # citations
    refs = [t for t in T[ir + 1:] if re.match(r"\s*\d+[.)]?\s", t)] if ir is not None else []
    auto = False
    if ir is not None and not refs:  # Word auto-numbered list: numbers are not in the text
        refs = [f"{k}. {P[i].text}" for k, i in enumerate(
            (i for i in range(ir + 1, len(P)) if P[i].text.strip() and P[i]._p.find(".//" + qn("w:numPr")) is not None), 1)]
        auto = bool(refs)
    if refs:
        nref = len(refs)
        if a.refs_limit:
            report("PASS" if nref <= a.refs_limit else "FAIL", "citations", f"references: {nref} / {a.refs_limit}")
        seq = citations(P[(ib or 0):(ir or len(P))])
        first = list(dict.fromkeys(seq))
        report("PASS" if first == list(range(1, len(first) + 1)) else "FAIL", "citations", f"first-use order: {first}")
        uncited = sorted(set(range(1, nref + 1)) - set(seq))
        orphan = sorted(set(seq) - set(range(1, nref + 1)))
        report("PASS" if not uncited else "FAIL", "citations", f"uncited references: {uncited or 'none'}")
        report("PASS" if not orphan else "FAIL", "citations", f"citations with no reference: {orphan or 'none'}")
        nums = [int(re.match(r"\s*(\d+)", r)[1]) for r in refs]
        if auto:
            report("INFO", "citations", f"reference list uses Word auto-numbering ({nref} items)")
        else:
            report("PASS" if nums == list(range(1, nref + 1)) else "FAIL", "citations", f"reference list numbering: {nums}")
        nodoi = [r[:40] for r in refs if not re.search(r"10\.\d{4,9}/\S+", r)]
        report("PASS" if not nodoi else "WARN", "citations", f"references without DOI: {nodoi or 'none'}")
    else:
        report("WARN", "citations", "no numbered reference list found after " + repr(a.refs_start))

    fails = results.count("FAIL"); warns = results.count("WARN")
    print(f"== {fails} FAIL, {warns} WARN")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
