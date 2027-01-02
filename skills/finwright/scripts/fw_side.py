"""finwright side-tax: what a side income costs in federal tax, what to set aside, and the quarterly payments.

`side-tax` computes the federal tax of a household twice, with the side profit and without it. The difference is what
the side income costs; its share of the profit is what to set aside. Then it prints the payment that avoids an
underpayment penalty (the smaller of 90% of this year's tax and 100% or 110% of last year's), the four due dates, and
the same amount as extra withholding from a job. With `--s-corp-salary` it also compares the same work run as an
S corporation. Brackets and limits come from data/rates.json. Standard library only, no network, no data folder.

It is the sum of the 1040-ES worksheet for plain cases: wages, other ordinary income, one business, the standard or a
given deduction. No capital gains rates, no credits but the ones given, no state tax.
"""
from __future__ import annotations

import datetime as dt
from decimal import Decimal, ROUND_HALF_UP

from fw import CENT, DISCLAIMER, FwError, fmt, load_rates, money, today

D = Decimal
STATUSES = ("single", "married_joint", "married_separate", "head_of_household")
SE_BASE, SS_SE, MED_SE, SS_HALF, MED_HALF = D("0.9235"), D("0.124"), D("0.029"), D("0.062"), D("0.0145")
# Not indexed for inflation: IRC 1401(b)(2), 6654(d)(1)(C), 6654(e)(1), 1402(b)(2).
MEDICARE_EXTRA = {"single": D(200000), "married_joint": D(250000), "married_separate": D(125000), "head_of_household": D(200000)}
PRIOR_AGI_LINE = {"married_separate": D(75000)}
NO_PAYMENT_UNDER, SE_FLOOR = D(1000), D(400)


def cents(v: Decimal) -> Decimal:
    return v.quantize(CENT, rounding=ROUND_HALF_UP)


def bracket_tax(taxable: Decimal, steps: list) -> Decimal:
    """steps: [[rate percent, top or null], ...] from the lowest bracket up."""
    tax, low = D(0), D(0)
    for rate, top in steps:
        high = taxable if top is None else min(taxable, D(top))
        if high > low:
            tax += (high - low) * D(rate) / 100
        if top is None or taxable <= D(top):
            break
        low = D(top)
    return tax


def federal_tax(t: dict, status: str, profit: Decimal, own: Decimal, spouse: Decimal = D(0), other: Decimal = D(0),
                deduction: Decimal | None = None, credits: Decimal = D(0), se_deductions: Decimal = D(0),
                pass_through: Decimal = D(0)) -> dict:
    """One year's federal tax. `profit` is a sole owner's net profit, `pass_through` an S corporation's share."""
    net = max(profit, D(0)) * SE_BASE
    if net < SE_FLOOR:
        net = D(0)
    se = min(net, max(D(0), D(t["ss_wage_base"]) - own)) * SS_SE + net * MED_SE
    line = MEDICARE_EXTRA[status]
    extra = (max(D(0), own + spouse - line) + max(D(0), net - max(D(0), line - own - spouse))) * D("0.009")
    agi = own + spouse + other + profit + pass_through - se / 2 - se_deductions
    s = t["by_status"][status]
    before = max(D(0), agi - (D(s["standard_deduction"]) if deduction is None else deduction))
    qbi = max(D(0), profit + pass_through - se / 2 - se_deductions)
    over = before > D(s["qbi_threshold"])
    qbid = D(0)
    if qbi > 0 and not over:
        qbid = min(qbi, before) / 5
        if qbi >= D(t["qbi_minimum_income"]):
            qbid = min(before, max(qbid, D(t["qbi_minimum"])))
    income = max(D(0), bracket_tax(before - qbid, s["brackets"]) - credits)
    return {"se": se, "extra": extra, "agi": agi, "qbid": qbid, "qbi_over": over and qbi > 0, "income": income,
            "taxable": before - qbid, "total": income + se + extra}


