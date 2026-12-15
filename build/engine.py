"""Federal + Ontario personal income tax, tax year 2026.

One pure function, tax(), and one helper, saving(), that values a tax break
at a given income. Every parameter below comes from sources/federal-parameters.md
and sources/ontario-rates.json (government pages, fetched 2026-12-08).

The model person: single, Ontario resident all year, no dependants, all income
is employment income, claims only the basic personal amount. It counts federal
tax, Ontario tax, Ontario surtax, the Ontario Health Premium and the Ontario
low-income (LIFT) credit. It does not count CPP, EI, the Canada employment
amount, the top-up tax credit, or any cash benefit unless a component says so.
"""

LEVELS = [40000, 75000, 120000, 180000, 300000]

FED_BRACKETS = [(0, 0.14), (58523, 0.205), (117045, 0.26), (181440, 0.29), (258482, 0.33)]
FED_BPA_MAX, FED_BPA_MIN = 16452, 14829
FED_BPA_START, FED_BPA_END = 181440, 258482
FED_CREDIT_RATE = 0.14

ON_BRACKETS = [(0, 0.0505), (53891, 0.0915), (107785, 0.1116), (150000, 0.1216), (220000, 0.1316)]
ON_BPA = 12989
ON_CREDIT_RATE = 0.0505
ON_SURTAX = [(5818, 0.20), (7446, 0.36)]
ON_LIFT_MAX, ON_LIFT_RATE, ON_LIFT_START, ON_LIFT_PHASE = 875, 0.0505, 32500, 0.05
ON_TAX_REDUCTION_BASIC = 300
ON_TAX_REDUCTION_DEPENDANT = 554          # each dependent child 18 or under, and each dependant with an impairment
ON_LIFT_FAMILY_START = 65000              # family test on the low-income workers credit
ON_SPOUSE_MAX, ON_SPOUSE_START = 11029, 1103
OAS_THRESHOLD, OAS_RATE = 95323, 0.15     # OAS recovery tax on 2026 net income (line 23400) above the threshold   # Ontario spouse and eligible dependant amount: falls to zero at 12,132 of their net income

DON_FED = (0.14, 0.29, 0.33)      # first $200, above $200, share of gift matched to income over the top bracket
DON_ON = (0.0505, 0.1116)
MED_FED_FLOOR, MED_ON_FLOOR = 2890, 2940

# Earlier years, for a carryback refund that lands on an earlier return. Only what differs from 2026.
# 2025 federal: CRA last-year rates page (14.5% for 2025, footnote: 15% to 14% on July 1, 2025) and the CRA indexation
# table (basic personal amount $14,538 + $1,591 enhanced = $16,129). 2025 Ontario: CRA last-year rates page (brackets),
# Ontario 2025 Fall Economic Statement provisions (basic personal credit $12,747, tax reduction $294 and $544, LIFT),
# CRA T4127 payroll formulas effective January 1, 2025 (surtax over $5,710 and $7,307).
YEARS = {
 2025: dict(FED_BRACKETS=[(0, 0.145), (57375, 0.205), (114750, 0.26), (177882, 0.29), (253414, 0.33)],
            FED_BPA_MAX=16129, FED_BPA_MIN=14538, FED_BPA_START=177882, FED_BPA_END=253414, FED_CREDIT_RATE=0.145,
            ON_BRACKETS=[(0, 0.0505), (52886, 0.0915), (105775, 0.1116), (150000, 0.1216), (220000, 0.1316)],
            ON_BPA=12747, ON_SURTAX=[(5710, 0.20), (7307, 0.36)], ON_TAX_REDUCTION_BASIC=294, ON_TAX_REDUCTION_DEPENDANT=544,
            DON_FED=(0.145, 0.29, 0.33)),
}


class year:
    """with year(2025): ... prices everything inside at that year's rates; year(None) or year(2026) changes nothing."""
    def __init__(self, y): self.y, self.saved = y, {}
    def __enter__(self):
        for k, v in YEARS.get(self.y, {}).items():
            self.saved[k] = globals()[k]; globals()[k] = v
    def __exit__(self, *a):
        globals().update(self.saved)


