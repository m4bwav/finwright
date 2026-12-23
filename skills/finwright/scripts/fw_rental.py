"""finwright rental: underwrite buying a single-family or small multifamily rental with a mortgage.

`rental` runs one fixed pipeline: gross rent, less vacancy, is effective rent; less the expense lines is NOI;
less the mortgage payment is cash flow. It then prints the screens (cap rate, the 1% rent-to-value check,
cash-on-cash with and without make-ready repairs, year-one total return), a 15- against 30-year comparison,
the maximum offer at a discount target and the cash reserves a lender may ask for. Every percentage names its
base. Standard library only, no network, no data folder.

The defaults follow HOLD (Chader, Doty, McKissack, McKissack and Papasan): vacancy 5% of gross rent,
management 10% and maintenance 5% of effective rent, leasing half a month's rent a year, insurance 0.5% of
value a year, a $15 a month vacancy utilities allowance, a 10% discount target. The book is from 2013: the
dollar allowance and the insurance share are dated and light for many markets; replace them with quotes.
Its 5% maintenance has no roof, furnace or kitchen in it, so `rental` also prints the year at the upkeep that
owners of one-unit rentals report (SURVEY_UPKEEP).
"""
from __future__ import annotations

import sys
from decimal import Decimal, ROUND_HALF_UP

from fw import CENT, DISCLAIMER, FwError, fmt, level_payment, money, pct

HUNDRED = Decimal(100)
# Repairs, grounds and capital works of a one-unit rental: dollars a year (of 2023) and a percent of gross rent. Fitted
# to 708 homes in the federal Rental Housing Finance Survey of 2018 and 2021, then read once on the 2024 survey: 6% under
# in total, within 19% in each quarter of rents.
SURVEY_UPKEEP = (Decimal(2200), Decimal(17))


def year_one_principal(loan: Decimal, rate: Decimal, payment: Decimal) -> Decimal:
    """Principal repaid over the first 12 payments, interest rounded to the cent monthly."""
    r, bal, paid = rate / 1200, loan, Decimal(0)
    for _ in range(12):
        if bal <= 0:
            break
        i = (bal * r).quantize(CENT, rounding=ROUND_HALF_UP)
        p = min(payment - i, bal)
        bal -= p
        paid += p
    return paid


def underwrite(price: Decimal, value: Decimal, rent: Decimal, rate: Decimal, term: int, down: Decimal,
               tax_rate: Decimal, o: dict) -> dict:
    """All figures monthly unless named yearly. Percent inputs are percents (5 = 5%)."""
    vacancy = rent * o["vacancy"] / HUNDRED
    eff = rent - vacancy
    lines = [
        ("Management", eff * o["management"] / HUNDRED, f"{o['management']}% of effective rent"),
        ("Leasing", rent * o["leasing"] / 12, f"{o['leasing']} month's rent a year, accrued monthly"),
        ("Maintenance", eff * o["maintenance"] / HUNDRED, f"{o['maintenance']}% of effective rent"),
        ("Property tax", value * tax_rate / HUNDRED / 12, f"{tax_rate}% of value a year"),
        ("Insurance", value * o["insurance"] / HUNDRED / 12, f"{o['insurance']}% of value a year"),
        ("Vacancy utilities", o["utilities"], "flat a month"),
        ("HOA and other", o["hoa"], "flat a month"),
    ]
    expenses = sum((v for _, v, _ in lines), Decimal(0))
    noi = eff - expenses
    loan = price * (HUNDRED - down) / HUNDRED
    payment = level_payment(loan, rate, term * 12) if loan > 0 else Decimal(0)
    return {"vacancy": vacancy, "eff": eff, "lines": lines, "expenses": expenses, "noi": noi, "loan": loan,
            "payment": payment, "cash_flow": noi - payment,
            "piti": (payment + lines[3][1] + lines[4][1] + o["hoa"]).quantize(CENT, rounding=ROUND_HALF_UP)}


def ratio(num: Decimal, den: Decimal) -> str:
    return pct(num / den) if den else "n/a (no cash in)"


