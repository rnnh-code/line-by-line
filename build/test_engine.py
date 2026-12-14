"""Checks the tax function against the published combined marginal rates
(sources/ontario-combined-marginal.csv, cross-checked there against TaxTips.ca)."""
import csv, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from engine import tax, marginal, saving, breakdown, household, LEVELS, health_premium, amt_extra

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = 0
ver = subprocess.run(["git", "describe", "--always", "--dirty"], cwd=ROOT, capture_output=True, text=True).stdout.strip() or "unknown"
print(f"Tax maths tests. Code version: {ver} ('-dirty' means uncommitted changes were tested). Site files read from site/, built just before this run.\n")

def check(name, got, want, tol):
    global fails
    ok = abs(got - want) <= tol
    if not ok:
        fails += 1
    print(("ok   " if ok else "FAIL ") + f"{name}: got {got:.4f} want {want:.4f}")

# 1. Marginal rate in the middle of every band equals the published combined rate.
rows = list(csv.DictReader(open(os.path.join(ROOT, "sources", "ontario-combined-marginal.csv"))))
for r in rows:
    lo = float(r["taxable_income_from"])
    hi = r["taxable_income_to"]
    hi = lo + 40000 if not hi.replace(".", "").isdigit() else float(hi)
    mid = max(lo + 50, (lo + hi) / 2)
    if mid < 30000:
        mid = 30000          # stay above the Ontario tax reduction zone
    # statutory bracket rate only: federal + Ontario + surtax, without the LIFT credit or the health premium (see section 10)
    check(f"statutory marginal rate, no LIFT or health premium, at {mid:,.0f}", marginal(mid) * 100, float(r["ordinary_income_pct"]), 0.011)
    check(f"  vs TaxTips at {mid:,.0f}", marginal(mid) * 100, float(r["taxtips_ordinary"]), 0.011)
    # capital gains: half the gain is taxable
    cg = (tax(mid + 2, extras=False)["total"] - tax(mid, extras=False)["total"]) / 4 * 100
    check(f"  capital gains at {mid:,.0f}", cg, float(r["capital_gains_pct"]), 0.011)

# 2. Hand calculation at $75,000 (no health premium, no LIFT).
fed = 58523 * 0.14 + (75000 - 58523) * 0.205 - 16452 * 0.14
ont = 53891 * 0.0505 + (75000 - 53891) * 0.0915 - 12989 * 0.0505
t = tax(75000, extras=False)
check("federal tax at 75,000", t["federal"], fed, 0.01)
check("Ontario tax at 75,000", t["ontario"], ont, 0.01)

# 3. Health premium band edges.
for ti, want in [(20000, 0), (25000, 300), (36000, 300), (38500, 450), (48600, 600), (72600, 750), (200600, 900), (300000, 900)]:
    check(f"health premium at {ti:,}", health_premium(ti), want, 0.001)

# 4. A $1,000 deduction saves the marginal rate (inside a flat band).
check("RRSP $1,000 at 120,000", saving([{"kind": "deduction", "amount": 1000}], 120000), 434.10, 0.2)
check("RRSP $1,000 at 300,000", saving([{"kind": "deduction", "amount": 1000}], 300000), 535.30, 0.2)
# 5. A $1,000 federal + Ontario credit amount is worth 14% + 5.05% (x1.56 with full surtax).
check("credit $1,000 at 75,000", saving([{"kind": "credit", "fed": 1000, "on": 1000}], 75000), 190.5, 0.01)
check("credit $1,000 at 180,000", saving([{"kind": "credit", "fed": 1000, "on": 1000}], 180000), 140 + 50.5 * 1.56, 0.01)
# 6. Donation of $1,000 at 75,000: 14% x 200 + 29% x 800 + 5.05% x 200 + 11.16% x 800.
check("donation $1,000 at 75,000", saving([{"kind": "donation", "amount": 1000}], 75000), 28 + 232 + 10.1 + 89.28, 0.01)