def due_dates(year: int) -> list[dt.date]:
    """The four payment dates, moved past weekends, Martin Luther King Jr. Day and Washington's Emancipation Day."""
    out = []
    for y, m in ((year, 4), (year, 6), (year, 9), (year + 1, 1)):
        d = dt.date(y, m, 15)
        emancipation = dt.date(y, 4, 16)
        emancipation += dt.timedelta({5: -1, 6: 1}.get(emancipation.weekday(), 0))
        while d.weekday() > 4 or d == emancipation or (m == 1 and d.weekday() == 0 and 15 <= d.day <= 21):
            d += dt.timedelta(1)
        out.append(d)
    return out


def s_corp(t: dict, status: str, profit: Decimal, salary: Decimal, costs: Decimal, own: Decimal, **kw) -> dict:
    """The same work through an S corporation: salary on a W-2, the rest passed through."""
    base = D(t["ss_wage_base"])
    employer = min(salary, base) * SS_HALF + salary * MED_HALF  # owed in full, whatever a day job has withheld
    employee = max(D(0), min(own + salary, base) - min(own, base)) * SS_HALF + salary * MED_HALF
    rest = profit - salary - employer - costs
    f = federal_tax(t, status, D(0), own + salary, pass_through=rest, **kw)
    return {"employer": employer, "employee": employee, "rest": rest, "qbi_over": f["qbi_over"],
            "total": f["total"] + employer + employee + costs}


def amount(text, flag: str, negative: bool = False) -> Decimal:
    v = money(text)
    if not v.is_finite() or (v < 0 and not negative):
        raise FwError(f"{flag} must be a plain amount{'' if negative else ', zero or more'}")
    if abs(v) >= D(10) ** 12:
        raise FwError(f"{flag} is too large")
    return v


def share(part: Decimal, whole: Decimal) -> str:
    return f"{(part / whole * 100).quantize(D('0.1'), rounding=ROUND_HALF_UP)}%"