def cmd_rental(args) -> None:
    big = Decimal("1e12")  # no real deal or rent reaches a trillion dollars

    def num(flag: str, lo: Decimal, hi: Decimal, lo_open: bool = False, hi_open: bool = False) -> Decimal:
        v = money(getattr(args, flag.lstrip("-").replace("-", "_")))
        if not v.is_finite() or v < lo or v > hi or (lo_open and v == lo) or (hi_open and v == hi):
            raise FwError(f"{flag} must be a number {'above' if lo_open else 'from'} {lo} "
                          f"{'and below' if hi_open else 'to'} {hi}")
        return v

    price = num("--price", Decimal(0), big, lo_open=True)
    value = num("--value", Decimal(0), big, lo_open=True) if args.value else price
    rent = num("--rent", Decimal(0), big)
    rate = num("--rate", Decimal(0), HUNDRED)
    if 0 < rate < 1:
        print(f"warning: --rate {rate} is read as a percent ({rate}% a year); for {rate * 100}% pass "
              f"--rate {rate * 100}", file=sys.stderr)
    down = num("--down", Decimal(0), HUNDRED)
    tax_rate = num("--tax-rate", Decimal(0), HUNDRED)
    if not 1 <= args.term <= 50:
        raise FwError("--term is years from 1 to 50")
    if args.financed < 1:
        raise FwError("--financed is at least 1 (this property)")
    o = {k: num(f"--{k}", Decimal(0), HUNDRED) for k in ("vacancy", "management", "maintenance", "insurance")}
    o["leasing"] = num("--leasing", Decimal(0), Decimal(12))
    o["utilities"] = num("--utilities", Decimal(0), big)
    o["hoa"] = num("--hoa", Decimal(0), big)
    repairs = num("--repairs", Decimal(0), big)
    appr = num("--appreciation", -HUNDRED, HUNDRED)
    disc = num("--discount", Decimal(0), HUNDRED, hi_open=True)
    months = num("--reserve-months", Decimal(0), Decimal(120))
    lease = num("--lease-rent", Decimal(0), big) if args.lease_rent else None
    min_dscr = num("--min-dscr", Decimal(0), Decimal(10))
    u = underwrite(price, value, rent, rate, args.term, down, tax_rate, o)
    down_cash = price * down / HUNDRED
    yearly_cf = u["cash_flow"] * 12

    print(f"Rental at {fmt(price)} (value {fmt(value)}), rent {fmt(rent)} a month, {down}% down, "
          f"{args.term}-year loan at {rate}%")
    print(f"  Gross rent                {fmt(rent):>14}")
    print(f"  Vacancy                   {fmt(-u['vacancy']):>14}   {o['vacancy']}% of gross rent")
    print(f"  Effective rent            {fmt(u['eff']):>14}")
    for name, v, base in u["lines"]:
        print(f"  {name:<25} {fmt(-v):>14}   {base}")
    print(f"  NOI                       {fmt(u['noi']):>14}   a month, {fmt(u['noi'] * 12)} a year (before the mortgage)")
    print(f"  Mortgage payment          {fmt(-u['payment']):>14}   principal and interest on {fmt(u['loan'])}")
    print(f"  Cash flow                 {fmt(u['cash_flow']):>14}   a month, {fmt(yearly_cf)} a year"
          + ("" if u["cash_flow"] >= 0 else "  (negative: the deal takes a loss each month)"))
    if rent > 0:
        upkeep, held = SURVEY_UPKEEP[0] / 12 + rent * SURVEY_UPKEEP[1] / HUNDRED, u["lines"][2][1]
        print("Upkeep as owners report it")
        print(f"  Repairs, grounds and capital works (roof, furnace, kitchen): about {fmt(upkeep)} a month for a one-unit "
              f"rental ({fmt(SURVEY_UPKEEP[0])} a year + {SURVEY_UPKEEP[1]}% of gross rent); the maintenance line holds {fmt(held)}")
        if held < upkeep:
            noi = u["noi"] + held - upkeep
            share = (upkeep / u["eff"] * HUNDRED).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP) if u["eff"] > 0 else HUNDRED
            print(f"  At that: NOI {fmt(noi)} and cash flow {fmt(noi - u['payment'])} a month, cap rate {ratio(noi * 12, value)}"
                  + (f"; --maintenance {share} puts it in every line" if share < HUNDRED else ""))
    print("Screens")
    print(f"  Cap rate {ratio(u['noi'] * 12, value)}  (yearly NOI / value, ignores financing)")
    print(f"  Rent to value {ratio(rent, value)}  (gross monthly rent / value; the 1% rule "
          f"{'passes' if rent >= value / HUNDRED else 'fails'}; a rough screen, out of reach in many markets)")
    print(f"  Cash-on-cash {ratio(yearly_cf, down_cash)} on the down payment {fmt(down_cash)}; "
          f"{ratio(yearly_cf, down_cash + repairs)} with {fmt(repairs)} make-ready repairs "
          "(year-one cash flow / cash in)")
    principal = year_one_principal(u["loan"], rate, u["payment"]) if u["loan"] > 0 else Decimal(0)
    growth = value * appr / HUNDRED
    total = yearly_cf + growth + principal
    print(f"  Year-one total return {fmt(total)} = cash flow {fmt(yearly_cf)} + appreciation {fmt(growth)} "
          f"({appr}% of value) + principal paid {fmt(principal)}; {ratio(total, down_cash + repairs)} of cash in")
    if u["payment"] > 0:
        dscr = u["noi"] / u["payment"]
        print(f"  Debt service coverage {dscr.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)} (NOI / mortgage "
              f"payment); {'meets' if dscr >= min_dscr else 'below'} the lender minimum {min_dscr}"
              + ("" if dscr >= min_dscr else ": expect a smaller loan or more cash down"))
    if lease is not None:
        lu = underwrite(price, value, lease, rate, args.term, down, tax_rate, o)
        gap = rent - lease
        print(f"Leases against the stated rent: leases {fmt(lease)}, stated {fmt(rent)} a month")
        if gap > 0:
            cap = u["noi"] * 12 / value
            hit = (u["noi"] - lu["noi"]) * 12 / cap if cap > 0 else None
            print(f"  Loss to lease {fmt(gap)} a month, {fmt(gap * 12)} a year; on the leases NOI is "
                  f"{fmt(lu['noi'])} and cash flow {fmt(lu['cash_flow'])} a month"
                  + ("  (negative)" if lu["cash_flow"] < 0 else ""))
            if hit is not None:
                print(f"  At the {pct(cap)} cap rate the gap is worth {fmt(hit)} of value: "
                      "pay for the leases in place, not the stated rent")
        else:
            print("  The leases meet the stated rent; check them against the rent roll and bank deposits")
    print("15- against 30-year loan")
    for t in (15, 30):
        v = underwrite(price, value, rent, rate, t, down, tax_rate, o)
        print(f"  {t} years: payment {fmt(v['payment'])}, cash flow {fmt(v['cash_flow'])} a month"
              + ("  (negative)" if v["cash_flow"] < 0 else ""))
    offer = value * (HUNDRED - disc) / HUNDRED
    print(f"Max offer {fmt(offer)} at a {disc}% discount to value; the price "
          f"{'meets' if price <= offer else 'is above'} it")
    print(f"Lender reserves {fmt(u['piti'] * months * args.financed)} = {months} months of PITI and HOA "
          f"{fmt(u['piti'])} x {args.financed} financed propert{'y' if args.financed == 1 else 'ies'}; "
          "the lender sets the months and whether each financed property counts")
    print("Defaults from a 2013 book: the vacancy, insurance and utilities figures are floors to replace with "
          "local quotes and rental comps.")
    print(DISCLAIMER)