def _bracket_tax(x, brackets):
    t = 0.0
    for i, (lo, rate) in enumerate(brackets):
        hi = brackets[i + 1][0] if i + 1 < len(brackets) else float("inf")
        if x > lo:
            t += (min(x, hi) - lo) * rate
    return t


def fed_bpa(net):
    if net <= FED_BPA_START:
        return FED_BPA_MAX
    if net >= FED_BPA_END:
        return FED_BPA_MIN
    return FED_BPA_MAX - (FED_BPA_MAX - FED_BPA_MIN) * (net - FED_BPA_START) / (FED_BPA_END - FED_BPA_START)


def health_premium(ti):
    if ti <= 20000:
        return 0.0
    if ti <= 36000:
        return min(300, 0.06 * (ti - 20000))
    if ti <= 48000:
        return min(450, 300 + 0.06 * (ti - 36000))
    if ti <= 72000:
        return min(600, 450 + 0.25 * (ti - 48000))
    if ti <= 200000:
        return min(750, 600 + 0.25 * (ti - 72000))
    return min(900, 750 + 0.25 * (ti - 200000))


def tax(income, deduction=0.0, fed_amt=0.0, on_amt=0.0, fed_dollars=0.0, on_dollars=0.0,
        donation=0.0, medical=0.0, extras=True, ti_deduction=0.0, lift_on=True,
        employment=None, family_net=None, dependants=0, resident=True, bpa_share=1.0):
    """Total federal + Ontario tax on `income` of employment income.

    deduction    comes off income before tax
    fed_amt      extra amount that earns the 14% federal non-refundable credit
    on_amt       extra amount that earns the 5.05% Ontario non-refundable credit
    fed_dollars  dollars taken straight off federal tax (non-refundable)
    on_dollars   dollars taken straight off Ontario tax after surtax (non-refundable)
    donation     charitable gifts claimed
    medical      eligible medical expenses paid
    extras       include Ontario Health Premium and the LIFT credit
    employment   the part of `income` that is employment income (default: all of it); LIFT is 5.05% of this
    family_net   net income of the person and their partner together, for LIFT's family test (default: own net income)
    dependants   dependent children 18 or under plus dependants with an impairment, for Ontario's tax reduction
    resident     False for someone who was not resident in Canada at the start of the year: no LIFT
    bpa_share    share of the basic personal amounts allowed: days resident / days in the year for a newcomer whose
                 Canadian-source income before arriving was under 90% of their world income for that part of the year
    """
    net = max(0.0, income - deduction)
    # deductions on lines 24400 to 25600 come off taxable income only: net income, and every test that reads it, is unchanged
    ti = max(0.0, net - ti_deduction)

    fed_credits = FED_CREDIT_RATE * (fed_bpa(net) * bpa_share + fed_amt)
    on_credits = ON_CREDIT_RATE * (ON_BPA * bpa_share + on_amt)

    if medical > 0:
        fed_credits += FED_CREDIT_RATE * max(0.0, medical - min(MED_FED_FLOOR, 0.03 * net))
        on_credits += ON_CREDIT_RATE * max(0.0, medical - min(MED_ON_FLOOR, 0.03 * net))

    if donation > 0:
        first = min(donation, 200.0)
        rest = donation - first
        top = min(rest, max(0.0, ti - FED_BRACKETS[-1][0]))
        fed_credits += DON_FED[0] * first + DON_FED[2] * top + DON_FED[1] * (rest - top)
        on_credits += DON_ON[0] * first + DON_ON[1] * rest

    fed = max(0.0, _bracket_tax(ti, FED_BRACKETS) - fed_credits - fed_dollars)

    on_basic = max(0.0, _bracket_tax(ti, ON_BRACKETS) - on_credits)
    surtax = sum(max(0.0, on_basic - thr) * rate for thr, rate in ON_SURTAX)
    on = on_basic + surtax
    # Ontario tax reduction: twice the personal amounts (basic, plus one for each dependant) less the tax
    on = max(0.0, on - max(0.0, 2 * (ON_TAX_REDUCTION_BASIC + ON_TAX_REDUCTION_DEPENDANT * dependants) - on))
    on = max(0.0, on - on_dollars)

    lift = 0.0
    ohp = 0.0
    if extras:
        emp = income if employment is None else employment
        fam = net if family_net is None else family_net
        if lift_on and resident:
            lift = max(0.0, min(ON_LIFT_MAX, ON_LIFT_RATE * emp) - ON_LIFT_PHASE * max(0.0, net - ON_LIFT_START, fam - ON_LIFT_FAMILY_START))
            lift = min(lift, on)
        ohp = health_premium(ti)

    return {"federal": fed, "ontario": on - lift, "health_premium": ohp, "lift": lift,
            "total": fed + on - lift + ohp}


