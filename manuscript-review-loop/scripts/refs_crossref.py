"""Verify a manuscript's numbered reference list against Crossref.

Usage:
  python refs_crossref.py Manuscript.docx [--refs-start References] [--json out.json]

For each reference with a DOI it fetches the Crossref record and compares first-author surname,
year, volume, first page and title. References without a DOI get a bibliographic search and the
best candidate DOI is shown for a human to confirm. Nothing is sent except the DOI or the reference
text itself: no email, no user agent identity (ground rule 5).

This checks metadata only. Whether each source supports the claim it is cited for still needs the
abstract or full text (Phase 1, Agent A).
"""
import argparse, difflib, json, re, sys, time, unicodedata, urllib.parse, urllib.request
import docx

API = "https://api.crossref.org/works"


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]+", " ", s).strip()


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "reference-check/1.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)["message"]
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 * (attempt + 1))
        except Exception:
            time.sleep(2 * (attempt + 1))
    return None


def refs_from_docx(path, marker):
    T = [p.text.strip() for p in docx.Document(path).paragraphs]
    start = next((i for i, t in enumerate(T) if t.lower().startswith(marker.lower())), None)
    if start is None:
        sys.exit(f"no {marker!r} heading found")
    return [t for t in T[start + 1:] if re.match(r"\d+[.)]?\s", t)]


def check(ref):
    out = {"ref": ref, "issues": []}
    m = re.search(r"(10\.\d{4,9}/[^\s\]>]+)", ref)
    doi = m[1].rstrip(".,;") if m else None
    if not doi:
        q = urllib.parse.quote(re.sub(r"^\d+[.)]?\s*", "", ref)[:300])
        res = get(f"{API}?query.bibliographic={q}&rows=1")
        item = (res or {}).get("items", [None])[0] if res else None
        out["status"] = "NO DOI"
        if item:
            out["suggest"] = f"{item.get('DOI')} | {(item.get('title') or [''])[0][:90]}"
        return out
    rec = get(f"{API}/{urllib.parse.quote(doi)}")
    if not rec:
        out["status"] = "DOI NOT FOUND"; return out
    out["doi"] = doi
    ref = re.sub(r"(https?://\S+|doi:\s*\S+|10\.\d{4,9}/\S+)", " ", ref)  # compare against the citation, not the DOI
    authors = rec.get("author") or []
    fam = norm(authors[0].get("family", "")) if authors else ""
    if fam and fam.split()[0] not in norm(ref)[:80]:
        out["issues"].append(f"first author is {authors[0].get('family')!r}")
    years = {str(p[0]) for k in ("published-print", "published-online", "issued")
             for p in (rec.get(k) or {}).get("date-parts", [[None]]) if p and p[0]}
    if years and not any(y in ref for y in years):
        out["issues"].append(f"year should be {'/'.join(sorted(years))}")
    vol = rec.get("volume")
    if vol and not re.search(rf"(?<!\d){re.escape(vol)}(?!\d)", ref):
        out["issues"].append(f"volume should be {vol}")
    page = (rec.get("page") or rec.get("article-number") or "").split("-")[0]
    if page and page not in ref:
        out["issues"].append(f"first page/article no. should be {page}")
    title = (rec.get("title") or [""])[0]
    if title:
        best = max((difflib.SequenceMatcher(None, norm(title), norm(seg)).ratio()
                    for seg in re.split(r"\.\s", ref)), default=0)
        if best < 0.8:
            out["issues"].append(f"title differs: {title[:90]!r}")
    if rec.get("relation", {}).get("is-retracted-by") or "retract" in norm(title):
        out["issues"].append("RETRACTION flagged on Crossref")
    out["status"] = "OK" if not out["issues"] else "CHECK"
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path"); ap.add_argument("--refs-start", default="References"); ap.add_argument("--json")
    a = ap.parse_args()
    rows = []
    for ref in refs_from_docx(a.path, a.refs_start):
        r = check(ref); rows.append(r)
        print(f"{r['status']:13} {ref[:70]}")
        for i in r["issues"]:
            print(f"{'':14}- {i}")
        if r.get("suggest"):
            print(f"{'':14}? best match: {r['suggest']}")
        time.sleep(0.5)
    if a.json:
        json.dump(rows, open(a.json, "w", encoding="utf8"), indent=1, ensure_ascii=False)
    bad = sum(r["status"] != "OK" for r in rows)
    print(f"== {len(rows) - bad}/{len(rows)} references match Crossref")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