def add_parsers(sub) -> None:
    s = sub.add_parser("rental", help="underwrite a rental purchase: NOI, cash flow, cap rate, cash-on-cash")
    s.add_argument("--price", required=True, help="purchase price")
    s.add_argument("--value", help="fair market value from comps (default the price); cap rate uses it")
    s.add_argument("--rent", required=True, help="gross monthly rent from rental comps")
    s.add_argument("--rate", required=True, help="mortgage rate, yearly percent")
    s.add_argument("--term", type=int, default=30, help="loan years (default 30)")
    s.add_argument("--down", default="25", help="down payment, percent of price (default 25)")
    s.add_argument("--tax-rate", required=True, help="property tax, yearly percent of value")
    s.add_argument("--repairs", default="0", help="one-time make-ready repairs in cash")
    s.add_argument("--appreciation", default="0", help="yearly appreciation percent for total return (default 0)")
    s.add_argument("--vacancy", default="5", help="percent of gross rent (default 5)")
    s.add_argument("--management", default="10", help="percent of effective rent (default 10, even self-managed)")
    s.add_argument("--leasing", default="0.5", help="months of rent a year for leasing (default 0.5)")
    s.add_argument("--maintenance", default="5",
                   help="percent of effective rent (default 5: repairs only, no roof or furnace; owners report far more in all)")
    s.add_argument("--insurance", default="0.5", help="yearly percent of value (default 0.5, dated: get a quote)")
    s.add_argument("--utilities", default="15", help="monthly vacancy utilities allowance (default 15, dated)")
    s.add_argument("--hoa", default="0", help="monthly HOA and other")
    s.add_argument("--lease-rent", help="monthly rent on the signed leases, to check the stated --rent against")
    s.add_argument("--min-dscr", default="1.25", help="lender minimum debt service coverage (default 1.25)")
    s.add_argument("--discount", default="10", help="target discount to value for the max offer (default 10)")
    s.add_argument("--reserve-months", default="6", help="months of PITI a lender wants in reserve (default 6)")
    s.add_argument("--financed", type=int, default=1, help="financed properties the reserves cover (default 1)")
    s.set_defaults(fn=cmd_rental)