def _amount(spec, income, idx):
    """A component amount: a number, {"pct_income": p, "cap": c}, or {"by_income": [five values]}."""
    if isinstance(spec, (int, float)):
        return float(spec)
    if spec == "level":
        return float(income)
    if "level" in spec:                      # {"level": 1, "plus": -10000}: the income level, scaled and shifted
        return float(spec["level"] * income + spec.get("plus", 0))
    if "by_income" in spec:
        return float(spec["by_income"][idx])
    if "pct_income" in spec:
        v = spec["pct_income"] * income
        if "cap" in spec:
            v = min(v, spec["cap"])
        if "floor" in spec:
            v = max(v, spec["floor"])
        return float(v)
    raise ValueError(f"bad amount {spec!r}")


PERSON_KEYS = {"label", "employment", "other", "gain", "deduction", "ti_deduction", "credit_fed", "credit_on", "tax_credit_fed",
               "tax_credit_on", "donation", "medical", "claims_spouse", "eligible_dependant", "dependants", "resident", "days_resident", "oas"}


def _oas_repayment(p, line_23400, income, idx):
    """OAS recovery tax: 15% of line 23400 net income over the threshold, up to the OAS received."""
    return min(_amount(p.get("oas", 0), income, idx), OAS_RATE * max(0.0, line_23400 - OAS_THRESHOLD))


def _person_net(p, income, idx):
    A = lambda k: _amount(p.get(k, 0), income, idx)
    n234 = max(0.0, A("employment") + A("other") + A("oas") + A("gain") / 2 - A("deduction"))
    return n234 - _oas_repayment(p, n234, income, idx)   # line 23600: the repayment is deducted on line 23500


def household(people, income, idx, couple=False):
    """Tax of each person in a household, on their own return, with the credits that depend on the others.

    Each person: employment, other (pension, interest, RRSP withdrawals, business income), gain (a full capital gain),
    deduction, ti_deduction, credit_fed / credit_on (amounts), tax_credit_fed / tax_credit_on (dollars), donation, medical,
    claims_spouse (true: claims the spouse amount for the other person), eligible_dependant (the dependant's net income:
    claims the eligible dependant amount), dependants (children 18 or under and impaired dependants, for Ontario's tax
    reduction; in a couple put them on the higher earner), resident (false: not resident in Canada on January 1, so no LIFT),
    days_resident (a newcomer's days resident in the year: the basic personal amounts are prorated to that share of 365).
    couple=True links two people: each one's spouse amount reads the other's net income, and LIFT uses family net income.
    """
    for p in people:
        bad = set(p) - PERSON_KEYS
        if bad: raise ValueError(f"unknown person keys {sorted(bad)}")
    nets = [_person_net(p, income, idx) for p in people]
    fam = sum(nets) if couple else None
    out = []
    for i, p in enumerate(people):
        A = lambda k: _amount(p.get(k, 0), income, idx)
        gross = A("employment") + A("other") + A("oas") + A("gain") / 2
        repay = _oas_repayment(p, max(0.0, gross - A("deduction")), income, idx)
        fed_amt, on_amt = A("credit_fed"), A("credit_on")
        dep_net = None
        if p.get("claims_spouse"):
            if not couple or len(people) != 2: raise ValueError("claims_spouse needs a couple of two")
            dep_net = nets[1 - i]
        elif "eligible_dependant" in p:
            dep_net = A("eligible_dependant")
        if dep_net is not None:
            fed_amt += max(0.0, fed_bpa(nets[i]) - dep_net)
            on_amt += max(0.0, min(ON_SPOUSE_MAX, ON_SPOUSE_MAX + ON_SPOUSE_START - dep_net))
        r = tax(gross, deduction=A("deduction") + repay, ti_deduction=A("ti_deduction"), fed_amt=fed_amt, on_amt=on_amt,
                       fed_dollars=A("tax_credit_fed"), on_dollars=A("tax_credit_on"), donation=A("donation"), medical=A("medical"),
                       employment=A("employment"), family_net=fam, dependants=int(A("dependants")),
                       resident=p.get("resident", True), bpa_share=p.get("days_resident", 365) / 365)
        r["oas_repayment"] = repay; r["total"] += repay
        out.append(r)
    return out


