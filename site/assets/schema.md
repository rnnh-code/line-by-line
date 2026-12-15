# Ontario Tax Breaks for AI: what the data fields mean

Tax year 2026, federal and Ontario. Amounts are in Canadian dollars. General information, not tax advice. No tax professional has reviewed it.

## Which file to read

| File | Size | Use it for |
|---|---|---|
| `breaks.md` | about <!--MDWORDS--> words | Reading every entry in short form. A chat assistant should start here. |
| `breaks/<slug>.md` | about 1,000 words each, up to 2,000 | One entry in full: steps, watch-outs, working, quoted sources. |
| `breaks-index.json` | under 500 KB | The short form as JSON, for programs, plus `who`, `in_2027`, the example's note and upper case, and `illustrative` text where there is no figure. |
| `breaks.json` | over 1 MB | Everything. Too large for most context windows. |

## Fields on every entry

- `slug`: the entry's id. `breaks/<slug>.md` and `breaks/<slug>.html` are its pages.
- `kind`: deduction, credit, refundable credit, benefit, exemption, registered plan, deferral, rebate, rate, or strategy. A `strategy` is a planning move that no form names.
- `status`: `law`, `proposed` (in a bill or budget that has not passed; do not treat as available) or `ended` (gone; listed so nobody claims it new). An `ended` entry whose `status_note` says unused amounts can still be carried forward, such as `education-textbook-amounts`, can still be claimed from that carryforward on a 2026 return: ask the user before saying it is gone.
- `status_note`: required when status is proposed or ended. On a `law` entry it flags a part that is still in a bill or changed during the year. Read it out to the user.
- `return_form`: the return or form the entry is claimed on: `T1 personal return`, `T1 personal return, with business income on Form T2125`, `T2 corporate return`, `Employer Health Tax annual return`, or null where the entry is not claimed on one of these (a separate rebate form, an application, a plan, or nothing to file): read `claim_where`. `claim_where` (index file) is the sentence on where to claim. `done_by_kind` names the kind of professional when `done_by` is `a professional`.
- `adds_with`: the slug of another entry whose figure adds to this one from the same money (the child care deduction and the Ontario CARE credit). Every other pair must not be added.
- `income_columns_shown`: on `oas-clawback` only, which of the five income columns the index shows the entry at: true where OAS is repaid. Elsewhere the move adds nothing beyond the RRSP deduction entry.
- `has_pending_note`: true when a `law` entry's `status_note` flags a part that is not law yet. `has_proposed_2027_change`: true when its `in_2027` change is proposed and not law, whether the entry itself is law or proposed. Mention that change to the user and say it is not law yet, even when the entry itself is law.
- `jurisdiction`: federal, ontario, or federal+ontario.
- `for`: who it fits. Values: everyone, employee, self-employed, business owner, investor, parent, senior, student, homeowner, home buyer, renter, low income, caregiver, disability, farmer, donor, landlord, newcomer. `self-employed` means an unincorporated business on the personal return. `business owner` covers both that and an owner of a corporation; the entry's `who` text says which.
- `summary`, `answer`, `who`: plain-language text. `who` is the eligibility rule.
- `amounts`: the key figures. Each has `label`, `value` and `source` (the number of the source that states it, counting from 1). A figure the site worked out itself has `derived: true` and a `calc`.
- `deadline`: `type` is year-end (act by December 31, 2026), rrsp (act by March 1, 2027), fixed-date (see `date`), filing (claimed on the 2026 return), rolling (any time) or none. Added by the build: `kind` (act, file, any time, automatic, depends, proposed, ended; `depends` means the date is set by a transaction or a company's year-end, so read `words`), `act_by` (the last day to do the thing) and `file_by` (the due date of the return it is claimed on). A move with no deadline can still carry `counts_for_2026_if_done_by`: do it by that day for it to land on the 2026 return. `words` is the sentence to show a person. `act_by` and `file_by` are null where no single date applies; never print a null as a date. `exceptions` (rare) lists people with an earlier date: each has `applies_to`, `act_by` and `why`. Example: `rrsp-deduction` has `act_by` 2027-03-01 and an exception of 2026-12-31 for anyone who turns 71 in 2026. A rolling entry can still carry `file_by` when a 2026 return must be filed to keep the benefit.
- `done_by`: you, your employer, automatic, or a professional. `done_by_kind` names the professional.
- `claim`: `where` (form and line), `t1_line` (five-digit federal line when there is one), `on_line` (Ontario form and line).
- `law`: `cite` and `url` of the statute or regulation.
- `steps`: what to do, in order. `steps[0]` is the first step.
- `watch_outs`: the ways it goes wrong. `watch_outs[0]` is the main one.
- `in_2027`: what changes next year. `status` is `law` (a passed statute fixes it), `announced` (the tax agency has published the figure under an indexing formula or rate rule already in law, so nothing more needs to pass) or `proposed` (not law). A `proposed` change has `stage`: `bill` (in a bill before Parliament that has not passed) or `budget` (only in a budget, a consultation or a government announcement, not yet in any bill).
- `sources`: `n` (counting from 1), `url`, `publisher`, `quote`. Each quote was matched to its page by script. A quote containing "..." or " | " joins pieces that were each found on the page but are not side by side there.
- `related`: slugs of related entries.
- `care` (planning moves that are law): the site's own label, `routine`, `needs care` or `get advice first`. `catch` is the main risk in one sentence.
- `narrow`: true for one-off events and breaks that fit very few people.
- `condition`: a short condition shown beside the figure on the site.
- `figure_not_additional`: true where the figure repeats or overlaps another entry's figure, for example two plans that share the same RRSP room, or one credit reached by two routes. Do not total it. The entry's own page and Markdown file carry the same warning. This flag is about overlap only. Whether a figure is a deferral, a grant or company tax is in `worth.nature`, and only `saved`, `paid`, `rebate` and `refund` figures are money a person keeps this year.
- `line_stats`: returns that used the entry's federal line, for the year given, counting every kind of claim on that line.

## The worked example: `value` and `worth`

`value` is the input. `worth` is the result. An entry with no fair single figure has `value.illustrative` (text) and `worth: null`.

`worth` holds:

- `incomes`: 40000, 75000, 120000, 180000, 300000.
- `values`: dollars at each income for `scenario`. `max_values` and `max_scenario` give an upper case where one exists.
- `person`: who the example is about. The default is a single Ontario employee who claims only the basic personal amount. A figure applies to a user only if the scenario and the person fit them.
- `nature`: what kind of money the figure is.
  - `saved`: tax reduced.
  - `deferred`: tax put off until money leaves a plan or a later year. Not a permanent saving.
  - `paid`: cash paid to the person, set by income. Not a cut in tax.
  - `rebate`: a rebate paid to the person or credited at purchase, such as a GST/HST or land transfer tax rebate. Not income-tested and not a cut in income tax.
  - `refund`: a refundable credit, paid even when no tax is owed.
  - `plan`: a grant or bond paid into a registered plan, not to the person.
  - `corporate`: tax inside a corporation. Personal tax still applies on payout. The income columns mean nothing for these.
  - `waived`: penalties and interest cancelled. The tax itself is still owed.
  - `payroll`: Employer Health Tax the employer does not pay. A payroll tax, separate from income tax; any eligible employer qualifies, incorporated or not.
- `working`: at each income, `tax_before`, `tax_after`, and the difference split into `federal`, `ontario` (with surtax and the low-income workers credit), `health_premium` and `other`. `other` is anything worked outside that subtraction: a benefit or grant computed from its own rule, or the tax on income that is moved to another person, added on top, or exempt. When `tax_before` equals `tax_after`, the whole figure is in `other`.
- `note`: limits of the example.
- `income_year`: the tax year of the income columns. 2026 unless `value.year` prices a refund on an earlier return at that year's rates, or the entry is a benefit or grant set by an earlier return (2024 for the RDSP grant and the RESP extra grant, 2025 for payments from July 2026 to June 2027 and the Ontario senior homeowners grant). Test the income for that year, not 2026.
- `amt_values`, `max_amt_values`: on the lifetime capital gains exemption entries only, the alternative minimum tax added in the year of the sale for the first and second example, one figure per income column. It is an estimate from Form T691 (30% of the exempt gain counted, the exemption at the start of the fourth federal bracket, 20.5%, half the basic credits) and Ontario's worksheet (24.63% of the federal amount plus surtax). It is not subtracted from `values`, and it can be claimed back only against regular tax over the next seven years.
- `max_nature_words`: present when the second row is a different kind of money from the first (for example tax saved plus a refundable credit).
- `rates_assumed_from`: present when the 2026 rates are not published and the figures use an earlier year's rates. Do not present those figures as enacted 2026 law.
- In `working`, `oas_repayment` (when present) is the drop in OAS recovery tax (line 42200). `tax_before` and `tax_after` include the OAS recovery tax. For every income, `federal` + `ontario` + `health_premium` + `oas_repayment` + `other` is the figure before it is rounded into `values`. Rounding is done once, from that sum: the sum is first taken to the cent, then rounded half up to the dollar, so $1,522.4979 becomes $1,522.50 and then $1,523. The pages round each line of the working the same way. Example: in the OAS clawback entry at $120,000, $1,742.50 federal + $1,318.66 Ontario + $1,500.00 less OAS repaid = $4,561.16, shown as $4,561.
- In `working`, `exempt: 1` marks an exempt amount. `tax_before` is then the tax if the amount were taxed on top of the income (`taxable_before`), and `tax_after` the tax with it exempt (`taxable_after`).
- `nature_words`: the `nature` value as a phrase to show a person.
- In `working`, an example with two people or two years also has `people`: for each one, `label`, and their tax `before` and `after` the example. `tax_before` and `tax_after` are then everyone's tax together.

Do not add `worth.values` across entries. Several entries price the same dollars.

`value.components` is the model behind the figure. Each component has a `kind`:

| kind | fields | meaning |
|---|---|---|
| `deduction` | `amount` | lowers net income and taxable income |
| `deduction_ti` | `amount`, optional `on_top` | a deduction on lines 24400 to 25600: lowers taxable income only. With `on_top`, the amount is also income received on top of the level |
| `gain_deduction` | `amount` (the full gain) | a capital gain that is reported, then removed by the capital gains deduction; net income still includes half of it |
| `credit` | `fed`, `on` | amounts that earn the non-refundable credit at the lowest federal rate (14%) and Ontario rate (5.05%) |
| `tax_credit` | `fed`, `on` | dollars taken straight off federal or Ontario tax, not refundable |
| `donation` | `amount` | charitable gifts, at the donation credit rates |
| `medical` | `amount` | medical expenses, less the 3% of income threshold |
| `refundable` | `amount`, optional `slopes` | a benefit or refundable credit. Each slope `{"above": A, "rate": r, "to": B}` shrinks it by `r` for each dollar of income above A, up to B when `to` is given |
| `fixed` | `amount` | the same dollars at every income |
| `exempt_income` | `amount`, optional `above` | income that would otherwise be taxed on top of the level (plus `above`) |
| `exempt_gain` | `amount` (the full gain), optional `above` | a capital gain that would otherwise be half taxed on top of the level |
| `shift_income` | `amount`, `to_income`, optional `on_top` | income taxed in the hands of a person whose own income is `to_income` instead of the example person. With `on_top`, it is new income on top of the level |
| `household` | `before`, `after` (lists of people), optional `couple` | the example names its own people instead of the default single employee. The figure is the sum of everyone's tax in `before` minus the sum in `after`. Person fields: `label`, `employment`, `other`, `gain`, `deduction`, `ti_deduction`, `credit_fed`, `credit_on`, `tax_credit_fed`, `tax_credit_on`, `donation`, `medical`, `claims_spouse`, `eligible_dependant` (the dependant's net income), `dependants` (count, for Ontario's tax reduction), `resident` (false: no low-income workers credit). With `couple: true` the low-income workers credit is tested on family net income (5% over $65,000) and the spouse amount shrinks with the other person's net income. An amount may also be `"level"` or `{"level": k, "plus": c}`, meaning k times the income level plus c. Entry pages show each person's tax both ways |

Other `value` fields: `year` prices the example at that earlier year's rates (a refund on a past return, such as a loss carryback), so read `worth.income_year` before comparing columns. On a `household` person, `days_resident` prorates credits for a part-year resident, and `oas` is the OAS pension received, used to work out the OAS recovery tax.

An amount can be a number, `{"by_income": [a, b, c, d, e]}` with one value per income, or `{"pct_income": p, "cap": c}`. `value.lift: false` leaves Ontario's low-income workers credit out, because the example person has no employment income or the family's income is past it.

Other keys you may see: `name`, `short` (one-line label), `topic`, `url`, `markdown`, `needs` (what to have ready), `finance_measure` (the federal tax expenditure it maps to), `first_step` and `main_watch_out` (the first sentence of `steps[0]` and `watch_outs[0]`). `status_note` is empty or null when there is none.