def cmd_side_tax(args) -> None:
    year = args.year or today().year
    rates = load_rates().get("income_tax", {})
    t = rates.get(str(year))
    if t is None:
        raise FwError(f"no federal brackets for {year} in rates.json (have: {', '.join(sorted(rates)) or 'none'}); "
                      "do not use another year's")
    st = args.status
    profit = amount(args.profit, "--profit", negative=True)
    own, spouse, other = (amount(getattr(args, a), f) for a, f in
                          (("wages", "--wages"), ("spouse_wages", "--spouse-wages"), ("other_income", "--other-income")))
    if spouse and st != "married_joint":
        raise FwError("--spouse-wages goes with --status married_joint")
    credits, sed = amount(args.credits, "--credits"), amount(args.se_deductions, "--se-deductions")
    withheld = None if args.withheld is None else amount(args.withheld, "--withheld")
    if withheld is None and not own + spouse:
        withheld = D(0)  # no pay, so nothing was withheld from it
    deduction = None if args.deduction is None else amount(args.deduction, "--deduction")
    if sed > max(profit, D(0)):
        raise FwError("--se-deductions cannot be more than the profit")
    if (args.prior_tax is None) != (args.prior_agi is None):
        raise FwError("--prior-tax and --prior-agi go together (last year's total tax and adjusted gross income)")
    if args.paychecks is not None and args.paychecks < 1:
        raise FwError("--paychecks is the number of paychecks left this year, 1 or more")
    if args.paychecks and year < today().year:
        raise FwError(f"--paychecks: {year} is over, its withholding cannot be raised any more")
    kw = {"spouse": spouse, "other": other, "deduction": deduction, "credits": credits}
    a = federal_tax(t, st, profit, own, se_deductions=sed, **kw)
    b = federal_tax(t, st, D(0), own, **kw)
    cost = a["total"] - b["total"]
    if args.s_corp_salary is not None:
        salary, costs = amount(args.s_corp_salary, "--s-corp-salary"), amount(args.s_corp_costs, "--s-corp-costs")
        if not salary:
            raise FwError("--s-corp-salary must be more than zero: an owner who works for the company has to be paid for it")
        if sed:
            raise FwError("--se-deductions and --s-corp-salary cannot be compared in one run: leave one out")
        c = s_corp(t, st, profit, salary, costs, own, **kw)
        if c["rest"] < 0:
            raise FwError("salary, its payroll tax and the costs come to more than the profit")

    print(f"Side income, federal tax {year}, {st.replace('_', ' ')}")
    print(f"  Net profit {fmt(profit)} beside {fmt(own + spouse + other)} of other income")
    if profit <= 0:
        print("  A loss or no profit: no self-employment tax. A loss lowers other income only when the work is a "
              "business and not a hobby, and when you take an active part in it.")
    print("What it costs")
    print(f"  Self-employment tax {fmt(a['se'])}" + (f", extra Medicare tax {fmt(a['extra'] - b['extra'])}" if a["extra"] > b["extra"] else ""))
    print(f"  Income tax on it {fmt(a['income'] - b['income'])} (after half the self-employment tax and a "
          f"{fmt(a['qbid'])} business income deduction)")
    if a["qbi_over"]:
        print("  Taxable income is over the line where that deduction depends on wages paid and the kind of work: "
              "counted as zero here, so the real tax may be lower")
    print(f"  Together {fmt(cost)}" + (f" = {share(cost, profit)} of the profit: set that share of each dollar of profit aside" if profit > 0 else ""))
    if profit > 0:
        more = federal_tax(t, st, profit + 1000, own, se_deductions=sed, **kw)["total"] - a["total"]
        print(f"  The next $1,000 of profit would cost {fmt(more)}")
    print("  State and city tax comes on top")
    if withheld is None:
        print("What to pay during the year")
        print("  Not worked out: --withheld is missing (federal income tax withheld over the whole year, from a pay stub or the W-2)")
    else:
        payments(args, a, b, cost, profit, withheld, own + spouse, year)

    if args.s_corp_salary is not None:
        save = a["total"] - c["total"]
        print("The same work through an S corporation")
        print(f"  Salary {fmt(salary)}, payroll tax {fmt(c['employer'] + c['employee'])}, running costs {fmt(costs)}, passed through {fmt(c['rest'])}")
        if a["qbi_over"] or c["qbi_over"]:
            print("  No comparison: over the line above, the 20% deduction depends on the wages a business pays, and that decides the "
                  "answer. Ask a CPA for this one")
        else:
            print(f"  {'Saves' if save >= 0 else 'Costs'} {fmt(abs(save))} a year against staying a sole owner")
        print("  The salary has to be what you would pay somebody else for the work; the IRS accepts no fixed share of the profit")
        if own + salary > D(t["ss_wage_base"]):
            print("  The day job already fills the Social Security limit: the company still owes its 6.2% on the salary")
    print("Plain cases only: no capital gains rates, no credits but --credits, no tax on investment income, no state tax. Use it to plan, not to file.")
    print(DISCLAIMER)