# 7. Whole-return totals against TaxTips.ca's 2026 employment income comparison (single person, Ontario),
#    https://www.taxtips.ca/taxrates/taxcomparison/2026-tax-comparison-employment-income.htm (read December 9, 2026).
#    Their totals include CPP, EI, the Canada employment amount and the CPP/EI credits, and are net of the
#    Canada Workers Benefit, so add those here. Columns are tested under the headings as published.
def taxtips_total(inc):
    base = min(inc, 74600) - 3500
    cpp, cpp_base = base * 0.0595, base * 0.0495
    cpp2 = max(0, min(inc, 85000) - 74600) * 0.04
    ei = min(inc, 68900) * 0.0163
    t = tax(inc, deduction=(cpp - cpp_base) + cpp2, fed_amt=1501 + cpp_base + ei, on_amt=cpp_base + ei)
    return t["total"] + cpp + cpp2 + ei
check("TaxTips total, $20,000 employee, less the $1,665 workers benefit", taxtips_total(20000) - 1665, -254, 1.0)
check("TaxTips total, $80,000 employee", taxtips_total(80000), 19697, 1.0)
# The other two published columns do NOT match under their printed headings. Not counted as passes.
for head, pub, guess, rate in ((150000, 54656, 170000, 32.4), (600000, 282058, 603000, 46.9)):
    net = lambda y: y - (min(y, 74600) - 3500) * 0.01 - max(0, min(y, 85000) - 74600) * 0.04
    print(f"note TaxTips column headed ${head:,}: published {pub:,}, this model {taxtips_total(head):,.0f} (differs by {taxtips_total(head) - pub:,.0f}). "
          f"Unconfirmed reading: the column is ${guess:,}, where this model gives {taxtips_total(guess):,.0f}; their average-rate row says {rate}% of net income, "
          f"which is {pub / net(guess) * 100:.1f}% at ${guess:,} and {pub / net(head) * 100:.1f}% at ${head:,}.")

# 8. Deductions that lower taxable income but not net income, and income priced on top of the level.
#    Expected figures are the ones an outside auditor (another vendor's model) worked out by hand from the
#    CRA and Ontario formulas in December 2026, so they are an independent check on this code.
check("stock option deduction $10,000 at 40,000", saving([{"kind": "deduction_ti", "amount": 10000}], 40000), 1400 + 505 + 150, 0.01)
check("northern residents $8,000 at 40,000", saving([{"kind": "deduction_ti", "amount": 8000}], 40000), 1120 + 404 + 150, 0.5)
check("other payments $10,000 on top of 40,000", saving([{"kind": "deduction_ti", "amount": 10000, "on_top": True}], 40000), 2055, 0.01)
check("adult basic education $4,000 on top of 40,000", saving([{"kind": "deduction_ti", "amount": 4000, "on_top": True}], 40000), 560 + 202, 0.01)
check("capital gains deduction, $500,000 gain at 40,000", saving([{"kind": "gain_deduction", "amount": 500000}], 40000), 105232, 1.0)
check("capital loss carryback, $10,000 gain at 40,000", saving([{"kind": "gain_deduction", "amount": 10000}], 40000), 952.5, 0.01)
check("untaxed half of a $20,000 gain at 40,000", saving([{"kind": "exempt_income", "amount": 10000, "above": 10000}], 40000), 2251, 1.0)
check("reserve on a $50,000 gain at 40,000", saving([{"kind": "exempt_gain", "amount": 40000, "above": 5000}], 40000), 5086.47, 0.01)
check("self-employed CPP deduction, no LIFT, at 40,000", saving([{"kind": "deduction", "amount": 2536.75}], 40000, None, False), 355.15 + 128.11 + 62.21, 0.02)
check("$1,000 of interest moved from 75,000 to 40,000, no LIFT", saving([{"kind": "shift_income", "amount": 1000, "to_income": 40000, "on_top": True}], 75000, None, False), 296.5 - 190.5, 0.01)
check("$2,000 employer match vs cash at 40,000", saving([{"kind": "exempt_income", "amount": 2000}], 40000), 481, 1.0)

