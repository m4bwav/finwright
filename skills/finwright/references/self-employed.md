# Self-employed and side income

For a user with income from a side business, a game, plugins, freelancing or a one-person company, when it touches their records or the next-dollar question. This is orientation, not a tax return: finwright does not prepare taxes. Dollar limits change yearly, so check the IRS before quoting one, and send a real decision to a tax professional.

Get the numbers from `FW side-tax` first: it has the brackets of 2026 and 2027. The rules below explain them.

The base is Weltman, *J.K. Lasser's Small Business Taxes 2024* (Wiley), checked on 2026-11-05 against later law. The 2025 tax act (P.L. 119-21) changed several of its rules; those checks rest mostly on professional summaries, not the statute.

## Hobby or business

- Income is reportable either way. A hobby's expenses are not deductible, and the 2025 act made that permanent. The book, written earlier, expected a partial deduction to return after 2025; it did not.
- Profit motive is judged on the facts, and the burden is on the taxpayer: separate books and bank account, a written plan, time spent, changing methods to improve results, know-how, and any profitable years. An activity that is fun gets more scrutiny.
- Profit in 3 of 5 years creates a presumption of profit motive. Form 5213 postpones the question but extends the audit window for those deductions. The author's view is that filing invites attention and rarely helps.

## The tax year in order

1. **Opening day.** Costs before the business works as one are start-up costs: a limited part at once, the rest over 180 months (the limit is in IRS Publication 583 and the Form 4562 instructions). Write the day down and keep something that proves it, such as the first listing or the first day of work on the product.
2. **During the year.** A separate account. Write the source of every deposit down when it arrives: in an audit, deposits above the reported income count as income until explained. Travel, meals, gifts and car use need a record made at the time (amount, date, place, purpose, who), with a receipt from $75 up and for all lodging (Publication 463). For most other costs a court may accept an estimate; for these four it may not.
3. **April 15, June 15, September 15, January 15: estimated payments.** One sum for income tax and self-employment tax. No penalty when withholding and payments reach the smaller of 90 percent of this year's tax and 100 percent of last year's (110 percent when last year's adjusted gross income was over $150,000), or when less than $1,000 is open after withholding. Income that grows: aim at last year's tax and save the rest for April. Income that falls: 90 percent of this year's. The January payment can be left out when the return is filed and paid by the end of that month.
4. **With a job beside it, withholding can do all of this.** It counts as paid in equal parts over the year, even when it is raised in November (Form W-4, step 4c). `--paychecks <left>` prints the amount.
5. **Filing.** Gross receipts on Schedule C have to cover every Form 1099; costs are listed, never netted.

## What to set aside

- Ask `FW side-tax`; do not quote a fixed share. In 2027, beside a job whose withholding is right, 14 to 36 percent of the profit goes to federal tax alone, by household and bracket.
- "A small sideline stays under the $1,000 line" is a book rule that mostly fails: beside a job the line is reached at $2,900 to $4,600 of profit in 11 of 12 households we ran. A refund that is due anyway moves it up.
- Self-employment tax is about 15.3 percent of 92.35 percent of net earnings (the 12.4 percent part stops at the year's wage base). Half is deductible. Net profit, not revenue, is the base.
- The qualified business income deduction is up to 20 percent of that income below the income thresholds. The 2025 act made it permanent. It does not reduce self-employment tax.
- Home office: the space must be used regularly and exclusively for the business, and a shared den fails. The simplified method is $5 a square foot up to 300 square feet (Publication 587 for 2025 returns).

## An S corporation

- It saves payroll tax on the profit that is not paid as salary, and costs a payroll service, its own tax return and state fees every year. An LLC alone changes no federal tax.
- `FW side-tax --s-corp-salary <amount> --s-corp-costs <amount>` compares the two. For a single owner in 2027 with $2,500 of running costs and half the profit as salary, it saves from about $37,500 of profit, or $56,500 beside an $80,000 job. Beside a job that fills the Social Security limit it hardly ever pays, because the company owes its 6.2 percent again.
- The salary has to be reasonable pay for the work. The IRS gives factors and no ratio; books name a third of the profit, or 70 percent, and that choice decides the result. Start from what you would pay somebody else.

## Retirement plans

- SEP IRA: employer contributions only, with very little paperwork. Limit for 2026: 25 percent of compensation, up to $72,000.
- Solo 401(k): adds an employee deferral ($24,500 for 2026) inside the same overall cap, so at modest profit it allows more than a SEP. It has more paperwork.
- A sole proprietor's "25 percent" works out to 20 percent of net earnings after half of self-employment tax, because the contribution reduces its own base. Do this in fw.py or a checked worksheet, never by hand in the reply.
- A person with a 401(k) at a day job shares one employee deferral limit across plans.

## Rules the book predates

The 2025 act is reported to have brought back immediate deduction of domestic research and software costs (section 174A), 100 percent bonus depreciation, and higher reporting thresholds for Form 1099-K and, from 2026, Forms 1099-NEC and 1099-MISC. Sources are summaries, and one conflicted on bonus depreciation, so confirm with the IRS. Income must be reported whether or not a form arrives.

The book's section on in-house app costs does not mention section 174, and a search of it found no discussion of that section. For someone paying to develop software, do not rely on it there.

## Sources

- Payments, brackets, worksheet: https://www.irs.gov/pub/irs-pdf/f1040es.pdf and https://www.irs.gov/pub/irs-pdf/p505.pdf (chapter 2); 2027 amounts: https://www.irs.gov/pub/irs-drop/rp-26-35.pdf
- Start-up costs: https://www.irs.gov/pub/irs-pdf/p583.pdf; records: https://www.irs.gov/pub/irs-pdf/p463.pdf; home office: https://www.irs.gov/pub/irs-pdf/p587.pdf
- S corporation salary: https://www.irs.gov/businesses/small-businesses-self-employed/s-corporation-compensation-and-medical-insurance-issues
- Hobby rule made permanent: https://www.cozen.com/news-resources/publications/2025/changes-to-itemized-deductions-in-the-obbba
- Act summary: https://www.cbiz.com/insights/article/one-big-beautiful-bill-act-is-finalized-biggest-impacts
- 2026 limits: https://irs.gov/zh-hant/retirement-plans/cola-increases-for-dollar-limitations-on-benefits-and-contributions and https://www.accountingtoday.com/news/irs-ups-limits-for-401k-and-ira-contributions-in-2026