def payments(args, a: dict, b: dict, cost: Decimal, profit: Decimal, withheld: Decimal, pay: Decimal, year: int) -> None:
    st = args.status
    if pay and not withheld:
        print(f"  Nothing withheld from {fmt(pay)} of wages is unusual: look at a pay stub before you use what follows")
    elif profit > 0 and cost > 0 and abs(withheld - b["total"]) >= 100:
        if withheld > b["total"]:
            left = max(D(0), a["total"] - withheld)
            print(f"  Withholding is {fmt(withheld - b['total'])} more than the other income needs: that covers part of it, and "
                  f"{fmt(left)} is left to set aside ({share(left, profit)} of the profit)")
        else:
            print(f"  Withholding is {fmt(b['total'] - withheld)} short for the other income alone: set that aside too")

    print("What to pay during the year")
    print(f"  Whole federal tax {fmt(a['total'])}, withheld from pay {fmt(withheld)}, open {fmt(a['total'] - withheld)}")
    targets = [(a["total"] * D("0.9"), "90% of this year's tax")]
    ptax = pagi = None
    if args.prior_tax is not None:
        ptax, pagi = amount(args.prior_tax, "--prior-tax"), amount(args.prior_agi, "--prior-agi", negative=True)
        if not ptax and not pagi:
            print("  --prior-tax 0 with --prior-agi 0 is read as 'not known' and left out. If last year's return (a full year) "
                  "really showed no tax, no payments are needed")
            ptax = None
    if ptax is not None:
        high = pagi > PRIOR_AGI_LINE.get(st, D(150000))
        targets.append((ptax * (D("1.1") if high else 1), f"{'110' if high else '100'}% of last year's tax"))
        for v, name in targets:
            print(f"  {name}: {fmt(v)}")
    need, why = min(targets, key=lambda x: x[0])
    if len(targets) == 1:
        print(f"  {why}: {fmt(need)}. Last year's tax may be a smaller target: give --prior-tax and --prior-agi")
    gap = cents(need - withheld)
    if a["total"] - withheld < NO_PAYMENT_UNDER:
        print(f"  No payments needed: less than {fmt(NO_PAYMENT_UNDER)} is open after withholding")
        gap = D(0)
    elif gap <= 0:
        print(f"  No payments needed: withholding reaches {why}")
        gap = D(0)
    else:
        print(f"  To avoid a penalty pay {fmt(gap)} beyond withholding ({why}), a quarter by each date:")
        left = gap
        for i, d in enumerate(due_dates(year)):
            q = cents(gap / 4) if i < 3 else left
            left -= q
            print(f"    {d.isoformat()}  {fmt(q)}" + ("  (date has passed: pay now, the penalty grows with time)" if d < today() else ""))
        if args.paychecks:
            print(f"  Or raise withholding by {fmt(cents(gap / args.paychecks))} for each of {args.paychecks} paychecks (Form W-4, "
                  "step 4c): withholding counts as paid evenly over the year, even late in it")
    rest = a["total"] - withheld - gap
    print(f"  Still open at filing in April: {fmt(rest)}" if rest >= 0 else f"  Refund at filing: {fmt(-rest)}")


def add_parsers(sub) -> None:
    s = sub.add_parser("side-tax", help="federal tax on a side income: what to set aside, quarterly payments, S corporation check")
    s.add_argument("--profit", required=True, help="net profit of the year after expenses (Schedule C line 31); a loss as --profit=-500. Two spouses' sidelines may be "
                   "added up while wages and profit stay under the Social Security limit")
    s.add_argument("--year", type=int, help="tax year (default this year)")
    s.add_argument("--status", choices=STATUSES, required=True, help="filing status")
    s.add_argument("--wages", default="0", help="W-2 wages of the person with the side income")
    s.add_argument("--spouse-wages", default="0", help="the spouse's W-2 wages (married_joint)")
    s.add_argument("--other-income", default="0", help="interest and other income taxed at the ordinary rates")
    s.add_argument("--deduction", help="itemized deductions (default the standard deduction)")
    s.add_argument("--se-deductions", default="0", help="own health insurance and SEP or solo 401(k) contributions")
    s.add_argument("--credits", default="0", help="credits that lower the income tax (child tax credit and the like)")
    s.add_argument("--withheld", help="federal income tax withheld from all pay over the whole year (without it, no payments are worked out beside wages)")
    s.add_argument("--prior-tax", help="last year's total tax (Form 1040 line 24)")
    s.add_argument("--prior-agi", help="last year's adjusted gross income (Form 1040 line 11a)")
    s.add_argument("--paychecks", type=int, help="paychecks left this year, to turn the payments into withholding")
    s.add_argument("--s-corp-salary", help="compare an S corporation that pays this salary")
    s.add_argument("--s-corp-costs", default="2500", help="its yearly cost: payroll, tax return, state fees (default 2500, a guess: get quotes)")
    s.set_defaults(fn=cmd_side_tax)