def _household_delta(c, income, idx):
    b = household(c["before"], income, idx, c.get("couple", False))
    a = household(c["after"], income, idx, c.get("couple", False))
    S = lambda rows, k: sum(r[k] for r in rows)
    return {"tax_before": S(b, "total"), "tax_after": S(a, "total"), "federal": S(b, "federal") - S(a, "federal"),
            "ontario": S(b, "ontario") - S(a, "ontario"), "health_premium": S(b, "health_premium") - S(a, "health_premium"),
            "oas_repayment": S(b, "oas_repayment") - S(a, "oas_repayment"),
            "people": [{"label": p.get("label", f"Person {i + 1}"), "before": b[i]["total"] if i < len(b) else 0.0, "after": a[i]["total"]}
                       for i, p in enumerate(c["after"])]}


def _parts(components, income, idx, lift=True):
    kw = dict(deduction=0.0, fed_amt=0.0, on_amt=0.0, fed_dollars=0.0, on_dollars=0.0, donation=0.0, medical=0.0, ti_deduction=0.0, lift_on=lift)
    T = lambda x, **k: tax(x, lift_on=lift, **k)["total"]
    extra = 0.0
    for c in components:
        k = c["kind"]
        if k == "household":
            continue   # priced on its own in saving() and breakdown()
        elif k == "deduction":
            kw["deduction"] += _amount(c["amount"], income, idx)
        elif k == "deduction_ti":
            x = _amount(c["amount"], income, idx)
            if c.get("on_top"):   # the deducted amount is income received on top of the level
                extra += T(income + x) - T(income + x, ti_deduction=x)
            else:
                kw["ti_deduction"] += x
        elif k == "gain_deduction":
            g = _amount(c["amount"], income, idx)
            extra += T(income + g / 2) - T(income + g / 2, ti_deduction=g / 2)
        elif k == "credit":
            kw["fed_amt"] += _amount(c.get("fed", 0), income, idx)
            kw["on_amt"] += _amount(c.get("on", 0), income, idx)
        elif k == "tax_credit":
            kw["fed_dollars"] += _amount(c.get("fed", 0), income, idx)
            kw["on_dollars"] += _amount(c.get("on", 0), income, idx)
        elif k == "donation":
            kw["donation"] += _amount(c["amount"], income, idx)
        elif k == "medical":
            kw["medical"] += _amount(c["amount"], income, idx)
        elif k == "refundable":
            v = _amount(c["amount"], income, idx)
            for s in c.get("slopes", []):
                top = s.get("to", float("inf"))
                v -= s["rate"] * max(0.0, min(income, top) - s["above"])
            extra += max(0.0, v)
        elif k == "fixed":
            extra += _amount(c["amount"], income, idx)
        elif k == "exempt_income":
            x = _amount(c["amount"], income, idx)
            a0 = income + c.get("above", 0)   # "above": other income already stacked on the level in both cases
            extra += T(a0 + x) - T(a0)
        elif k == "exempt_gain":
            g = _amount(c["amount"], income, idx)
            a0 = income + c.get("above", 0)
            extra += T(a0 + g / 2) - T(a0)
        elif k == "shift_income":
            x = _amount(c["amount"], income, idx)
            y = _amount(c["to_income"], income, idx)
            mine = (T(income + x) - T(income)) if c.get("on_top") else (T(income) - T(income - x))
            extra += mine - (T(y + x) - T(y))
        else:
            raise ValueError(f"unknown component kind {k!r}")
    return kw, extra


