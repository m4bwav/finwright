# Research: finwright

Findings that back [SKILL.md](SKILL.md). Changes they caused are logged in [CHANGELOG.md](CHANGELOG.md); procedural lessons live in [LEARNINGS.md](LEARNINGS.md); test runs and their evidence in [TESTS.md](TESTS.md); schedule and state in `evergreen.json`. Protocol: MAINTENANCE.md.

Topic: Personal net worth tracking for US individuals with an AI agent: bank, 401k, IRA, savings bond (I/EE via Treasury value files), brokerage and liability records; IRS contribution limits; I/EE bond rates; SCF benchmarks; aggregators (SimpleFIN, Plaid, Teller, IBKR Flex, Schwab Trader API); personal-finance MCP servers and AI features (Monarch, Robinhood, Copilot, ChatGPT, Perplexity, Claude Money); security of AI with banking data. Tier `moderate`. Last refresh 2026-10-12; next due 2026-11-11.

The full reports from the first pass live in the repository's [research/](../../research/README.md) (dated 2026-10-12, every claim with a URL). This file holds the claims the skill depends on and the plan for re-checking them.

## Current understanding

- **Method (settled).** Net worth is gross assets minus liabilities, the SCF definition. People disagree on whether to count the home, cars and pensions, so the skill reports total, liquid, investable and after-tax lines and keeps unvested amounts out of the headline. High confidence.
- **Math in scripts (settled).** Published finance QA benchmarks (FinanceBench, FinQA) show LLM arithmetic on financial documents failing often, and running the code in an interpreter fixes much of it. fw.py does every calculation in Decimal. High confidence.
- **Credentials (settled as policy, unsettled in law).** Sharing bank passwords breaches typical bank agreements. Whether Reg E protects transfers made by an agent holding credentials is unsettled; no primary source was found. The skill never handles credentials and never automates logins.
- **Data access (moving).** CFPB 1033 is stayed and being rewritten (at OIRA since 2026-08-06; a final rule likely in 2027). No individual has an enforceable API right. SimpleFIN Bridge ($15/yr) is the cheap read-only bank feed. The Plaid Trial is free for personal use (10 Items) and includes Investments. IBKR Flex is the best unattended broker route. Fidelity has no retail API. Vanguard blocked OFX Direct Connect on 2025-02-20. No 401k recordkeeper gives participants an API. Medium confidence on prices: several vendor pages blocked fetches.
- **Savings bonds (settled, verified live).** TreasuryDirect has no API. The Fiscal Data `v2/accounting/od/sb_value` endpoint returns per-$25 values by series, issue year and month, and redemption month. It covered through 2026-11 on 2026-10-12. fw.py's `bond refresh` was run against it: a $1,000 I bond from 2022-01 came out at $1,226.40 for 2026-10.
- **Time-sensitive numbers (dated in data/rates.json).** 2027 limits (IR-2026-136, Rev. Proc. 2026-24): 401k $25,500, catch-up $8,500, ages 60 to 63 $11,750, IRA $7,500 plus $1,100, HSA $4,500 and $9,000. 2026 limits: 401k $24,500, catch-up $8,000, ages 60 to 63 $11,250, IRA $7,500 plus $1,100 catch-up, HSA $4,400 and $8,750. I bonds: 4.26% for May to Oct 2026 issues and 4.03% for Nov 2025 to Apr 2026, both with 0.90% fixed. EE bonds 2.40%. SCF 2025 median $215.9k. TreasuryDirect's rates page contradicted itself, so trust the dated press releases.
- **Tooling (moving fast).** The big AI vendors now link accounts read-only through Plaid: Perplexity from 2026-04, ChatGPT Personal Finance from 2026-05 (Pro preview), Gemini through Google Wallet. Claude Personal Finance launched 2026-11-05 (US beta, read-only via Plaid; first spotted as "Claude Money" in 2026-09). Monarch's official MCP is the only vendor-run multi-institution personal finance MCP. No personal-finance Claude skill has real adoption, and nothing values TreasuryDirect bonds. That gap is why finwright builds its own.