# 9. Households: couples, children and part-year residents. Expected figures are the outside auditor's second-round
#    hand calculations (December 2026), so they are an independent check on household().
def hh(before, after, couple=False): return [{"kind": "household", "before": before, "after": after, "couple": couple}]
check("pension splitting $10,000 to a spouse with $10,000, at 75,000", saving(hh([{"other": "level", "claims_spouse": True}, {"other": 10000}],
      [{"other": "level", "deduction": 10000, "claims_spouse": True}, {"other": 20000}], True), 75000), 2510 - 903.28 - 107.67, 0.5)
check("CPP sharing $5,000, at 75,000", saving(hh([{"other": "level", "claims_spouse": True}, {"other": 10000}],
      [{"other": {"level": 1, "plus": -5000}, "claims_spouse": True}, {"other": 15000}], True), 75000), 825, 1.0)
for lv, want in ((40000, 1149), (75000, 2494), (120000, 3305), (180000, 5217), (300000, 7156)):
    check(f"salary of $20,000 to a spouse, at {lv:,}", saving(hh([{"other": "level", "claims_spouse": True}, {}],
          [{"other": {"level": 1, "plus": -20000}, "claims_spouse": True}, {"employment": 20000}], True), lv), want, 1.0)
check("spousal loan, $6,000 shifted, 75,000 and 30,000", saving(hh([{"employment": "level", "other": 12000}, {"employment": 30000}],
      [{"employment": "level", "other": 6000}, {"employment": 30000, "other": 6000}], True), 75000), 6000 * (0.2965 - 0.1905), 0.5)
check("loan to an adult child, at 180,000", saving(hh([{"employment": "level", "other": 6000}, {"employment": 20000}],
      [{"employment": "level", "other": 3000}, {"employment": 20000, "other": 3000}]), 180000), 848, 1.0)
check("RRSP withdrawal in a $15,000 year vs 75,000", saving(hh([{"employment": "level", "other": 20000}, {"employment": 15000}],
      [{"employment": "level"}, {"employment": 15000, "other": 20000}]), 75000), 2556, 1.0)
check("newcomer, $30,000 gain not taxed, at 40,000", saving(hh([{"employment": "level", "gain": 30000, "resident": False}],
      [{"employment": "level", "resident": False}]), 40000), 3053, 1.0)
check("child care $8,000, parent with one child, at 40,000", saving(hh([{"employment": "level", "dependants": 1}],
      [{"employment": "level", "dependants": 1, "deduction": 8000}]), 40000), 1790, 1.0)
check("eligible dependant, single parent, at 40,000", saving(hh([{"employment": "level", "dependants": 1}],
      [{"employment": "level", "dependants": 1, "eligible_dependant": 0}]), 40000), 2823, 1.0)
check("caregiver amount with the impaired dependant's reduction, at 40,000", saving(hh([{"employment": "level", "dependants": 1}],
      [{"employment": "level", "dependants": 1, "credit_fed": 8773, "credit_on": 6122}]), 40000), 1748, 1.0)
check("shares given in kind vs sold then given, at 40,000", saving(hh([{"employment": "level", "gain": 6000, "donation": 10000}],
      [{"employment": "level", "donation": 10000}]), 40000), 420, 1.0)
check("shares given in kind vs sold then given, at 120,000", saving(hh([{"employment": "level", "gain": 6000, "donation": 10000}],
      [{"employment": "level", "donation": 10000}]), 120000), 1234, 1.0)
check("the default person is unchanged by the household code, at 40,000", tax(40000)["total"], 4610.78, 0.01)

# 10. What the next dollar really costs the site's default employee, LIFT and health premium included, on both sides
#     of each threshold. Expected rates are worked by hand from the 2026 rules: federal 14%; Ontario basic tax 5.05%;
#     LIFT $875 until it is used up, then cut by 5% of net income over $32,500; premium flat at $300 from $25,000 to
#     $36,000, then 6% of the excess. At $30,000 LIFT ($875) still covers all Ontario basic tax ($859.06), so only
#     federal tax is paid on the next dollar.
for lo, want, why in ((30000, 0.14, "LIFT covers all Ontario tax"), (31000, 0.1905, "LIFT used up, before its phase-out"),
                      (32400, 0.1905, "just below the LIFT phase-out"), (32600, 0.2405, "just above the LIFT phase-out"),
                      (35900, 0.2405, "just below the premium step"), (36100, 0.3005, "just above the premium step")):
    check(f"next dollar for the default employee at {lo:,} ({why})", (tax(lo + 1)["total"] - tax(lo)["total"]), want, 0.0001)