def saving(components, income, idx=None, lift=True, yr=None):
    if yr is not None:
        with year(yr): return saving(components, income, idx, lift)
    """Dollars saved in one year by a set of value components at `income`.

    Component kinds:
      deduction      {"amount": A}
      credit         {"fed": A, "on": A}        amounts that earn the 14% / 5.05% credits
      tax_credit     {"fed": $, "on": $}        dollars straight off tax, non-refundable
      donation       {"amount": A}
      medical        {"amount": A}
      refundable     {"amount": $, "slopes": [{"above": X, "rate": r}, ...]}   cash, shrinks as income rises
      fixed          {"amount": $}              same dollars at every income
      exempt_income  {"amount": X}              income you would otherwise be taxed on
      exempt_gain    {"amount": G}              capital gain you would otherwise be taxed on (half is taxable)
      shift_income   {"amount": X, "to_income": Y}   income moved to a person whose income is Y
                     add "on_top": true when X is new income earned on top of `income` (a gain, investment return)
      "above": A     on exempt_income / exempt_gain: A of other income sits on top of the level in both cases
      "on_top": true on deduction_ti: the deducted amount is received on top of the level
      deduction_ti   {"amount": A}              a deduction on lines 24400 to 25600: lowers taxable income, not net income
      gain_deduction {"amount": G}              a capital gain that is reported, then removed by a line 25400 deduction
      household      {"before": [person, ...], "after": [person, ...], "couple": bool}   see household()
    """
    if idx is None:
        idx = LEVELS.index(income) if income in LEVELS else 0
    kw, extra = _parts(components, income, idx, lift)
    base = tax(income, lift_on=lift)["total"]
    hh = sum(d["tax_before"] - d["tax_after"] for d in (_household_delta(c, income, idx) for c in components if c["kind"] == "household"))
    return base - tax(income, **kw)["total"] + extra + hh


def breakdown(components, income, idx=None, lift=True, yr=None):
    """The same saving, split into where it comes from, so a page can show its working."""
    if yr is not None:
        with year(yr): return breakdown(components, income, idx, lift)
    if idx is None:
        idx = LEVELS.index(income) if income in LEVELS else 0
    kw, extra = _parts(components, income, idx, lift)
    hs = [_household_delta(c, income, idx) for c in components if c["kind"] == "household"]
    if hs:   # the example names its own people: show their tax bills, not the default employee's
        h = hs[0]
        out = {"tax_before": h["tax_before"], "tax_after": h["tax_after"], "federal": h["federal"], "ontario": h["ontario"],
               "health_premium": h["health_premium"], "other": extra, "people": h["people"]}
        if h["oas_repayment"]: out["oas_repayment"] = h["oas_repayment"]
        return out
    if len(components) == 1 and (components[0]["kind"] == "gain_deduction" or (components[0]["kind"] == "deduction_ti" and components[0].get("on_top"))):
        # an amount reported on top of the income and then deducted on lines 24400 to 25600: two real bills, the same sum as _parts()
        c = components[0]
        add = _amount(c["amount"], income, idx) * (0.5 if c["kind"] == "gain_deduction" else 1)
        a, b = tax(income + add, lift_on=lift), tax(income + add, ti_deduction=add, lift_on=lift)
        return {"tax_before": a["total"], "tax_after": b["total"], "federal": a["federal"] - b["federal"], "ontario": a["ontario"] - b["ontario"],
                "health_premium": a["health_premium"] - b["health_premium"], "other": 0.0, "reported": True,
                "taxable_before": income + add, "taxable_after": income}
    if components and all(c["kind"] in ("exempt_income", "exempt_gain") for c in components):
        # tax if the amount were taxed on top of the income, against tax with it exempt: two real bills
        a0 = income + components[0].get("above", 0)
        add = sum(_amount(c["amount"], income, idx) * (0.5 if c["kind"] == "exempt_gain" else 1) for c in components)
        a, b = tax(a0 + add, lift_on=lift), tax(a0, lift_on=lift)
        return {"tax_before": a["total"], "tax_after": b["total"], "federal": a["federal"] - b["federal"], "ontario": a["ontario"] - b["ontario"],
                "health_premium": a["health_premium"] - b["health_premium"], "other": 0.0, "exempt": True, "taxable_before": a0 + add, "taxable_after": a0}
    a, b = tax(income, lift_on=lift), tax(income, **kw)
    return {"tax_before": a["total"], "tax_after": b["total"], "federal": a["federal"] - b["federal"],
            "ontario": a["ontario"] - b["ontario"], "health_premium": a["health_premium"] - b["health_premium"], "other": extra}


