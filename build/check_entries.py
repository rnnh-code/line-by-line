#!/usr/bin/env python3
"""Check entry files: format, prose rules, value maths, and every quote against its page.

  python3 build/check_entries.py data/entries/registered.json        check one file
  python3 build/check_entries.py --all                               check every file
  python3 build/check_entries.py FILE --no-fetch                     skip the page checks
  python3 build/check_entries.py FILE --refresh                      re-download every page first

Exit code 0 only when there are no ERROR lines. WARN lines do not fail the check.
"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine, fetch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JUR = {"federal", "ontario", "federal+ontario"}
KIND = {"deduction", "credit", "refundable credit", "benefit", "exemption", "registered plan",
        "deferral", "rebate", "rate", "strategy"}
STATUS = {"law", "proposed", "ended"}
FOR = {"everyone", "employee", "self-employed", "business owner", "investor", "parent", "senior", "student",
       "homeowner", "home buyer", "renter", "low income", "caregiver", "disability", "farmer", "donor", "landlord", "newcomer"}
TOPIC = {"Retirement and savings plans", "Seniors", "Family and children", "Benefits and low income",
         "Health and disability", "Work and employment", "Education", "Home and housing", "Investing",
         "Giving", "Filing and fixing", "Self-employed", "Business owners"}
DEADLINE = {"year-end", "rrsp", "filing", "fixed-date", "rolling", "none"}
DONE_BY = {"you", "your employer", "automatic", "a professional"}
PERSON_PAT = re.compile(r"\b(spouse|partner|child|children|parent|senior|retire[ds]?|pension|aged? \d\d|you are \d\d|farm\w*|self-employed|corporation|your (?:business|company)|student|couple|family)\b", re.I)
# plain single-employee examples whose wording trips the pattern (a workplace pension, shares of a small business corporation)
PERSON_DEFAULT_OK = {"refundable-medical-expense-supplement", "business-investment-loss", "rpp-deduction", "prpp",
                     "small-business-deduction", "sred-credits", "ontario-made-manufacturing-credit", "ontario-regional-opportunities-credit",
                     "ontario-employer-health-tax-exemption"}
COMP = {"deduction", "credit", "tax_credit", "donation", "medical", "refundable", "fixed",
        "exempt_income", "exempt_gain", "shift_income", "deduction_ti", "gain_deduction", "household"}
PRIMARY = ("canada.ca", "gc.ca", "ontario.ca", "parl.ca", "ourcommons.ca", "sencanada.ca", "ola.org",
           "canlii.org", "tsx.com", "bankofcanada.ca", "toronto.ca")
LAW_HOSTS = ("laws-lois.justice.gc.ca", "laws.justice.gc.ca", "ontario.ca/laws", "parl.ca", "canlii.org", "canada.ca", "ontario.ca")
BANNED = ["genuinely", "really", "truly", "actually", "leverage", "underscore", "utilize", "delve", "robust",
          "seamless", "navigate the", "game-changer", "unlock"]
TEXT_FIELDS = ["name", "short", "summary", "answer", "who", "status_note"]


def texts(e):
    for f in TEXT_FIELDS:
        if e.get(f):
            yield f, e[f]
    for i, s in enumerate(e.get("steps", [])):
        yield f"steps[{i}]", s.get("step", "") + " " + s.get("detail", "")
    for i, s in enumerate(e.get("needs", [])):
        yield f"needs[{i}]", s
    for i, s in enumerate(e.get("watch_outs", [])):
        yield f"watch_outs[{i}]", s
    for i, a in enumerate(e.get("amounts", [])):
        yield f"amounts[{i}]", a.get("label", "") + " " + str(a.get("value", ""))
    if e.get("in_2027"):
        yield "in_2027", e["in_2027"].get("line", "")
    v = e.get("value") or {}
    for k in ("scenario", "note", "illustrative"):
        if v.get(k):
            yield f"value.{k}", v[k]
    if isinstance(v.get("max"), dict) and v["max"].get("scenario"):
        yield "value.max.scenario", v["max"]["scenario"]
    d = e.get("deadline") or {}
    if d.get("words"):
        yield "deadline.words", d["words"]


def digits(s):
    return re.findall(r"\d[\d,]*(?:\.\d+)?", str(s))


def check_entry(e, slugs, do_fetch, refresh, out):
    slug = e.get("slug", "?")
    def err(m): out.append(("ERROR", slug, m))
    def warn(m): out.append(("WARN", slug, m))

    need = ["slug", "name", "short", "jurisdiction", "kind", "topic", "for", "status", "summary", "answer", "who",
            "amounts", "deadline", "done_by", "claim", "law", "steps", "watch_outs", "value", "sources"]
    for k in need:
        if k not in e:
            err(f"missing field {k}")
    if any(k not in e for k in need):
        return
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug): err("slug must be kebab-case")
    if e["jurisdiction"] not in JUR: err(f"jurisdiction {e['jurisdiction']!r}")
    if e["kind"] not in KIND: err(f"kind {e['kind']!r}")
    if e["status"] not in STATUS: err(f"status {e['status']!r}")
    if e["topic"] not in TOPIC: err(f"topic {e['topic']!r}")
    if e["status"] != "law" and not e.get("status_note"): err("status_note required when status is proposed or ended")
    bad = [t for t in e["for"] if t not in FOR]
    if bad or not e["for"]: err(f"for tags {bad or 'empty'}")
    if e["done_by"] not in DONE_BY: err(f"done_by {e['done_by']!r}")
    if len(e["name"]) > 70: err("name over 70 characters")
    if len(e["short"]) > 34: err("short over 34 characters")
    if len(e["summary"]) > 170: err(f"summary is {len(e['summary'])} characters (max 170)")
    n = len(e["answer"].split())
    if not 35 <= n <= 110: err(f"answer is {n} words (35 to 110)")
    if len(e["who"].split()) > 70: err("who over 70 words")
    if not 2 <= len(e["steps"]) <= 6: err("need 2 to 6 steps")
    if not 1 <= len(e["watch_outs"]) <= 5: err("need 1 to 5 watch_outs")
    d = e["deadline"]
    if d.get("type") not in DEADLINE: err(f"deadline.type {d.get('type')!r}")
    if d.get("date") and not re.fullmatch(r"20\d\d-\d\d-\d\d", d["date"]): err("deadline.date must be YYYY-MM-DD or null")
    if not d.get("words"): err("deadline.words missing")
    law = e["law"]
    if not law.get("cite") or not law.get("url"): err("law needs cite and url")
    elif not any(h in law["url"] for h in LAW_HOSTS): err(f"law.url must be a government or CanLII page: {law['url']}")
    if not isinstance(e["claim"], dict) or not e["claim"].get("where"): err("claim.where missing")
    for r in e.get("related", []):
        if slugs and r not in slugs: warn(f"related slug {r!r} not in master list")

    # prose rules
    for f, t in texts(e):
        if "—" in t or "–" in t: err(f"{f}: contains a dash character; write 'to' or use a comma")
        if re.search(r"\bnot [^.]{1,40}, but\b", t, re.I): err(f"{f}: 'not X, but Y' construction")
        for w in BANNED:
            if re.search(r"\b" + re.escape(w) + r"\b", t, re.I): err(f"{f}: banned word {w!r}")
        if re.search(r"\b(I|we|our)\b", t): warn(f"{f}: first person")

    # sources
    srcs = {}
    for s in e["sources"]:
        for k in ("n", "url", "publisher", "quote"):
            if k not in s: err(f"source missing {k}")
        if "n" in s: srcs[s["n"]] = s
    if len(srcs) < 2: err("need at least 2 sources")
    if not any(any(h in s.get("url", "") for h in PRIMARY) for s in srcs.values()): err("no government source")
    for s in srcs.values():
        prim = any(h in s.get("url", "") for h in PRIMARY)
        if s.get("primary") is not None and bool(s["primary"]) != prim: warn(f"source {s['n']} primary flag does not match host")
        q = s.get("quote", "")
        if len(q.split()) > 60: err(f"source {s['n']}: quote over 60 words")
        if s.get("figure") and fetch.loose(s["figure"]) not in fetch.loose(q): err(f"source {s['n']}: figure {s['figure']!r} is not inside its quote")
        if do_fetch and q and s.get("url"):
            try:
                page = fetch.loose(fetch.get(s["url"], refresh=refresh))
            except RuntimeError as ex:
                err(f"source {s['n']}: {ex}")
                continue
            if fetch.loose(q) not in page:
                # allow a quote stitched from table cells: every chunk split on ' | ' must be present
                parts = [p for p in re.split(r"\s*(?:\||\.\.\.)\s*", fetch.loose(q)) if len(p) > 2]
                if not parts or not all(p in page for p in parts):
                    err(f"source {s['n']}: quote not found on page {s['url']}")
    for i, a in enumerate(e["amounts"]):
        if not a.get("label") or a.get("value") in (None, ""): err(f"amounts[{i}] needs label and value"); continue
        if a.get("derived"):
            if not a.get("calc"): err(f"amounts[{i}] derived but no calc")
            continue
        s = srcs.get(a.get("source"))
        if not s: err(f"amounts[{i}] source {a.get('source')!r} not in sources"); continue
        dg = digits(a["value"])
        if dg and not any(x in fetch.loose(s.get("quote", "")) for x in dg):
            err(f"amounts[{i}] value {a['value']!r} does not appear in the quote of source {s['n']}")
    if e.get("in_2027"):
        i27 = e["in_2027"]
        if i27.get("status") not in ("law", "proposed", "announced"): err("in_2027.status must be law, proposed or announced")
        if i27.get("source") not in srcs: err("in_2027.source not in sources")

    # value
    v = e["value"]
    if "illustrative" in v:
        if len(v["illustrative"].split()) < 8: err("value.illustrative too short")
    else:
        for label, blk in (("value", v), ("value.max", v.get("max"))):
            if blk is None: continue
            if not blk.get("scenario"): err(f"{label}.scenario missing")
            comps = blk.get("components") or []
            if not comps: err(f"{label}.components missing"); continue
            if any(c.get("kind") not in COMP for c in comps): err(f"{label}: unknown component kind"); continue
            try:
                vals = [engine.saving(comps, lv, i, v.get("lift", True)) for i, lv in enumerate(engine.LEVELS)]
            except Exception as ex:
                err(f"{label}: cannot compute ({ex})"); continue
            out.append(("VALUE", slug, f"{label}: " + "  ".join(f"${x:,.0f}" for x in vals) + f"   [{blk['scenario']}]"))
            if any(x < -0.5 for x in vals): err(f"{label}: negative saving")
        # an example about a family, a senior, a farmer or a business must name its person: the default is a single employee
        if not v.get("person") and slug not in PERSON_DEFAULT_OK and v.get("components"):
            m = PERSON_PAT.search(v["scenario"] + " " + ((v.get("max") or {}).get("scenario") or ""))
            if m: err(f'value.person missing: the scenario mentions "{m.group(0)}", so say who the example person is')
        if any(c.get("kind") == "household" for c in (v.get("components") or [])) and "lift" in v:
            err("value.lift has no effect beside a household component: remove it")
            if all(x < 0.5 for x in vals): warn(f"{label}: saves nothing at every income level")


def main():
    a = sys.argv[1:]
    files = sorted(glob.glob(os.path.join(ROOT, "data", "entries", "*.json"))) if "--all" in a else [x for x in a if not x.startswith("--")]
    if not files:
        sys.exit(__doc__)
    slugs = set()
    mp = os.path.join(ROOT, "data", "master.tsv")
    if os.path.exists(mp):
        slugs = {ln.split("\t")[1] for ln in open(mp).read().splitlines()[1:] if "\t" in ln}
    total_err = 0
    quiet = "--quiet" in a
    for f in files:
        try:
            data = json.load(open(f))
        except Exception as ex:
            print(f"ERROR {f}: not valid JSON ({ex})"); total_err += 1; continue
        if not isinstance(data, list):
            print(f"ERROR {f}: top level must be a list of entries"); total_err += 1; continue
        out = []
        seen = set()
        for e in data:
            if e.get("slug") in seen: out.append(("ERROR", e.get("slug"), "duplicate slug"))
            seen.add(e.get("slug"))
            check_entry(e, slugs, "--no-fetch" not in a, "--refresh" in a, out)
        ne = sum(1 for o in out if o[0] == "ERROR")
        total_err += ne
        print(f"== {os.path.basename(f)}: {len(data)} entries, {ne} errors, {sum(1 for o in out if o[0]=='WARN')} warnings")
        for lvl, slug, m in out:
            if quiet and lvl != "ERROR": continue
            print(f"  {lvl:5} {slug}: {m}")
    if "--refresh" in a:
        note = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "notes", "_pages-not-refetched.txt")
        if "--all" in a:
            open(note, "w").write("\n".join(fetch.NOT_REFETCHED) + ("\n" if fetch.NOT_REFETCHED else ""))
        if fetch.NOT_REFETCHED:
            print(f"\nNOTE: {len(fetch.NOT_REFETCHED)} pages refused a fresh download; their quotes were matched against the saved copy:")
            for u in fetch.NOT_REFETCHED: print("  " + u)
    print("\nPASS" if not total_err else f"\n{total_err} ERRORS")
    sys.exit(1 if total_err else 0)


if __name__ == "__main__":
    main()