- **Portfolio care (settled rules, dated withdrawal figure).** Evidence and sources are at the end of [references/portfolio-care.md](references/portfolio-care.md). The bonds-sheltered default holds in the planning literature read, with known exceptions; the Bogleheads wiki page on placement returned HTTP 402 on 2026-11-03 and was not read.

- **Where spare money goes (settled method, moving rates).** The order of priorities and the bond view of mortgage prepayment are stable across sources; the rates that decide a given case (savings, Treasuries, the I bond fixed rate) move weekly or every six months. references/next-dollar.md holds the method, the research file the dated rates. Medium confidence on forum wording (snippets).

- **New listings and single stocks (settled method, moving deals).** Ritter's tables: IPOs bought at the first-day close trailed the market by 20.5% over 3 years (median -25.7%), by 3.3% from the offer price; over 40 times sales they trailed by 58.5%. Lock-ups usually 180 days with a 1% to 3% average drop at expiry. FINRA Rule 5131 bars market orders to buy a new issue before it opens; Rule 2241 sets a 10-day analyst quiet period. FINRA cites 10% of investment assets as the most commonly suggested cap for one stock. Broker IPO programs and their rules change per deal. High confidence on Ritter and the rules, medium on broker pages.

- R-20261205-1 **Rental underwriting (settled method, dated defaults).** HOLD (Chader, Doty, McKissack, McKissack and Papasan, 2013): effective rent = gross less vacancy; NOI = effective rent less expenses (no mortgage); cash flow = NOI less debt service; cap rate on fair market value, not price; cash-on-cash = year-one cash flow / cash in; max offer = value less a 10% discount; lenders count reserves in months of PITI per financed property. Defaults: vacancy 5%, management 10% and maintenance 5% of effective rent (many calculators use gross; fw.py prints its base), leasing half a month a year, insurance 0.5% of value, $15 a month utilities. Dated (2013, US): the dollar allowance, insurance share (storm-state premiums rose a lot since) and the book's example rate and appreciation; no separate capex line. **Upkeep is far above the book's 5% (R-20261222-1):** owners of one-unit rentals report about 30% of rent for repairs, grounds and capital works, close to $2,200 a year + 17% of rent; `rental` prints both. Medium confidence on the other defaults, high on the formulas.

## Open questions