AMT_RATE = 0.205          # Income Tax Act s. 127.51, element A
AMT_LCGE_ADDBACK = 0.4    # T691 line 87: 40% of the line 25400 deduction is added back (so 30% of the gain counts)
AMT_CREDIT_SHARE = 0.5    # T691 line 98: half of the net non-refundable credits
AMT_ON_SHARE = 0.2463     # Worksheet ON428 line 72: Ontario basic additional tax is 24.63% of the federal excess


def amt_extra(employment, gain):
    """Alternative minimum tax in the year of a sale whose whole capital gain `gain` is covered by the lifetime capital
    gains exemption, for a single Ontario employee with `employment` income. Returns the federal and Ontario tax added
    on top of regular tax (Form T691 parts 1 and 5, Worksheet ON428 line 72), before any later carryover."""
    net = employment + gain / 2
    ti = employment
    reg = tax(net, ti_deduction=gain / 2, extras=False)
    ati = ti + gain / 2 - AMT_LCGE_ADDBACK * gain / 2
    credits = FED_CREDIT_RATE * fed_bpa(net)
    minimum = max(0.0, AMT_RATE * (ati - FED_BRACKETS[3][0]) - AMT_CREDIT_SHARE * credits)
    fed_extra = max(0.0, minimum - reg["federal"])
    on_basic = max(0.0, _bracket_tax(ti, ON_BRACKETS) - ON_CREDIT_RATE * ON_BPA)
    add = AMT_ON_SHARE * fed_extra
    sur = lambda b: sum(max(0.0, b - thr) * rate for thr, rate in ON_SURTAX)
    on_extra = add + sur(on_basic + add) - sur(on_basic)
    return {"federal": fed_extra, "ontario": on_extra, "total": fed_extra + on_extra,
            # the steps, so a page can show the working
            "taxable_income": ti, "adjusted_taxable_income": ati, "exemption": FED_BRACKETS[3][0],
            "gross_minimum": AMT_RATE * max(0.0, ati - FED_BRACKETS[3][0]), "credits_allowed": AMT_CREDIT_SHARE * credits,
            "minimum": minimum, "regular_federal": reg["federal"], "ontario_basic_additional": add, "ontario_surtax_added": on_extra - add}


def marginal(income, extras=False, step=1.0):
    return (tax(income + step, extras=extras)["total"] - tax(income, extras=extras)["total"]) / step


if __name__ == "__main__":
    for lv in LEVELS:
        t = tax(lv)
        print(f"{lv:>8,}  fed {t['federal']:>10,.2f}  ont {t['ontario']:>10,.2f}  ohp {t['health_premium']:>6,.0f}"
              f"  lift {t['lift']:>5,.0f}  total {t['total']:>10,.2f}  marginal {marginal(lv, extras=True)*100:5.2f}%")
