# Registered Disability Savings Plan grants and bonds

> An RDSP lets the government add up to $3,500 a year in grants and $1,000 in bonds to savings for someone who has the disability tax credit.

- Status: law
- Applies to: federal tax, tax year 2026
- Kind: registered plan
- For: disability, parent, low income
- Deadline: December 31, 2026 to open, contribute and apply for the 2026 grant and bond (act by 2026-12-31)
- Who does it: you
- Where to claim: Open an RDSP with a bank or other issuer. Withdrawals are reported on your return (T4A box 131, line 12500). Contributions are not deducted
- Law: [Income Tax Act, s. 146.4 (with the Canada Disability Savings Act)](https://laws-lois.justice.gc.ca/eng/acts/I-3.3/section-146.4.html)
- What it costs Ottawa: $150 million projected for 2026
- Needed for the figure: needs the disability tax credit
- KNOWN PROBLEM, NOT FIXED (K93, blocker): Nine benefit and grant examples say income_year 2026, but their own text says the five income columns are 2024 income (RDSP, RESP grant) or 2025 income (Trillium energy and property tax credit, Ontario child benefit, Canada disability benefit, senior homeowners grant, sales tax credit, northern energy credit, learning bond). An AI that trusts the field would test the wrong year's income. Suggested fix: Set income_year from the entry (2024 or 2025) and say which return sets the payment.
- KNOWN PROBLEM, NOT FIXED (K106, major): The prompt tells AI tools to flag status proposed but not the proposed 2027 changes stored on 20 entries that are law today, such as six Bill C-43 changes (workers benefit, RDSP, rental expenses, tradesperson tools, northern residents, volunteer firefighters). Suggested fix: Tell AI tools to mention the in_2027 proposed changes too.
- KNOWN PROBLEM, NOT FIXED (K114, minor): The quotes on the energy and property tax credit and the RDSP stop before the parts of the rule the figures use (the 10% and $73 step, and the rule that gives $1,000 at higher incomes). Suggested fix: Extend the quotes.

The Registered Disability Savings Plan is a long-term savings account for a person approved for the disability tax credit. The government matches contributions with a grant of up to $3,500 a year ($70,000 lifetime) and pays a bond of up to $1,000 a year ($20,000 lifetime) to lower-income families. Contributions are not deductible. Growth is tax-deferred. You can catch up on missed grants and bonds from the past 10 years.

## Who qualifies

A person approved for the DTC. Grants and bonds are paid up to December 31 of the year the beneficiary turns 49, and contributions are allowed until the year they turn 59. Family income from two years earlier sets the amounts.

## Key amounts

- Maximum grant per year: $3,500 [1]
- Lifetime grant limit: $70,000 [1]
- Maximum bond per year: $1,000 [1]
- Lifetime contribution limit: $200,000 [1]
- Bond starts to shrink at income of: $38,237 [2]
- Grant rate falls above family income of: $117,045 [2]
- Age from which the beneficiary's own income, plus a spouse's, sets the grant and bond: 19 [8]

## What it is worth

| Income | $40,000 | $75,000 | $120,000 | $180,000 | $300,000 |
|---|---:|---:|---:|---:|---:|
| The beneficiary is 30, has no spouse and is approved for the disability tax credit. Their own net income on their 2024 return, which sets the 2026 grant, was at this level. $1,500 goes into the plan in 2026, from them or a family member, and no unused grant from past years is claimed. The grant is paid into the plan, not to anyone. The bond, paid at lower incomes, is not counted | $3,500 | $3,500 | $1,000 | $1,000 | $1,000 |

What the figure is: a grant or bond paid into the plan, not to you. Example person: a 30-year-old beneficiary with no spouse, whose own 2024 net income was at this level.
At family income up to $117,045, $1,500 earns $3 for each of the first $500 and $2 for each of the next $1,000, or $3,500. Above it, $1 for each of the first $1,000, or $1,000. For a beneficiary 18 or under, the parents' combined income sets the grant instead. Catch-up grants from up to 10 past years can add more. The grant is taxed only when withdrawn.

Working: the figure comes straight from the rule in the example (its amount, rate and income test), not from a change in the person's tax bill. The rule used: The amount at each income is taken from the program's own table or formula, as the example describes.

## How to claim it

1. **Confirm DTC approval** The beneficiary must be approved for the disability tax credit.
2. **Open a plan with an issuer** A bank, investment firm or credit union that offers the plan can open it, and you can then apply for the grant and bond.
3. **Contribute by December 31** A $1,500 contribution can earn the maximum $3,500 grant at lower family income. You can contribute until the year the beneficiary turns 59.
4. **Catch up on past grants** A contribution can attract grant and bond entitlements from up to 10 past years, up to the yearly grant limit.

## What to have ready

- Social insurance number of the beneficiary
- Approved DTC certificate
- Notice of assessment for family income
- Legal representative documents, if the beneficiary cannot contract

## Watch out

- If you take money out and have received grants or bonds in the past 10 years, you may have to repay them. Talk to the issuer before you withdraw.
- Contributions are not tax deductible. Withdrawals of grants, bonds and growth are taxable income to the beneficiary.
- If you are a US citizen or green-card holder, or you may leave Canada, check the US and non-resident rules first. The US does not treat this account the way Canada does.
- Contributions above the amount that earns the full grant get no match. The extra cannot be withdrawn without repayment.
- Withdrawals must begin by December 31 of the year the beneficiary turns 60.

## What changes in 2027

The temporary rule that lets a qualifying family member open a plan ends after 2026 unless Bill C-43, which has not passed, makes it permanent. (proposed in a bill that has not passed)

## Related

- [disability-tax-credit](disability-tax-credit.md)
- [canada-disability-benefit](canada-disability-benefit.md)
- [tfsa](tfsa.md)

## Sources

[1] Employment and Social Development Canada: "The maximum yearly grant amount is $3,500, with a limit of $70,000 over your lifetime. ... The maximum yearly bond amount is $1,000 until you reach the limit of $20,000. ... you do not exceed the lifetime maximum of $200,000." https://www.canada.ca/en/employment-social-development/programs/disability/savings/how-much.html
[2] Employment and Social Development Canada: "| $38,237 | "Phase out income": the income level above which the annual amount of Canada Disability Savings bond payable begins to decrease. ... | $117,045 | "Second threshold": The income level that, when below or equal to, the matching grant will be 300% of the first $500 in contributions and 200% of the next $1,000 in contributions." https://www.canada.ca/en/employment-social-development/programs/disability/savings/issuers/bulletins/notice-2025-577.html
[3] Canada Revenue Agency: "Contributions to an RDSP are not tax deductible and can be made until the end of the year in which the beneficiary turns 59." https://www.canada.ca/en/revenue-agency/services/forms-publications/publications/rc4460/registered-disability-savings-plan.html
[4] Canada Revenue Agency: "The deadline for opening an RDSP, making contributions and applying for the matching grant and the income-tested bond for the 2026 contribution year is December 31, 2026." https://www.canada.ca/en/revenue-agency/services/tax/individuals/topics/rrsps-related-plans/important-dates-rrsp-rrif-rdsp.html
[5] Employment and Social Development Canada: "The last time you received a grant or bond in your account was more than 10 years ago" https://www.canada.ca/en/employment-social-development/programs/disability/savings/withdraw.html
[6] Department of Finance Canada: "a temporary measure is in place up to the end of 2026 to allow a qualifying family member of the individual to open an RDSP and" https://budget.canada.ca/2026/report-rapport/tm-mf-en.html
[7] Parliament of Canada: "(g) making the Registered Disability Savings Plan qualifying family member provision permanent;" https://www.parl.ca/DocumentViewer/en/45-1/bill/C-43/first-reading
[8] Employment and Social Development Canada: "Starting the year the beneficiary turns 19, and every year after that, their grant and bond amounts are calculated using their own income plus their spouse's income (if applicable)." https://www.canada.ca/en/employment-social-development/programs/disability/savings/how-much.html

General information, not tax advice. No tax professional has reviewed this yet. Amounts are in Canadian dollars. Checked against the cited pages on December 9, 2026. A quote with "..." or "|" joins pieces that are not side by side on the page.
