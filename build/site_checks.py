"""Checks the built site: internal links, missing pages, prose rules. Prints findings as JSON for the critic rounds.
Usage: python3 build/site_checks.py [site folder]"""
import json, os, re, sys, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "site")
findings, n = [], 0
def add(sev, where, problem, fix):
    global n; n += 1
    findings.append({"id": f"M{n}", "severity": sev, "where": where, "problem": problem, "fix": fix})
try:
    _d = json.load(open(os.path.join(SITE, "breaks.json")))
    QUOTES = " ".join(q.get("quote", "") for x in (_d["entries"] if isinstance(_d, dict) else _d) for q in x.get("sources", []))
except Exception:
    QUOTES = ""
pages = [os.path.join(d, f) for d, _, fs in os.walk(SITE) for f in fs if f.endswith(".html")]
BAD = re.compile(r"\b(genuinely|really|truly|actually|leverage|underscore|reflects?)\b", re.I)
broken = dashes = contrast = bad = 0
for p in pages:
    t = open(p, encoding="utf-8").read()
    rel = os.path.relpath(p, SITE)
    for href in re.findall(r'(?:href|src)="([^"#?]+)[^"]*"', t):
        if re.match(r"^(https?:|mailto:|data:)", href): continue
        target = os.path.normpath(os.path.join(os.path.dirname(p), href))
        if not os.path.exists(target):
            broken += 1
            if broken <= 5: add("blocker", rel, f"Broken internal link: {href}", "Fix the link or create the page")
    body = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", t, flags=re.S)
    text = html.unescape(re.sub(r"<[^>]+>", " ", body))
    # Quoted government sentences keep their own wording, so skip the sources block.
    text = text.split("Sources", 1)[0] if "breaks" + os.sep in rel else text
    if re.search(r"[—–]", text):
        dashes += 1
        if dashes <= 5: add("minor", rel, "Em or en dash in site copy", "Rewrite without the dash")
    m = re.search(r"\bnot [^.]{1,40}, but\b", text)
    if m:
        contrast += 1
        if contrast <= 5: add("minor", rel, f'"not X, but Y" contrast: "{m.group(0)}"', "Rewrite as a plain statement")
    m = BAD.search(text)
    if m and text[max(0, m.start()-25):m.end()].strip() in QUOTES: m = None   # the government's own words
    if m:
        bad += 1
        if bad <= 8: add("nit", rel, f'Stock word "{m.group(0)}": "...{text[max(0, m.start()-40):m.end()+30].strip()}..."', "Cut or replace the word")
for f in ("index.html", "how.html", "deadlines.html", "proposed.html", "next-year.html", "agents.html", "breaks.json", "breaks.md", "llms.txt"):
    if not os.path.exists(os.path.join(SITE, f)): add("blocker", f, "Page missing from the build", "Rebuild")
try:
    d = json.load(open(os.path.join(SITE, "breaks.json")))
    es = d["entries"] if isinstance(d, dict) else d
    for x in es:
        for ext in (".html", ".md"):
            if not os.path.exists(os.path.join(SITE, "breaks", x["slug"] + ext)): add("blocker", x["slug"], f"Entry page {ext} missing", "Rebuild")
        for r in x.get("related", []):
            if not os.path.exists(os.path.join(SITE, "breaks", r + ".html")): add("minor", x["slug"], f"Related entry does not exist: {r}", "Remove or fix the slug")
except Exception as ex:
    add("blocker", "breaks.json", f"Cannot read: {ex}", "Rebuild")
print(json.dumps({"findings": findings, "summary": {"pages": len(pages), "broken_links": broken, "pages_with_dashes": dashes, "pages_with_contrast": contrast, "pages_with_stock_words": bad}}, indent=1))
