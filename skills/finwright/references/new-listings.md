# Buying a new listing (IPO) or one stock

How to help a user who wants to buy a company that is going public, or any single stock: when they can buy, what price is reasonable, how much, and through which broker. The evidence, with sources and confidence, is in [research/2026-10-17-ipo-buying.md](../../../research/2026-10-17-ipo-buying.md). fw.py does the arithmetic (`ipo`, `position`). The model recommends with reasons, and the user places any order (hard rules 2 and 6).

## Ask these before answering

1. **Where does this sit in the order?** A single stock comes after the steps in [next-dollar.md](next-dollar.md): emergency fund, the full match, high-interest debt and tax-advantaged room. Check those first (`FW networth`, `FW limits`).
2. **How much, against what?** `FW position <amount> --symbol <ticker> --monthly-spend <amount>` shows the buy as a share of investable assets and checks the emergency fund after it.
3. **Which broker and account?**
   - Getting shares at the offer price needs a broker in the offering's retail syndicate, an eligible account, and often a minimum in assets.
   - Anyone can buy once the stock trades.
4. **What does the prospectus say?** Find the price range, the share count after the offering, the latest revenue and the lock-up terms in the S-1/A, then the 424B4 for the final terms. Use SEC EDGAR, not news pages, once it is filed.
5. **Does the model have a stake?** If the company is the model's maker, or competes with it, say so at the start.

## The evidence that should shape the answer

- **The first-day pop is usually the worst price.**
  - US IPOs from 1980 to 2025 rose 19% on average on day one (median 7%); tech IPOs rose 31%.
  - Bought at the first-day close and held 3 years, IPOs trailed the market by 20.5%. Bought at the offer price, they trailed it by 3.3% (Ritter).
  - The median IPO bought at the first close lost 25.7% over 3 years, and about 60% lost money.
  - Large companies (sales of $1B or more) did better: about 2% behind the market from the first close.
- **The fall after the pop can take weeks.**
  - One large 2026 IPO priced at $135 and peaked four days later at about $225.
  - It was back at or below $135 within about six weeks, and above it again two months after listing.
- **The revenue multiple matters most.**
  - IPOs priced over 40 times sales trailed the market by 58.5% over 3 years. Under 5 times sales, by 1.3%.
  - `FW ipo` prints the multiple and flags anything over 40.
- **Lock-up expiry**, usually 180 days after the offering:
  - The price falls 1% to 3% on average around expiry and trading volume jumps about 40%.
  - Releases can come early, and the prospectus gives the terms ("Shares Eligible for Future Sale").
- **Analyst coverage** can start 10 days after the IPO (FINRA Rule 2241). The old studies found a few percent rise when coverage started, and later ones found less. It is not a reliable signal.
- **One stock is a big bet.**
  - FINRA cites the common "no more than 10% of investment assets in one stock" and says even that "could be too high".
  - Most individual stocks trail Treasury bills over their lifetimes. A few big winners carry the whole market (Bessembinder).
  - `position` bands: 5% or less is ordinary; over 5% up to 10% is a large holding; over 10% is concentrated.