- SimpleFIN Bridge's current price, and whether `extra` carries any holdings (its page timed out).
- The Plaid Trial terms text, and whether Investments reaches the common 401k recordkeepers.
- The Schwab refresh token lifetime, from the official portal.
- The real column headers of broker and 401k exports. The data-routes column map is unverified until a real import confirms it.
- The Bogleheads wiki pages on net worth and personal returns (HTTP 402 to fetches); read them in a browser.
- Claude Personal Finance (launched 2026-11-05, read-only via Plaid): does it cover brokerage and 401k holdings?
- Whether `systemMessage` from a PreToolUse deny is shown in the VS Code extension (the guard's code reaches the user only through it).
- Whether mid-name `*` globs in permission deny rules are case-sensitive.
- Monarch MCP write scopes.

## Search plan

Four tracks; every refresh runs at least one query on each (scope each to the period since the last refresh; add the year). Protocol §4 explains the tracks and how tooling, practice and testing findings are judged.

Subject (the goal and the latest thinking on reaching it):

- `IRS 401k IRA limits <next year>` (irs.gov newsroom; Notice for the year), `HSA limits Rev. Proc. <next year>`
- `I bond rate November <year>` and `I bond rate May <year>` (treasurydirect.gov/news), EE rate in the same release
- `Fiscal Data sb_value latest redemp_period` (query the API: `?sort=-redemp_period&page[size]=1&fields=redemp_period`)
- `I bond fixed rate forecast <month year>` (tipswatch.com), `TIPS vs I bonds <year>`, `pay off mortgage or invest <year>` (bogleheads.org, kitces.com, morningstar.com), `best high yield savings rates <month year>`, Fed H.15 Treasury yields
- `CFPB 1033 personal financial data rights <year>` (consumerfinance.gov, reginfo.gov OIRA status, Federal Register)
- `SimpleFIN Bridge pricing`, `Plaid personal use trial`, `Schwab Trader API individual refresh token`, `IBKR Flex Web Service`
- `Survey of Consumer Finances` (only when a new survey is due, late 2029)

Tooling (skills, plugins, MCP servers, scripts, knowledge graphs built for this subject):

- `path:SKILL.md "net worth" OR "personal finance"` on GitHub code search, sorted by recently updated; `npx skills find "personal finance"` and skills.sh for install counts
- `https://registry.modelcontextprotocol.io/v0/servers?search=finance`, `...?search=bank`, `...?search=budget`; fallback `"personal finance" mcp server site:glama.ai OR site:pulsemcp.com`
- `"personal finance" OR "net worth" skill OR plugin OR "mcp server" <year> site:github.com`; GitHub stars for Monarch, Actual, YNAB, IBKR, Schwab, Copilot, hledger, beanquery, Ghostfolio and Wealthfolio servers
- Vendor watch: Monarch MCP, Robinhood MCP, Copilot Money official MCP, Claude Money, ChatGPT Personal Finance, Perplexity, Gemini
- Most used: skills.sh weekly and 24-hour installs for `finance` (never all-time; exclude meta and installer skills); `anthropics/claude-plugins-official` and `claude-plugins-community` searched for `finance` (record the tier)
- Practitioner test on every candidate: commit in the last 90 days, issues answered, no bundled `*.test.*` or `conftest.py` from an unknown author, author has other work in the area, ships `evals/` or paired results
- Supersession sweep: `"personal finance" mcp deprecated OR archived <year>`; archive flag on every tool already listed (Maybe archived 2025-07; hammem/monarchmoney stale since 2025-11)

Most discussed and the converged thinking (comment volume over points):

- `hn.algolia.com/api/v1/search_by_date?query=personal%20finance%20claude` and `?query=net%20worth%20tracker`
- Reddit RSS (`https://www.reddit.com/r/SUB/search.rss?q=...`) for r/personalfinance, r/Bogleheads, r/financialindependence, r/selfhosted, r/ClaudeAI, at about one request per 30 to 60 seconds

Practice (how others use AI agents on this goal):

- `"claude code" OR "claude" "net worth" OR "my finances" workflow <year>`
- `"export CSV" "ask claude" OR chatgpt finances <year>`; hn.algolia.com `"finances" agent` sorted by date

Safeguards (each refresh): `code.claude.com/docs/en/hooks` and `/permissions` changelog for new decision fields or auto mode rules; MCP spec latest revision (annotations, elicitation); `OWASP agentic top 10 <year>`; `agent payments protocol AP2 OR ACP <year>`; vendor agent-trading controls (Robinhood, Alpaca, Schwab, Monarch); new incidents of agents taking unapproved financial actions.

Testing (how work on this subject is verified):

- Check fw.py against Treasury's own Savings Bond Calculator for one bond each refresh
- `site:arxiv.org financial question answering LLM arithmetic benchmark <year>` (FinanceBench and FinQA successors)
- `XIRR test cases` against a spreadsheet's XIRR on the same flows

Best sources (primary first): irs.gov newsroom, treasurydirect.gov/news, the fiscaldata.treasury.gov API, federalreserve.gov (SCF), consumerfinance.gov and reginfo.gov, vendor docs (Monarch, Plaid, SimpleFIN, IBKR, Schwab), the GitHub API for stars, the MCP registry. Sources that proved noisy or blocked: the bogleheads.org wiki (HTTP 402), Zillow's accuracy page (403), Plaid support (403), SimpleFIN Bridge (timeout), Reddit comment pages (429). SEO "best budgeting app" listicles are noise.

## Findings log

Newest first. One entry per material finding; a quiet refresh gets one entry saying so. `Track` is subject, tooling, practice, or testing.

### R-20270101-2 · 2027-01-01 · The tax year of a side income, and three rules of thumb put to the test
- Summary: order of the year and records from Glen Secor, *Tax Savvy for Small Business* (23rd ed., Nolo 2025), ch. 4, 7, 14, 20; Stephen Fishman, *Deduct It!* (8th ed., Nolo 2012), ch. 3 and 15; Eric Tyson, *Small Business Taxes For Dummies* (4th ed., Wiley 2026), ch. 10; S corporation claims from Secor ch. 9 and M. J. Kohler, *The Tax and Legal Playbook* (2nd ed., 2019), ch. 4. Every limit and date comes from the IRS or the SSA.
- Checked against a reference: the Tax-Calculator of the Policy Simulation Library (6.8.5) on 6,000 random households in both years (wages, a side profit or loss, other income, own deductions). 5,348 could be compared, none was off by more than a dollar; the other 652 are over the income line where the business income deduction needs wages and the kind of work, and there `side-tax` says so. The program has only a forecast for 2027, so its brackets, deduction, wage base and deduction line were set to the published ones first.
- Rule "a small sideline beside a job owes less than $1,000" (Secor ch. 7 names a profit): at that profit it costs $706 to $1,754 in 12 households of 2027, and one of 12 stays under.
- Rule "a third" (Kohler ch. 4) or "70 percent" (Secor ch. 9) as an S corporation salary: with $2,500 of costs and no other job, a third saves from $26,500 of profit, half from $37,500, 70 percent at no profit up to $190,000. The ratio decides the answer, and the IRS names none.
- Errors in the books: self-employment tax without the factor of 92.35 percent, and health insurance said to lower it (Secor ch. 7). Everything Fishman says on entertainment is out of date.
- Cautions: no capital gains rates, no credits but those given, no state tax, one business. The S corporation part agreed with the same program in 1,500 further random cases (2026, none off by more than a dollar).
- Track: subject

### R-20270101-1 · 2027-01-01 · When a refinance pays, and what the last slice of a loan costs
- Summary: Brueggeman and Fisher, *Real Estate Finance and Investments* (14th ed., McGraw-Hill), ch. 6: the cost of the extra money in a bigger loan is the rate at which the difference in payments, and in what is owed at the end, repays the difference in money received; a refinance is an investment of its costs, judged over the time the loan is kept; costs that are borrowed raise the cost of the new loan. The same-money comparison and all counts below are ours.
- Known answers: 80,000 at 12% against 90,000 at 13% over 25 years: 20.57% to the end, 20.83% when repaid after five years, and 23.18% and 24.67% with 1,100 more in fees. `loan-slice` gives all four.
- The book judges a refinance by the return on its costs when the new, lower payment is paid. With a longer new loan that counts a debt paid back later as a gain, so here both loans get the larger payment, and costs paid in cash go into the old loan. Then the sign of the dollars and the new loan's rate with its costs say the same thing: in 2,600 made-up refinances they never disagreed.
- The usual rule against that, for the 1,465 of the 2,600 with a new 360-month loan and a lower payment: median 16 months against 29; more than a year too early in 470, more than a year too late in 27; in 168 the costs are never made up.
- A second calculation with closed formulas, 300 other loans: at most 0.20 dollars apart.
- Cautions: the made-up loans (4.5% to 8.875%, half a year to 15 years old, costs of 1% to 4% of the balance, 0.125 to 2 points lower) are no sample of real offers, so the counts show the direction of the error and not how often it happens. Before tax.
- Track: subject
- Magnitude: 0.2
- Applied: C-20270101-1

### R-20261231-1 · 2026-12-31 · Wrong days in public price files, and what tells them from news
- Summary: Tamer Khraisha, *Financial Data Engineering* (O'Reilly 2024), ch. 5: a misplaced decimal point is a common fault of price data, and rare errors can still move a result; a sample that lost its failures is biased. The checks and all counts are ours.
- Read: seven public collections of daily prices on GitHub, 3,700 files, from US large companies to biotech and thinly traded Indian shares. The rules were set on the first two (505 S&P 500 companies 2013 to 2018, and about 1,000 US names to 2012 with a plain and an adjusted close); the volume rule was added after the third and fourth were seen (78 biotechs, 928 stocks known for large moves); the last two were run after that (463 US files, 767 Indian ones) and changed wording only.
- One day on another level: 15 days in the 505 files, all on five dates and all back the next morning; one stock at half its price reads as 47% volatility instead of 17%. In the older US set 30 days, of which 24 are plain errors (eleven companies at half or two thirds of their price on the same two Mondays) and six are crisis days or thinly traded shares. In the Indian set most were thinly traded, hence "or a stock that hardly trades".
- An overnight jump of more than a third that stays: of 435 splits and spin-offs, 428 came on at most four times the usual trade (in shares or in dollars, whichever is less); of 54 such days in the biotech files, all news by the look of them, three did. In the 505 files the five that were named are two share classes of one split and three spin-offs, not one real loss.
- Lines per collection: 28 of 505 files, 47 of 1,003, 5 of 78, 50 of 463, 64 of 767, and 258 of the 928 large movers.
- With a plain and an adjusted close in one file the drawdown was more than five points off in 324 of 999 files, up to 83 points, since the high was the plain one. Files whose highs are already adjusted for splits are off by dividends only.
- Cautions: whether a day is wrong was judged by eye and by neighbours, not against a second source. An error under 10%, or one that lasts for days, is not seen. That a ticker the user asks about is a survivor is the book's rule; no number here tests it.
- Track: subject
- Sources: plotly/datasets, QuantSoftware/QuantSoftwareToolkit, antoinecarme/TimeSeriesData, willhjw/big_movers, sugia/tradeX, BennyThadikaran/eod2_data on GitHub (read 2026-12-31)
- Magnitude: 0.2
- Applied: C-20261231-1

### R-20261230-1 · 2026-12-30 · What tells that a REIT will cut its dividend
- Summary: Stephanie Krewson-Kelly and R. Brad Thomas, *The Intelligent REIT Investor* (Wiley 2016): judge a REIT by FFO or AFFO, not earnings (p. 137 to 139); a payout over 1.0 is at risk (p. 31); of 128 payers in 2007, 84 cut within two years, and the cutters owed 7.23 times EBITDA against 5.67 (p. 127).
- Own count from the SEC's open data: REITs with more than half their assets in buildings, a dividend and $100 million of assets; a cut is a yearly dividend a share over 5% lower in one of the next two years. 994 company-years, 2012 to 2023, 116, 130 and 97 REITs in three periods. Earnings were below the dividend in 80, 82 and 79% of them, and the cut rates hardly differed (14 against 12%, 34 against 24, 20 against 16). FFO, known for 932 of them, was below it in 23, 21 and 22%, and there 25, 57 and 33% cut, against 10, 27 and 15% where it covered; counting only REITs still listed, only cuts of over 10 or 25%, or a vanished company as a cut leaves it at 1.7 to 2.9 times over all years. The last period was run once, after the rest was set.
- Debt did not repeat the book's gap. As a ranking of who cuts (0.5 is a coin): liabilities over EBITDA 0.56, 0.61 and 0.61; liabilities over gross assets 0.41, 0.57 and 0.56; dividend over FFO 0.62, 0.64 and 0.56; dividend over operating cash flow 0.70, 0.67 and 0.53. Nothing is strong: no single figure makes a dividend safe.
- Taxes: on 864 made-up cases of `FW placement`, taxing the dividend as income less a fifth changed the answer in 6 to 14% of them by bracket (at worst it cost 0.1 of the amount over 30 years in the 22% bracket and 0.3 in the 37% one), so a sentence and no flag.
- Cautions: FFO is computed here from tagged statements and leaves out joint ventures; companies that vanished before the next report are not counted, and some of those were the worst; 2016 to 2020 holds the pandemic; debt due soon and price are not in the test. Fees and exits of non-traded REITs (p. 92 to 95) are the book's word, from 2016. Its sector timing and "yield on cost" were left out: its own table contradicts the first, and the second counts what is past.
- Track: subject
- Sources: https://data.sec.gov/api/xbrl/frames/ and https://data.sec.gov/submissions/ (read 2026-12-30)
- Magnitude: 0.2
- Applied: C-20261230-3

### R-20261222-1 · 2026-12-22 · What owners of one-unit rentals pay for upkeep, against the 5% in `rental`
- Summary: Rental Housing Finance Survey (Census and HUD), public files, one-unit homes let long term, weighted: repairs, grounds and capital works took 30.1, 30.4 and 29.9% of rent in the 2018, 2021 and 2024 surveys (costs of the year before; 409, 299 and 159 homes with every answer). Best simple rule: $2,200 a year + 17% of rent (2023 dollars), fitted on 2018 and 2021, read once on 2024: 6% under in total, within 19% in each quarter of rents. All costs with tax and vacancy: 46 to 52% of rent before capital works, 66 to 72% with them. A hired manager took 8 to 9%.
- Books read: Frank Gallinelli, What Every Real Estate Investor Needs to Know About Cash Flow (updated ed., 2016); J Scott and Dave Meyer, Real Estate by the Numbers (2022, ch. 45: capital works are the line investors underrate). Both give rules of thumb and no survey.
- Cautions: owners' own answers; no year built for one-unit homes in the public files; 19 to 27% skipped the question on capital works and are left out (with them at nothing, 28% of rent). An average over many homes, not one home's bill.
- Track: subject
- Sources: https://www2.census.gov/programs-surveys/rhfs/data/public-use-files/
- Magnitude: 0.5 (a default the script prints was under a fifth of what owners report)
- Applied: C-20261222-3

### R-20261218-1 · 2026-12-18 · Scheduled refresh: 2027 limits, Claude Personal Finance, bond value files (m 0.4)
- Summary: IRS 2027 limits (IR-2026-136, Notice 2026-66, 2026-11-12): 401k $25,500, catch-up $8,500, ages 60-63 $11,750, IRA $7,500 and $1,100 unchanged; HSA 2027 (Rev. Proc. 2026-24) $4,500 and $9,000. rates.json had passed its limits next_change date (2026-11-15). Fiscal Data sb_value now covers redemption months through 2027-05. Tooling: Claude Personal Finance launched 2026-11-05 as a US beta, read-only through Plaid, bank and card data (investments not stated). CFPB 1033: still at OIRA since 2026-08-06, nothing newer found. Practice and testing: nothing new.
- Sources: https://www.irs.gov/newsroom/401k-limit-increases-to-25500-for-2027-ira-limit-remains-7500, https://www.irs.gov/pub/irs-drop/rp-26-24.pdf, https://plaid.com/blog/plaid-anthropic-financial-insights-in-claude/, https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/sb_value
- Magnitude: 0.4
- Applied: C-20261218-1

### R-20261017-1 · 2026-10-17 · Buying a new listing: returns, lock-ups, retail access, first-day rules, concentration
- Summary: Ritter's 2026 files: first-day return 19.0% average and 7.0% median (1980 to 2025), tech 31.2%; three-year returns from the first-day close -20.5% against the market (median -25.7%, about 60% lost money), from the offer price -3.3%; sales of $1B or more -2.1%; over 40 times sales -58.5%, under 5 times -1.3%. Lock-ups 180 days, -1.5% three-day abnormal return at expiry (Field and Hanka 2001). FINRA 2241 quiet period 10 days (not 25). FINRA 5131 bars market orders to buy a new issue before trading and defines a flip as a sale within 30 days; 5130 restricted persons. Fidelity, Robinhood, SoFi and E*TRADE retail IPO rules. FINRA's 10% single-stock rule of thumb. Vanguard: a lump sum beats 12-month staging two-thirds of the time. SEC and FINRA pre-IPO warnings; companies void unauthorized transfers. A large 2026 IPO peaked four days after listing and fell back to its offer price within six weeks (secondary sources).
- Track: subject, practice
- Sources: research/2026-10-17-ipo-buying.md
- Magnitude: 0.4 (new job; nothing in the skill contradicted)
- Applied: C-20261017-1

### R-20261015-1 · 2026-10-15 · Where the next dollar goes: mortgage prepayment, I bonds, cash, investing
- Summary: the planners' order (emergency fund, match, high-rate debt, full emergency fund, HSA and IRA, then a choice among taxable investing, low-rate mortgage prepayment and safe bonds) is the same in the Bogleheads wiki, the r/personalfinance flowchart and Vanguard's 2026 paper. Prepayment is a risk-free, usually tax-free bond at the loan rate and is compared with after-tax safe yields; a partial prepayment frees no cash flow until payoff, escrow goes on, and the forum middle path saves toward one lump payoff. I bonds: the fixed rate lasts 30 years; a forecast rise in the fixed rate (Tipswatch, 2026-10-14: at least 1.30% from 2026-11-01 against 0.90%) means waiting for November beats an October purchase; TIPS are preferred while the 5-year TIPS real yield (2.67%) far exceeds the fixed rate. Safe yields in mid-October 2026: 1-year Treasury 4.48%, 5-year 5.00%, best savings about 4.3%, national average savings 0.37%. Several sites refused fetches (Bogleheads 402, Reddit, Morningstar, White Coat Investor 403); their wording is from search snippets and marked so.
- Track: subject, practice
- Sources: research/2026-10-15-next-dollar-literature.md
- Magnitude: 0.4 (new job; nothing in the skill contradicted)
- Applied: C-20261015-1

### R-20261012-6 · 2026-10-12 · Safeguards against consequential actions
- Summary: A plugin can ship hooks but not permission rules, so deny, ask, hard_deny and disableBypassPermissionsMode must go in user or managed settings. Rules are evaluated deny, then ask, then allow; deny holds in every mode. PreToolUse fields are `tool_name`, `tool_input`, `permission_mode` and `mcp_server`. Output is `hookSpecificOutput.permissionDecision` (allow, deny, ask, defer). Exit 2 blocks. `onFailure: block` needs 2.1.295 or later. UserPromptSubmit fires only on text the user submits, which is what makes a typed confirmation trustworthy. Auto mode misses about 17% of overeager actions and has no default rule for trades. MCP spec 2026-07-28: annotations are untrusted, payments and credentials must use URL-mode elicitation, human in the loop is a SHOULD. AP2 (signed mandates, moved to FIDO), ACP, Stripe restricted keys and approval rules, Robinhood's separate agent account. OWASP LLM06 and the Agentic Top 10 (Dec 2025). NIST CAISI: 57% to 80% attack success with retries. 93% of permission prompts are approved.
- Track: subject, tooling, testing
- Sources: https://code.claude.com/docs/en/hooks, https://code.claude.com/docs/en/permissions, https://code.claude.com/docs/en/plugins-reference, https://modelcontextprotocol.io/specification (full list in research/2026-10-12-consequential-action-safeguards.md)
- Magnitude: 0.6 (new safety layer)
- Applied: C-20261012-2

### R-20261012-5 · 2026-10-12 · Treasury savings bond values API verified live
- Summary: `https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/sb_value` with `filter=series_cd:eq:I,redemp_period:eq:2026-10` returns one row per issue year, with per-$25 amounts for each issue month. `0.00` means inside the 12-month hold and `null` means not yet issued. The latest `redemp_period` was 2026-11. fw.py `bond refresh` and `bond value` were run against it.
- Track: testing
- Sources: https://fiscaldata.treasury.gov/datasets/savings-bond-value-files/
- Magnitude: n/a (initial)
- Applied: C-20261012-1

### R-20261012-4 · 2026-10-12 · Method, 2026 numbers and security rules
- Summary: SCF definition and 2025 medians; the 2026 IRS, HSA and savings bond limits; the I and EE rates by issue period; bond, TIPS and 401k fee rules; XIRR vs TWR; 5/25 bands; Anthropic retention; credential liability; OWASP LLM01; FinanceBench and FinQA. This became `references/rules.md`, `references/valuation.md` and `data/rates.json`.
- Track: subject, testing
- Sources: https://www.federalreserve.gov/publications/files/scf26.pdf, https://www.irs.gov/newsroom/401k-limit-increases-to-24500-for-2026-ira-limit-increases-to-7500, https://treasurydirect.gov/news/2026/release-05-01-rates/, https://code.claude.com/docs/en/data-usage (full list in research/2026-10-12-method-rules-and-security.md)
- Magnitude: n/a (initial)
- Applied: C-20261012-1

### R-20261012-3 · 2026-10-12 · Data access routes
- Summary: aggregators for individuals (SimpleFIN, the Plaid Trial, Teller); CFPB 1033 stayed; OFX Direct Connect nearly gone; broker APIs (IBKR Flex, the Schwab Individual tier); no 401k participant APIs; CIT funds have no public price; price-data free tiers (Tiingo is best documented). This became `references/data-routes.md`.
- Track: subject
- Sources: research/2026-10-12-data-access-routes.md
- Magnitude: n/a (initial)
- Applied: C-20261012-1

### R-20261012-2 · 2026-10-12 · Net worth trackers
- Summary: commercial apps (Empower, Monarch, Copilot, Kubera, ProjectionLab, Boldin, Tiller), open-source ones with star counts, spreadsheet practice, and 12 patterns to copy (snapshot ledger, tax-treatment taxonomy, manual-asset staleness, TWR plus XIRR, fee analyzer, no single aggregator, export to Beancount or hledger, restricted view).
- Track: tooling, practice
- Sources: research/2026-10-12-net-worth-trackers.md
- Magnitude: n/a (initial)
- Applied: C-20261012-1

### R-20261012-1 · 2026-10-12 · AI tools and MCP landscape
- Summary: vendor MCPs (Monarch, Robinhood, Copilot waitlist, Public, Alpaca); community servers by stars; the big vendors' Plaid-backed account linking; anthropics/financial-services is professional only; no adopted personal-finance skill; nothing covers TreasuryDirect. This became `references/landscape.md` and the decision to build fw.py.
- Track: tooling, practice
- Sources: research/2026-10-12-ai-tools-and-mcp-landscape.md
- Magnitude: n/a (initial)
- Applied: C-20261012-1

### R-20261220-1 · 2026-12-20 · Do Tax Deferred Accounts Improve Lifecycle Savings? Experimental Evidence
- Summary: Tax-deferred accounts raise retirement wealth mainly because the savings decision comes before the consumption decision; a tax calculator barely helps. For finwright: set the retirement contribution first in any budget plan.
- Track: subject
- Sources: https://doi.org/10.1162/rest_a_01475
- Magnitude: minor
- Applied: none (note from the institutions backfill, technique-harvest candidates/inst-2026-backfill-b3-keepers.json)
