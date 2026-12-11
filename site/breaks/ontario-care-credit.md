# Ontario child care (CARE) tax credit

> A refundable Ontario credit worth up to 75% of your child care deduction, falling to 1% at $150,000 of family income and zero above that.

- Status: law
- Applies to: ontario tax, tax year 2026
- Kind: refundable credit
- For: parent, low income
- Deadline: Claim on your 2026 return, due April 30, 2027 (June 15, 2027 if you or your spouse is self-employed, but any balance is still due April 30) (claimed on the return due 2027-04-30)
- Who does it: you
- Where to claim: Form ON479 line 2 (box 63050) with Schedule ON479-A, on the 2025 form. Ontario: ON479 line 63050
- Law: [Taxation Act, 2007 (Ontario), s. 103.0.2](https://www.ontario.ca/laws/statute/07t11)
- KNOWN PROBLEM, NOT FIXED (K70, major): The prompt says never add figures from different entries. The child-care note says the deduction and the CARE credit add because they come from the same fees. CARE's worth ($4,720 at $40,000, $3,280 at $75,000) is also the 2025 form's rates, assumed unchanged for 2026, with no machine-readable flag. A parent is either under-told by thousands or quoted an assumed table as law. Suggested fix: Add the same-fees exception to the prompt, and set a field such as rates_assumed_from: 2025 so the worth array is not recited as enacted 2026 law.

Ontario's CARE credit pays you back a share of the child care expenses you deduct federally. The share is 75% at family income up to $20,000 and drops in steps to 0% above $150,000. That means up to $6,000 for a child under 7, $3,750 for a child aged 7 to 16 and $8,250 for a child with a severe disability. It is refundable, so you get it even if you owe no tax. You must be able to claim the child care expenses deduction.

## Who qualifies

Ontario residents on the last day of the year who can claim the child care expenses deduction and have family income of $150,000 or less. Family income counts you and the other partner who is a supporting person of the child.

## Key amounts

- Top credit rate (family income up to $20,000): 75% [1]
- Maximum per child under 7: $6,000 [2]
- Maximum per child aged 7 to 16: $3,750 [2]
- Maximum per child with a severe disability: $8,250 [2]
- Credit ends at family income above: $150,000 [3]
- Rate for family income over $37,500, up to $40,000: 59% [8]
- Rate for family income over $74,400, up to $78,000: 41% [9]
- Rate for family income over $117,600, up to $121,200: 17% [10]

## What it is worth

| Income | $40,000 | $75,000 | $120,000 | $180,000 | $300,000 |
|---|---:|---:|---:|---:|---:|
| A single parent with one child under 7 claims $8,000 of child care, with this income (CARE credit only) | $4,720 | $3,280 | $1,360 | $0 | $0 |
| One child who qualifies for the disability tax credit, with $11,000 of child care | $6,490 | $4,510 | $1,870 | $0 | $0 |

What the figure is: a refundable credit, paid even if you owe no tax. Example person: a single parent.
Each figure is the rate from the CRA's CARE table for that family income, times the fees. At $40,000 the rate is 59% (over $37,500, up to $40,000): 59% of $8,000 is $4,720. At $75,000 it is 41% (over $74,400, up to $78,000): $3,280. At $120,000 it is 17% (over $117,600, up to $121,200): $1,360. Above $150,000 there is no credit. The rates come from the 2025 form, the latest published, and the site assumes the 2026 table is the same. The CARE credit is extra, on top of the child care deduction. Both come from the same $8,000 of fees, so the tax saved in the child care expenses entry and this credit add up for those fees.

Working: the figure comes straight from the rule in the example (its amount, rate and income test), not from a change in the person's tax bill. The rule used: The amount at each income is taken from the program's own table or formula, as the example describes.

## How to claim it

1. **Claim the child care expenses deduction** Complete Form T778 and enter the deduction on line 21400 first. The CARE credit is a share of that deduction.
2. **Work out family adjusted income** Add the adjusted income of you and any supporting person. Adjusted income is net income plus the child care deduction and social benefits repayments.
3. **Complete Schedule ON479-A** Find the rate for your family adjusted income in the table and multiply it by your child care deduction.
4. **Enter it on Form ON479** Put the result on line 63050 of Form ON479.

## What to have ready

- Your child care receipts
- Your Form T778 result
- Net income of the other partner or supporting person

## Watch out

- The rate drops as family income rises: 75% up to $20,000, 51% at $60,000, 1% at exactly $150,000 and 0% above $150,000.
- You must be eligible to claim the child care expenses deduction. Expenses that fail that test do not earn the credit.
- Keep your receipts for the expenses incurred during the year.
- Child care services provided by the child's parent or by a related person under 18 are not eligible.

## Related

- [child-care-expenses](child-care-expenses.md)
- [canada-child-benefit](canada-child-benefit.md)
- [ontario-child-benefit](ontario-child-benefit.md)

## Sources

[1] Ontario Ministry of Finance: "Eligible families can claim up to 75% of their eligible child care expenses, including services provided by child care centres, homes and camps." https://www.ontario.ca/page/ontario-child-care-tax-credit
[2] Ontario Ministry of Finance: "$6,000 per child under the age of seven ... $3,750 per child between the ages of seven and 16 ... $8,250 per child with a severe disability" https://www.ontario.ca/page/ontario-child-care-tax-credit
[3] Ontario Ministry of Finance: "be eligible to claim the Child Care Expense Deduction ... have a family income less than or equal to $150,000 ... be an Ontario resident at the end of the tax year" https://www.ontario.ca/page/ontario-child-care-tax-credit
[4] Canada Revenue Agency: "$0 $20,000 75% $60,000 $63,600 49% $106,800 $110,400 23%" https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5006-tca/5006-tca-25e.pdf
[5] Canada Revenue Agency: "$50,000 $55,000 53% $99,600 $103,200 27% $146,400 $150,000 1% $55,000 $60,000 51% $103,200 $106,800 25% $150,000 0%" https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5006-tca/5006-tca-25e.pdf
[6] Canada Revenue Agency: "Child care expenses deduction from line 21400 of the return + 63045 + 2" https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5006-tca/5006-tca-25e.pdf
[7] Ontario Ministry of Finance: "child care services provided by the eligible child's parent or a person under 18 years of age who is connected by a blood relationship (such as a sibling)" https://www.ontario.ca/page/ontario-child-care-tax-credit
[8] Canada Revenue Agency: "$37,500 $40,000 59% $88,800 $92,400 33% $135,600 $139,200 7%" https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5006-tca/5006-tca-25e.pdf
[9] Canada Revenue Agency: "$27,500 $30,000 67% $74,400 $78,000 41% $121,200 $124,800 15%" https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5006-tca/5006-tca-25e.pdf
[10] Canada Revenue Agency: "$25,000 $27,500 69% $70,800 $74,400 43% $117,600 $121,200 17%" https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5006-tca/5006-tca-25e.pdf

General information, not tax advice. No tax professional has reviewed this yet. Amounts are in Canadian dollars. Checked against the cited pages on December 9, 2026. A quote with "..." or "|" joins pieces that are not side by side on the page.