- **Staged buying** does not raise the expected return:
  - A lump sum beats spreading the buy over 12 months about two-thirds of the time for a diversified portfolio (Vanguard 2012, 2023).
  - For one new stock, whose median path after the pop is down, a ladder of limit orders below the first-day price is a reasonable way to limit regret and timing risk.
  - Say plainly that this is the reason for the ladder.
  - Have the user write the buying and selling rule before the first trade, as the premortem in [portfolio-care.md](portfolio-care.md#before-a-large-move) asks (book rule, unverified).

## A value of your own

Source: Damodaran, *The Little Book of Valuation* (Wiley 2011; updated 2024), ch. 1 to 11. Its worked figures are from 2009 and 2010: use the method, not the numbers.

- **Two different questions.** Intrinsic value asks what the cash flows and risk are worth. Relative value asks whether it is cheap against similar companies. They can disagree, and the book's own Under Armour example does. Say which one you are answering.
- **Put the user's reason on paper first.** Why this company? Do they already own it or like its founder? The more someone wants a conclusion, the less the valuation is worth. Read the filing before opinion pieces.
- **Check a revenue multiple four ways:**
  - Same definition across the group: trailing or forward, and market value or enterprise value. Market value to revenue makes an indebted company look cheap, so use `FW ipo --net-debt` when debts differ.
  - Compare with the median. In the book's January 2010 table, the EV/sales mean was 13.35 and the median 1.13.
  - Ask why it differs from peers: growth, risk and margin. A high multiple with no path to a margin is the warning.
  - Choose peers by cash flows, growth and risk, not only by sector, and use the current figure. A multiple goes stale in months.
- **A young company with little revenue:** estimate revenue about five years out from a stated market size and share, use the multiple mature peers trade at today (not one that assumes today's growth), then discount and allow for failure. `FW forward-value` does the arithmetic. The book takes the failure rate from sector survival data, adjusted for the company's cash and access to capital. Run a low, middle and high case, report a range, and name the low case as the worst one, not as a floor.
- **What can go wrong:** the book's young-company example, Evergreen Solar, needed new capital for eight years and came out at $0.42 to $1.31 a share against a $2.70 price in early 2009. It filed for Chapter 11 on 2011-08-15, with nothing expected for shareholders (its 8-K). One case agreeing with the method is not proof of the method.
- **Before dividing by shares:** count options and RSUs. If the public holds lower-vote shares and a founder holds higher-vote ones, the book cites a 5 to 10% voting premium in US studies; the source is not named and was not checked, so treat the public class as worth slightly less than an equal split.
- **Report a range, not digits** (ch. 1). A young company's value is honestly wider than a mature one's. Use the fewest inputs and the shortest forecast that answer the question. A premium (control, synergy) or discount (illiquidity) added after the model gets its own line and reason.
- **A gap inside the error band is not a buy** (ch. 3). Price below value means the inputs are wrong, the risk premium is wrong, or the market is wrong; only the last pays, over three to five years. Do not call a stock undervalued unless the gap is wider than the low-to-high range, and treat a gap under about 10 to 15% as noise.
- **Pick the method by the kind of company** (ch. 7 to 11):
  - Bank or insurer: debt is raw material, so value the equity only (dividends, or return on equity above its cost). Skip `FW ipo --net-debt` and every enterprise-value multiple. Check the dividend is covered.
  - Cyclical or commodity firm: never value a peak or trough year. `FW normalize` applies the average margin over five to ten years to current revenue; a low price-to-earnings at the top of a cycle is a trap. A normalized commodity price is itself a view on the commodity, so say so.
  - Declining or distressed firm: a low multiple is what distress looks like, not a bargain. `FW distress` weights the going-concern value by survival and a forced sale by failure.
  - R&D-heavy firm: research is investment booked as expense, so its earnings and price-to-earnings do not compare with an industrial's until R&D is capitalised. Count expected future option grants as a cost too.
  - Property company (REIT): first ask whether it owns buildings or mortgages; they are different businesses. For one that owns buildings, earnings per share mislead, because depreciation is charged on them every year: four in five paid out more than they earned, and that said nothing about the dividend. Take funds from operations (FFO: net income plus depreciation, less gains on sales, plus write-downs; in its earnings release) for the price multiple and the payout, and compare with REITs of the same kind. Where FFO did not cover the dividend, about twice as many cut it within two years (30% against 15% in 2021 to 2023); of those that covered it, 10 to 27% cut too. Debt by itself told little. Ask what debt falls due in the next three years, and what a yield far above its peers is paid for.
  - Non-traded or private REIT, or a share in somebody's property deal: ask what goes off the top in fees, when and how the money can come out, and what the return is after the sponsor's share. A price that never moves is missing information, not low risk. Count the money as locked away for years, after the steps in [next-dollar.md](next-dollar.md) (book rule, unverified).
  - Changing debt (debt-funded buybacks): compare enterprise-value multiples, not price-to-earnings or price-to-book. A value that assumes better management is worth only that gain times the chance management actually changes; a founder's voting class or anti-takeover rules lower that chance.
- **Even a good valuation can lose:** the market must correct, and luck can swamp the work. Spread bets. That supports the size limits above.

## Reading the statements

Source: Marshall, McManus and Viele, *Accounting: What the Numbers Mean* (10th ed., McGraw-Hill 2014), ch. 9, 10, 11. It predates current rules (see the last bullet). The S-1 gives several years of statements; read these before trusting a multiple.

- **Use trends, not one year.** A single ratio says little, and comparing companies is unreliable when accounting methods differ. Compare each company's direction with its peers' direction. The book says its own ratio rules of thumb are not empirical, so do not quote them as pass marks.
- **Revenue first.** Revenue is where misstatement starts: 61% of the 347 US fraud cases in COSO's 1998-2007 study used improper revenue recognition. Those are alleged SEC cases, not a rate for all companies. Read the revenue policy note. Ask whether revenue is booked too soon, and whether a reseller reports the full price or only its margin.
- **Profit against operating cash flow.** Operating cash flow should be positive. A startup can be negative; in a mature company that is a warning. Profit rising while operating cash falls can mean receivables or inventory are growing faster than sales, which the current ratio can hide.
- **Early warnings:** days of sales in receivables rising, inventory rising against sales, plant and equipment turnover falling.
- **Who pays for growth.** If investing outflows beat operating cash year after year and financing fills the gap, ask how long that funding can last. For a new listing, say how much of the offering's proceeds goes to that gap, using the prospectus's use of proceeds.
- **Cash flow can be flattered too** (the book's exhibit from Schilit and Perler, *Financial Shenanigans*): paying vendors more slowly, selling receivables early, buying less inventory, and booking normal costs as investing. One good year of operating cash proves little.
- **Non-GAAP numbers.** Find the reconciliation table to the nearest GAAP figure and read each adjustment. Recurring restructuring is a warning, and companies differ on whether it sits above operating income. SEC staff guidance (C&DI 100.04, updated December 2022) treats adjustments that change GAAP recognition or measurement as potentially misleading.
- **Per share and debt.** Use diluted, not basic, earnings per share for a P/E. Debt magnifies returns both ways: it helps only while the return on assets beats the cost of debt. Check interest cover (operating income over interest expense).
- **Dated in this edition:** ASC 606 replaced its revenue rules, ASU 2015-01 removed extraordinary items, and later standards changed leases. Use the book for the questions and the filing's own notes for the rules.

## Getting shares at the offer price

- An indication of interest is a non-binding, conditional offer. Most shares go to institutions and wealthy clients.
- Retail fills are often a fraction of the request, or nothing at all.
- Brokers that run retail IPO programs, and what each asked for in 2026:

  | Broker | What it asked for (2026) |
  |---|---|
  | Fidelity | $100k or $500k in household assets, depending on the deal |
  | Robinhood | 100% of the cost as buying power; random allocation; no retirement or joint accounts |
  | SoFi | Its own program |
  | E*TRADE | An Investor Profile; individual, joint and IRA accounts eligible |
  | Schwab | A conditional offer; publishes no thresholds |

- Each offering picks its own brokers, so check the deal's announcement.
- **One firm can differ by account type.** A bank-owned or full-service firm may give IPO shares to adviser clients but none to its self-directed accounts. It may also have no shares at all when it is not in the syndicate. Tell the user to ask the firm about the specific deal.
- **Flipping:** selling within 30 days. It is legal, but brokers penalize it:
  - Robinhood: up to 60 days without IPO access.
  - SoFi: a ban of 180 days, then 365 days, then permanent, plus a fee on early sales.
- **Restricted persons** (FINRA Rule 5130) cannot buy at the offer price at all. These are broker-dealer staff, portfolio managers and their immediate family.

## The first trading day

- A large IPO opens when the lead underwriter is ready: Nasdaq's IPO Cross, or the NYSE opening auction. That is often late morning or later, not 9:30.
- **FINRA Rule 5131 bars market orders** to buy a new issue before it opens. Use limit orders all day, because the first trade can be far from the offer price.
- An order placed before the open sits until the stock trades. Keep its limit where the user would still be happy to own it.

## Prices that mislead

- **Pre-IPO quotes** (Forge, secondary platforms, tokenized "pre-stocks") do not carry over:
  - They are for other share classes, before splits.
  - Companies have declared unauthorized transfers void.
  - The SEC and FINRA warn about pre-IPO scams and fees.
- **Per-share prices in the news before the prospectus** are guesses. Compare deals by market value: per-share price times shares outstanding.
- **A price range** in the S-1/A may be at most 20% wide when the high end is above $10. The final price can still land outside it.

## How to answer

A P/E or CAPE judges the price against long-run returns; it is never a reason to wait for a better day to start investing (`valuation-timing`, rule 17 in [rules.md](rules.md)).

1. Collect the facts: `FW networth`, the steps in next-dollar.md, the prospectus numbers, and the broker and account.
2. Run the numbers:
   - `FW ipo --valuation <values> --revenue-q <quarter> --shares <count> --list-date <date>` (or `--price <low> <high>` with `--shares`) for per-share prices, the multiple and the dates. Add `--net-debt <amount>` for enterprise value to revenue.
   - `FW position <amount> --symbol <ticker> --monthly-spend <amount> --price <first-day price> --below 0 10 20` for the size and a ladder.
3. Recommend:
   - **A size.** Usually 5% of investable assets or less for one new stock, and only from money past the earlier steps.
   - **An entry plan.** No market orders; a ladder of limits below the first-day price over the weeks after listing; the lock-up date marked.
   - **What would change the answer,** as a value: the multiple, price or fund size at which you would say no. For example a multiple far above peers, the user's emergency fund, or a fill at the offer price.
   - Use the user's own numbers. The user decides and places the orders.
4. Say plainly that a new listing can lose most or all of its value, that the user acts at their own risk, and that the money should be money they can afford to lose. End with fw.py's disclaimer line.