# 11. Earlier-year refunds, prorated personal amounts and the OAS repayment.
check("capital loss carryback to 2025, $10,000 gain at 40,000 (14.5% + 5.05%)", saving([{"kind": "gain_deduction", "amount": 10000}], 40000, None, True, 2025), 977.50, 0.01)
nc = [{"employment": 40000, "resident": False, "days_resident": 184}]
check("newcomer from July 1, prorated personal amounts, tax after at 40,000", household(nc, 40000, 0)[0]["total"], 6578, 1.0)
oas = {"other": {"level": 1, "plus": -9150}, "oas": 9150}
r = household([oas], 120000, 2)[0]
check("OAS repaid at 120,000 of line 23400 income, $9,150 of OAS", r["oas_repayment"], 0.15 * (120000 - 95323), 0.01)

# Alternative minimum tax on a $1,275,000 gain the lifetime exemption covers, single, $40,000 of job income, worked by hand:
#   adjusted taxable income 40,000 + 30% x 1,275,000 = 422,500; less 181,440 = 241,060 x 20.5% = 49,417.30
#   less half of 14% x 14,829 (basic amount at net income 677,500) = 1,038.03 -> minimum 48,379.27
#   regular federal 14% x 40,000 - 2,076.06 = 3,523.94 -> federal extra 44,855.33
#   Ontario 24.63% = 11,047.87, plus surtax on Ontario tax raised from 1,364.06 to 12,411.93 = 3,106.51 -> total 59,009.71
check("alternative minimum tax, $1,275,000 exempt gain at 40,000", amt_extra(40000, 1275000)["total"], 59009.71, 0.05)
check("alternative minimum tax, $500,000 exempt gain at 40,000 adds nothing", amt_extra(40000, 500000)["total"], 0, 0.01)

# 12. The published scenarios themselves: each figure is worked from the shipped entry record, compared with a figure
#     worked by hand outside this code, and with the number in site/breaks.json and on the entry's page.
entries = {}
for f in os.listdir(os.path.join(ROOT, "data", "entries")):
    for e in json.load(open(os.path.join(ROOT, "data", "entries", f))): entries[e["slug"]] = e
shipped = {e["slug"]: e for e in json.load(open(os.path.join(ROOT, "site", "breaks.json")))["entries"]}
# (slug, income index, hand figure, where the hand figure comes from)
HAND = [("child-care-expenses", 0, 1143, "single parent with eligible dependant at $40,000: tax about $1,443 before, $300 after (outside audit)"),
        ("capital-loss-carryback", 0, 978, "$5,000 taxable gain at 2025 rates, 14.5% + 5.05% (outside audit, $977.50)"),
        ("oas-clawback", 2, 4561, "$1,500 less OAS repaid plus $3,061 less income tax at $120,000"),
        ("newcomer-first-year", 0, 9631 - 6578, "prorated personal amounts: tax $9,631 with the gain, $6,578 without (outside audit)")]
for slug, i, want, why in HAND:
    v = entries[slug]["value"]
    got = saving(v["components"], LEVELS[i], i, v.get("lift", True), v.get("year"))
    check(f"{slug} from its entry record at {LEVELS[i]:,} vs hand figure: {why}", got, want, 1.0)
    check(f"  {slug}: site/breaks.json shows the same figure", shipped[slug]["worth"]["values"][i], round(got), 0)
    page = open(os.path.join(ROOT, "site", "breaks", slug + ".html")).read()
    cell = re.search(r'<td class="v" data-l="\$' + f"{LEVELS[i]:,}" + r'">\$([0-9,]+)</td>', page)
    check(f"  {slug}: the entry page shows the same figure", float(cell.group(1).replace(",", "")) if cell else -1, round(got), 0)

print("\nALL OK" if not fails else f"\n{fails} FAILED")
sys.exit(1 if fails else 0)
