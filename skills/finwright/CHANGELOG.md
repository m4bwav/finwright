# Changelog: finwright

Every change to [SKILL.md](SKILL.md) and its companions, newest first, each with the reason. Reasons cite findings in [RESEARCH.md](RESEARCH.md) (`R-`), lessons in [LEARNINGS.md](LEARNINGS.md) (`L-`), and test runs in [TESTS.md](TESTS.md) (`T-`). State in `evergreen.json`. Protocol: MAINTENANCE.md.

Entry shape: `### C-YYYYMMDD-n · date · one-line summary`, then `because:` (IDs or "user request"), `files:` (file and section), and a sentence on what changed. Cite section headings, not line numbers.

### C-20270101-3 · 2027-01-01 · `side-tax`: what a side income costs, the quarterly payments, and when an S corporation pays (0.21.0)
- because: R-20270101-2. The page on side income told the user what the rules are and left every sum to them.
- files: scripts/fw_side.py (new), scripts/fw.py (registers it), data/rates.json (`income_tax` 2026 and 2027, `next_change`), references/self-employed.md (The tax year in order, What to set aside, An S corporation, Sources), SKILL.md (Side or self-employed income), AGENTS.md, README.md, tests/test_fw.py (SideTaxTests), version files
- Federal tax with and without the side profit, its share of the profit, the smaller of the two penalty targets, four dates with weekends and holidays, the same sum as extra withholding, and an S corporation with the user's own salary and costs. It refuses a year without brackets.
- Triggers unchanged, so evals were not re-run.
- The check before the merge asked two local models for the command from plain questions. Three of the four commands they wrote filled in `--prior-tax 0 --prior-agi 0`, and the answer was "no payments needed". So: two zeros are read as "not known", beside wages a missing `--withheld` gives no payments, zero withheld gets a warning, and SKILL.md says what to ask first. Withholding that is too high or too low for the job alone now changes what is left to set aside; an S corporation salary of zero and `--paychecks` for a year that is over are refused.

### C-20270101-2 · 2027-01-01 · The protection checklist asks about the home itself (0.20.1)
- because: Cheryl Mendelson, *Home Comforts*, ch. 71, asks it and the checklist did not; the three points were read at the source in the NAIC's guide for homeowners.
- files: references/protection.md (Insurance questions, question 5; the estate questions move up by one), version files
- Dwelling limit against the cost to rebuild, flood cover, and a list of belongings kept outside the house.

### C-20270101-1 · 2027-01-01 · Is a refinance worth it, and what the last slice of a bigger loan costs (0.20.0)
- because: R-20270101-1. `mortgage` knew one loan only, and the rule people use (costs divided by the lower payment) says yes too early.
- files: scripts/fw.py (`refinance`, `loan_path`, `loan_cost`, `held_months`, `cmd_loan_slice`, options of `mortgage`), SKILL.md (Where the next dollar goes), references/next-dollar.md (Refinancing, and borrowing more), tests/test_fw.py, version files
- `mortgage --refi-rate --refi-term --refi-costs [--roll-costs] [--move-in]`: the month from which the new loan is ahead with the same money paid on both, dollars ahead or behind by the month the loan ends, and its rate with the costs in it.
- New `loan-slice`: the yearly cost of only the extra dollars when the bigger loan has the higher rate, with points and mortgage insurance.
- `mortgage` without the new options prints what it printed before.

### C-20261231-1 · 2026-12-31 · `market` names the days that may hold a wrong price (0.19.6)
- because: R-20261231-1. A file with one close of half its value showed a volatility of 47% instead of 17%, and nothing said so.
- files: scripts/fw_markets.py (`odd_days`, `warn_odd`, `read_prices`, `cmd_stats`, `cmd_bounce`, `cmd_range`), references/markets.md (Getting prices, How to answer), tests/test_fw.py (OddDaysTest), version files
- `stats`, `bounce` and `range` print a line for a day that stands apart and is back the next morning, a close outside its own high and low, and an overnight jump without heavy trade; `stats` also for a file high or low far from its day, and with the volatility without the wrong days. The numbers themselves are unchanged.
- With `close` and `adj close` in one file, the close came from the adjusted column and the high from the plain one, so an old split or years of dividends read as a fall. Now open, high and low follow the adjusted close.
- A file downloaded from Nasdaq (`Close/Last`, dollar signs) is read; before it was refused. A price of `Infinity` is refused with its row; before it ended in a traceback.

### C-20261230-3 · 2026-12-30 · Property companies: FFO, not earnings, and what a private property deal needs asked (0.19.5)
- because: R-20261230-1; new-listings.md had a method for banks, cyclical, declining and research-heavy firms and none for a REIT, whose earnings look too small for its dividend four years in five.
- files: references/new-listings.md (A value of your own), references/portfolio-care.md (Rough order), version files
- Two bullets and a sentence, no code. The book ranks debt first; our own count did not bear that out, so the page says so.

### C-20261230-2 · 2026-12-30 · `market fetch` checks the seam between two pulls (0.19.4)
- because: a 4-for-1 split between two pulls left cached prices of 200 before new ones of 50, and nothing said so: `stats` then showed a drawdown of -82.8% instead of -31.1%. A ticker that had passed to another company made one file of the two. That a source rewrites its past after a split, and that tickers change hands, are from Khraisha, *Financial Data Engineering*, ch. 3 and 9; the check itself is ours.
- files: scripts/fw_markets.py (`seam`, `join_prices`, `cmd_fetch`), references/markets.md (Commands), tests/test_fw.py (MarketFetchTest), version files
- The days that both pulls hold are compared. The same prices: joined as before. One steady ratio over five shared days or more: the cached days are multiplied by it, and a line says so. Anything else is refused, nothing is written, and the message names the dates to pull. So a pull that only starts after the last cached day is now refused too.
- Cached days after the pull are kept; they used to be dropped without a word. `--replace` works on a file that cannot be read.
- 600 made-up tickers, two pulls each: before, 347 files were wrong without a warning (splits, dividends, another company). Now none is, apart from two where prices of 0.30 rounded to the cent leave 2%; 260 pulls were refused, 29 of them clean ones without a shared day.

### C-20261230-1 · 2026-12-30 · A young account gets a return, and zero has no minus sign (0.19.3)
- because: `returns` stopped with "XIRR has no solution" for an account of a few weeks that had done well, since 5% in a week is more than 1000% a year, and the time-weighted return was not printed either. Under a year the XIRR was annualised, against the convention in references/valuation.md. An amount or percentage that rounds to nothing from below was printed as `$-0.00` and `-0.00%`. The comparison with an outside reference (the example in Excel's XIRR documentation, 37.34%) and the look for a negative zero are ideas from the evals of marketcalls/openalgo; its code was not read (harvest item oa-return-references).
- files: scripts/fw.py (`fmt`, `pct`, `xirr`, `cmd_returns`), scripts/fw_markets.py (`pc`), references/valuation.md (Returns), tests/test_fw.py, version files
- With less than a year of records the money-weighted return is the figure for the days recorded, and says so. Records of a single day are refused with the reason. A year or more prints as before.
- From an independent check of this change: an account that is worth nothing now is -100%, not an error, and gains up to 10,000% are found. When an overdrawn balance allows two answers, the one nearest to no return is given. An opening balance corrected on the same day counts with its last value. Known and unchanged: a deposit dated on the day of the opening balance is taken to be in that balance already.

### C-20261229-1 · 2026-12-29 · Records survive a spreadsheet, an editor and a crash (0.19.2)
- because: the README says that the records can be opened in a spreadsheet, and that could cost them. With a column the user had added, `account update` ended in an error after it had emptied `accounts.csv`. A new line was glued to the last one when the file had no line end there, and it went into the wrong columns when they stood in another order. After "CSV UTF-8" from Excel (a byte order mark) every command stopped with `KeyError`, and `mail sender` lost all earlier senders. Found with testwright `badfile`, nine commands on damaged copies of the file each one uses: 10 cases that spoiled or lost data, now none
- files: scripts/fw.py (`read_table`, `write_table`, `append_rows`, `write_text`, `read_json`, `main`), scripts/fw_import.py (cmd_import_balances, cmd_monarch_map), scripts/fw_goals.py, scripts/fw_mail.py, tests/test_fw.py (DamagedRecords), version files
- Added columns stay, their order does not matter, a byte order mark is read. A file with a missing column, a line cut off, too many values or another encoding stops the command with the file and the line, and nothing is written. Files are replaced in one step, so a crash leaves the old one. `import balances` records all lines or none. A file that Excel holds open is named in one line.
- The check of this change found four more, repaired here: `monarch map`, `mail sender` and `mail scan` still dropped an added column; two columns with the same name or none kept only the last value; two commands at once shared one temporary file, and one of them could end in an error; `import balances` read an unquoted `1,234.56` as 1.

### C-20261222-4 · 2026-12-22 · A damaged tab record denies page actions (0.19.1)
- because: the guard read a damaged `tabs.json` as empty, so page actions passed on every tab, and the next navigation saved over the file
- files: hooks/fw_guard.py (load_tabs, restart_tabs, take_turn, guard_chrome), tests/test_fw_guard.py, references/safeguards.md (Known limits of the guard), version files
- Page actions are denied on each tab until the guard has recorded that tab again. The damaged file is kept as `tabs.json.damaged-<time>`, and parallel navigations take turns.

### C-20261222-3 · 2026-12-22 · `rental` prints the year at the upkeep owners report (0.19.0)
- because: R-20261222-1
- files: scripts/fw_rental.py (SURVEY_UPKEEP, cmd_rental, `--maintenance` help), SKILL.md (Buying a rental), RESEARCH.md, tests/test_fw.py (RentalTests), version files
- The default maintenance line, 5% of effective rent, has no roof, furnace or kitchen in it. Owners of one-unit rentals report about 30% of rent for all upkeep. `rental` now adds two lines under the cash flow: that upkeep in dollars, and the NOI, cash flow and cap rate at it, with the `--maintenance` value that puts it in every line. The defaults and all earlier lines are unchanged.
- A house at 250,000 let at 0.8% of its price a month, 7% loan: before, cash flow -64.11 a month; now also -492.44 at the upkeep owners report. A deal not used while building (315,000, own maintenance 8%) agrees with a calculation by hand to the cent.

### C-20261222-2 · 2026-12-22 · The help explains every command (0.18.2)
- because: `fw.py --help` listed 16 of its 63 commands without a word on what they do, and the wiki takes its command list from that help
- files: scripts/fw.py, scripts/fw_goals.py, tests/test_fw.py (HelpText), version files
- A test fails when a command has no line in the help.

### C-20261222-1 · 2026-12-22 · The description fits every agent; one version number everywhere (0.18.1)
- because: Copilot CLI drops a skill whose description is over 1,024 characters (the limit of the Agent Skills format) and Codex cuts it there, so the skill was missing in one agent and lost its last triggers in the other (https://docs.nvidia.com/skills/skillevaluator/harness-check)
- files: SKILL.md (description), scripts/fw.py (VERSION), tests/test_fw.py (SkillHeader), version files
- The description went from 1533 to 1022 characters and keeps its triggers.
- `fw.py` still called itself 0.17.0 in version 0.18.0. A test now holds the five places equal.

### C-20261218-1 · 2026-12-18 · 2027 contribution limits; Claude Personal Finance in the landscape
- because: R-20261218-1
- files: data/rates.json (limits 2027, next_change), references/landscape.md (Big AI vendors; Watch list)
- `fw.py limits --year 2027` now answers; the 415(c) figure is left out until read from Notice 2026-66. The landscape lists Claude Personal Finance as launched and read-only.

### C-20261214-1 · 2026-12-14 · `market bounce` gives each share a 95% range and calls a coin flip unless the range leaves out the any-day share (0.18.1)
- because: hit rates were printed without a range (https://github.com/ferall57/BIST100-Hybrid-AI-Quant reports them with a Wilson interval). On synthetic files the old ten-points-from-50% rule named a pattern in 14.0% of no-edge cases (21.0% held out), the new rule in 3.3% (5.5%), with a real next-day bounce still found in 193 of 200 files
- files: scripts/fw_markets.py (`wilson`, `bounce` gains `range` and `differs`, output lines), references/markets.md (Commands, How to answer step 2), tests/test_fw.py (MarketsTest)
- A share far from 50% on a few dozen drops was read as a pattern. Each share now carries its 95% Wilson range, and the call compares it with the stock's own any-day share, not with 50%.

### C-20261212-1 · 2026-12-12 · `rental` checks the stated rent against the leases and debt service coverage (0.18.0)
- because: book harvest (Ken McElroy, The Advanced Guide to Real Estate Investing, ch. 4, 7, 8)
- files: scripts/fw_rental.py (`--lease-rent`, `--min-dscr`), SKILL.md (Buying a rental), tests/test_fw.py (RentalTests), version files
- `rental` trusted one rent figure. Now it nets the signed leases against the seller's stated rent (loss to lease, NOI and cash flow on the leases, the gap valued at the cap rate) and prints debt service coverage against a lender minimum. Held-out deal (350,000, stated 2,800, leases 2,500): before, one positive-looking line set; after, cash flow on the leases -430.43 a month, coverage 0.88 below 1.25, gap worth 55,133.70.

### C-20261205-1 · 2026-12-05 · `rental` underwrites a rental purchase (0.17.0)
- because: book harvest (Chader, Doty, McKissack, McKissack and Papasan, HOLD: How to Find, Buy, and Rent Houses for Wealth, ch. 5-9, 13); R-20261205-1
- files: scripts/fw_rental.py (new; every numeric flag bounded and finite, a rate under 1 warns), scripts/fw.py (registers it), SKILL.md (Other jobs), AGENTS.md, tests/test_fw.py (RentalTests), version files
- finwright tracked a home but could not say whether a rental would pay. Now one pipeline prints effective rent, seven expense lines with their bases, NOI, payment, cash flow, cap rate on value, the 1% screen, cash-on-cash with and without repairs, year-one total return, 15 vs 30 years, max offer and lender reserves. Held-out deal: 0 of 6 checks before, 6 of 6 after.

### C-20261204-1 · 2026-12-04 · After-tax estimate taxes unrealized gains on taxable accounts and the home when a basis is set (0.16.0)
- because: book harvest (Han & MacFarland, The Book on Tax Strategies for the Savvy Real Estate Investor, ch. 24, 27: gain is figured on basis; home exclusion per IRS Pub 523)
- files: scripts/fw.py (networth, config set), SKILL.md (step 3), tests/test_fw.py (test_after_tax_gains)
- Taxable accounts had no tax haircut at all; now they do when taxable_basis is set, and a warning says so when it is not. Household fixture: 183,500 before, 180,500 after.

### C-20261128-1 · 2026-11-28 · Description names a price CSV and bounce-after-a-drop questions (0.15.4)
because: T-20261128-1 (outcome-4 skipped the skill in 3 of 3 runs when the user handed over a price CSV for a stock they did not say they held)
files: SKILL.md (description: "asks about a stock's moves (a price CSV, 'will it bounce after a drop'), or tax on selling shares they hold"; three small trims elsewhere to stay under the listing cut-off), version files. Description 1,533 characters. outcome-4 now 3/3; trigger-9 unchanged at 1/3 (L-023).

### C-20261127-4 · 2026-11-27 · Trigger eval runner refuses to score a session without finwright; EVAL_PLUGIN_DIR (0.15.3)
because: market evals 2026-11-27 scored 0 of 4 twice while the installed plugin was disabled (parked), which read as a description failure
files: tools/run_trigger_evals.py (init-event check, exit 3; EVAL_PLUGIN_DIR passes --plugin-dir), version files. Checked by hand both ways (exit 3 without, a normal run with); the runner needs a live agent CLI, so it has no unit test.

### C-20261127-3 · 2026-11-27 · Description names questions about a held stock (0.15.2)
because: market evals 2026-11-27, trigger-8 and trigger-9 fired 0 of 4 runs (the model answered from its own knowledge; the description named IPOs and new buys but not a stock already held, bounces or wash sales); decoy-3 passed 2 of 2
files: SKILL.md (description: adds 'will it bounce Monday', 'sell at a loss and buy back', wash sales; drops three example phrases already covered elsewhere in it), version files. Description 1,507 characters.

### C-20261127-2 · 2026-11-27 · 2026 long-term capital gains brackets from the IRS source; market sale shows them (0.15.1)
because: research/2026-11-21-market-data-and-base-rates.md (brackets had only a secondary source); IRS Rev. Proc. 2025-32 section 3.03 read 2026-11-27
files: data/rates.json (capital_gains, 2026), scripts/fw_markets.py (long_rate_line, cmd_sale), tests/test_fw.py (test_sale_holding_period_and_wash), version files. A long-term sale prints the sale year's 0% and 15% thresholds by filing status and the 3.8% NIIT line; a year with no entry says so instead of guessing.

### C-20261127-1 · 2026-11-27 · market fetch: daily prices from Tiingo with the user's own key (0.15.0)
because: user request (maintainer's answer on the stock analysis decision page: Tiingo, each user's own free key in the OS keyring; keep it inside finwright; advice wording as built); research/2026-11-21-market-data-and-base-rates.md (Tiingo)
files: scripts/fw_markets.py (fetch_tiingo, tiingo_key, write_prices, market fetch and market key), scripts/fw.py (docstring: two network calls), tests/test_fw.py (MarketFetchTest, three tests with a fake opener, no network), references/markets.md (Getting prices), SKILL.md (Other jobs), version files. A read-only GET; the key travels in the Authorization header, never the URL or a file; the optional keyring package is imported only inside the key functions. Not built: 2026 long-term rate brackets in data/rates.json.

### C-20261121-2 · 2026-11-21 · Market numbers for one ticker: stats, bounce base rates, bootstrap range, sale tax facts (0.14.0)
because: user request (questions like "will it bounce Monday after an after-hours drop" answered with counts instead of guesses); research/2026-11-21-market-data-and-base-rates.md
files: scripts/fw_markets.py (new: market stats, bounce, range, sale), scripts/fw.py (parser hook, two lines), tests/test_fw.py (MarketsTest, five tests on an invented ticker), references/markets.md (new), SKILL.md (Other jobs, References), evals/evals.json (trigger-8, trigger-9, decoy-3, outcome-4), AGENTS.md, version files. Offline only: the user supplies the price CSV. Not built: a fetch command (the source and the network call wait on the maintainer), 2026 long-term rate brackets in data/rates.json (secondary source only so far).

### C-20261121-1 · 2026-11-21 · Risk as odds and amounts, break-even in compare and mortgage, no valuation timing (0.13.1)
because: user request (book distillation, Hubbard *How to Measure Anything* ch. 4 and 6; Silver *The Signal and the Noise* ch. 11); book rules, unverified by any outside check
files: scripts/fw.py (cmd_compare, cmd_mortgage break-even lines), tests/test_fw.py (test_compare_and_mortgage_print_break_even), references/rules.md (rule 17), references/next-dollar.md (Goals and risk, Investing, How to answer), references/new-listings.md (How to answer), version files. Failure codes `ordinal-risk`, `no-flip-value`, `valuation-timing`.

### C-20261119-1 · 2026-11-19 · Valuation by kind of company: normalize and distress commands, sector rules, error band (0.13.0)
because: user request (book distillation, *The Little Book of Valuation* by Aswath Damodaran, 2011, ch. 1, 3, 7 to 11); book rules, unverified by any outside check
files: scripts/fw.py (normalize, distress), tests/test_fw.py (test_normalize_and_distress), references/new-listings.md (A value of your own), references/portfolio-care.md (Reviewing holdings), version files. Not built: a terminal-growth guard (no fw.py command takes a growth rate), dated worked figures.

### C-20261117-2 · 2026-11-17 · Goals with a seeded Monte Carlo check; essential goals in safe assets; risk in the user's dollars (0.12.0)
because: user request (book distillation, *FinTech Innovation* by Paolo Sironi, 2016, ch. 6 and 7.4); class rules and the 70% and five-year flags are book rules or our numbers, unverified by any outside check
files: scripts/fw_goals.py (new: goal add, list, check), scripts/fw.py (parser hook), tests/test_fw.py (three goal tests), references/next-dollar.md (Goals and risk), SKILL.md (Other jobs), AGENTS.md, version files. The check states its return and volatility assumptions (ours, real, overridable with --assume). Not built: the book's industry chapters, scenario optimisation and tax-loss content (already covered in portfolio-care.md).

### C-20261117-1 · 2026-11-17 · Decision habits from two books: premortem, luck or skill, behaviour questions, alternative named (0.11.5)
because: user request (book distillation, *Thinking in Bets* by Annie Duke and *The Psychology of Money* by Morgan Housel); book rules, unverified by any fw.py check
files: references/portfolio-care.md (Selling at a loss, Before a sale or a switch, Before a large move), references/new-listings.md (first-day ladder, young-company range), references/next-dollar.md (How to answer), references/rules.md (rule 15), version files. Not built: a decision-log note type and an fw.py stress line (recorded as ideas only; no code change).

### C-20261113-2 · 2026-11-13 · Optional insurance and estate checklist (0.11.4)
because: user request (maintainer ruled "add it as optional" on the scope call left open in C-20261113-1; *The Bogleheads' Guide to Investing*, ch. 21-22)
files: references/protection.md (new), SKILL.md (Other jobs, References), version files. Questions only, opt-in, routed to professionals; no dated book figures and no fw.py change.

### C-20261113-1 · 2026-11-13 · Bogleheads' Guide follow-ups: step zero, fund months, I bonds vs TIPS, holdings warnings, sale questions (0.11.3)
because: user request (book distillation, *The Bogleheads' Guide to Investing*, 2nd ed., 2014); book rules, unverified by any fw.py check
files: references/next-dollar.md (Step zero, Ask these, I bonds), references/portfolio-care.md (Reviewing holdings, Before a sale or a switch, Claims not to repeat), SKILL.md (step 4), version files. No dated book figures; the deductibility claim corrected from IRS Publication 936. Not built: a savings-rate target command and an insurance and estate checklist (scope call for the maintainer).

### C-20261105-2 · 2026-11-05 · Self-employed and side income reference
because: user request (book distillation, Lasser's Small Business Taxes 2024)
files: references/self-employed.md, SKILL.md (routing). Hobby or business, set-asides and plans, with the book's dated rules corrected from later sources.

### C-20261105-1 · 2026-11-05 · Reading a company's statements before valuing it (0.11.1)
- because: pre-approved book distillation of *Accounting: What the Numbers Mean* (Marshall, McManus, Viele, 10th ed., 2014): the single-stock guide valued a company but never said how to read its statements.
- files: references/new-listings.md (Reading the statements)
- Added the checks: trends over single ratios, revenue policy, profit against operating cash, early warnings, funding gaps, flattered cash flow, non-GAAP reconciliations, diluted EPS and debt. Figures checked outside the book: COSO's 61% of 347 cases; the 2022 SEC staff guidance; ASU 2015-01. No ratio rules of thumb, by the book's own warning that they are not empirical.

### C-20261104-1 · 2026-11-04 · Say what `redact` leaves in
- because: pre-approved book distillation of *Privacy and Security for Large Language Models* (Lin, 2026): masked text needs a reidentification check.
- files: SKILL.md (redacting a file)
- No code change. The line now names what is masked, as REDACTIONS in fw.py defines it, and what is not.

### C-20261103-2 · 2026-11-03 · Portfolio care: placement, tax-loss sales, rebalancing moves, windfalls, withdrawals; `placement` (0.11.0)
- because: pre-approved book distillation of *The Bogleheads' Guide to Investing* (2nd ed., 2014); the skill flagged drift and fees but said nothing on what to do next
- files: references/portfolio-care.md (new), references/next-dollar.md (Investing), SKILL.md, RESEARCH.md, scripts/fw.py (cmd_placement), tests/test_fw.py, version files
- Book claims were checked before use: wash sale, withdrawal rate and the 93.6% allocation figure are corrected in the reference. fw.py stays yellow on the size budget (about 1,570 lines).

### C-20261103-1 · 2026-11-03 · A value of your own: Damodaran's method, `forward-value`, `ipo --net-debt` (0.10.0)
- because: pre-approved book distillation of *The Little Book of Valuation*; new-listings.md had evidence on returns but no way to form a value
- files: references/new-listings.md (A value of your own, How to answer), scripts/fw.py (cmd_forward_value, cmd_ipo), tests/test_fw.py, plugin.json, .claude-plugin/plugin.json, evergreen.json, SKILL.md (version)
- Adds the intrinsic and relative distinction, four checks on a multiple, the forward method and a warning from the book's own example. The 40x flag stays on market value, because Ritter's data use it.

### C-20261101-1 · 2026-11-01 · Savings bond rates for November 2026 to April 2027 (0.9.3)
- because: fw.py check flagged the 2026-11-01 rate reset
- files: data/rates.json (savings_bond_rates, next_change), tests/test_fw.py (test_check_flags_rates_after_change_date, test_compare_after_tax), plugin.json, .claude-plugin/plugin.json, evergreen.json, SKILL.md (version), scripts/fw.py (version)
- I bonds 5.51% (fixed 1.40%, semiannual inflation 2.04%) and EE bonds 2.90%, both from TreasuryDirect; next change 2027-05-01. The two tests no longer hard-code the old rate date or assume the I bond ranks below 3.875%. Releases C-20261030-1 too.

### C-20261030-1 · 2026-10-30 · Guard: "withdraw" on a web page needs money nearby
- because: user request (the guard blocked withdrawing a plugin directory submission)
- files: hooks/fw_guard.py (MONEY_CONTEXT, guard_chrome), tests/test_fw_guard.py (test_browser_withdraw_needs_money_context)
- A browser action that says "withdraw" is gated only when the same input names money (a dollar amount, funds, cash, an account, savings, an IRA, shares, crypto and the like). Bank and broker sites stay blocked outright. Released in 0.9.3.

### C-20261021-3 · 2026-10-21 · Record names: repeat the date strip, drop filler words
- because: L-014 (after 0.9.1 the real report still showed labels such as "Name 2022-04" from "Name 2022-04 to 2023-05", "Name again", and "none" or "not named" as institutions)
- files: scripts/fw_mail.py (record_names), tests, plugin.json, .claude-plugin/plugin.json, evergreen.json, SKILL.md (version), scripts/fw.py (version)
- The date and note strip now repeats until nothing changes and also removes a trailing "again", "later" or "briefly"; "none", "unknown", "n/a" and "not named" are never used as names. Version 0.9.2.

### C-20261021-2 · 2026-10-21 · Mail folders read read-only in one pass; `account update`; dates stripped from record names
- because: L-015, L-014 (labels such as "Name 2019-2024" from a recordkeeper history), L-016, user request (sweep three more mailboxes from a desktop mail client and update the records to match)
- files: scripts/fw_mail.py (`mbox_raw`, record_names), scripts/fw.py (`account update`, version), references/inbox-sweep.md (mail client folders, rescans, account update, balance series), tests, plugin.json, .claude-plugin/plugin.json, evergreen.json, SKILL.md (version)
- mbox files are now read by a read-only single pass instead of `mailbox.mbox`, which opened them for writing and indexed them first; a mail client's live folder files are safe to scan, and multi-gigabyte folders take about a minute each. `fw.py account update <id>` changes an account's name, type, institution or last 4 and appends dated notes (`--note`), for a plan that moved recordkeepers. Record names lose trailing dates and date phrases before mail matching. The reference adds where a desktop client keeps its folders, how to tell a download has finished, and reading a series of balance mails. Version 0.9.1.

### C-20261021-1 · 2026-10-21 · Inbox sweep: fw.py mail scan, sender and report; inbox-sweep reference
- because: user request (read several mailboxes and track every retirement account mention, which account is where and for which job; "others might want someone to sort their financial situation out of their inbox"), web checks 2026-10-21 (Gmail's POP fetch and Gmailify retired in 2026; Thunderbird 148 signs in to Yahoo, AOL and AT&T with OAuth2; Yahoo has no built-in mbox export)
- files: scripts/fw_mail.py (new), scripts/fw.py (mail subcommands, version), SKILL.md (description, Other jobs, References), references/inbox-sweep.md (new), evals/evals.json (trigger-7), tests, AGENTS.md, README.md, plugin.json, .claude-plugin/plugin.json
- `fw.py mail scan` reads mbox files (Takeout, Thunderbird folder files with no extension), .eml files, folders of them, and JSON Lines saved from a mail connector, filters raw bytes cheaply before parsing, and keeps one redacted row per matching message in `<data>/mail/mentions.csv` (sender, date, terms, plan names, last-4 hints, amounts mentioned, a short context; no bodies). Job ads that list a 401(k) as a benefit are dropped. Institutions come from the user's own accounts and hunt rows and a private `mail-senders.csv` (`fw.py mail sender`); no institution list ships, because a list of well-known firms would reveal which ones a maintainer uses. `fw.py mail report` groups by institution with dates, kinds, plans, account endings and links to hunt rows and accounts, and lists unknown senders as `? domain`. The reference gives a route per provider and the connector searches; the skill never takes an email password, since an email account resets every financial login. Version 0.9.0.

### C-20261017-4 · 2026-10-17 · Overlay variable wins; description under the listing limit; eval runner fixed on Windows
- because: T-20261017-3 (runs read the default overlay path with `FINWRIGHT_OVERLAY` set; the runner could not start `claude` on Windows and crashed on string `message` events), the evergreen-worth hook (description 1,600 characters, listings cut at 1,536)
- files: SKILL.md (description, Step 0 overlay rule), tools/run_trigger_evals.py, plugin.json, .claude-plugin/plugin.json
- Step 0 now says that when `$FINWRIGHT_OVERLAY` is set the skill reads that file and does not also open `~/.finwright`. The description drops two redundant trigger phrases, the platform list and some wording (1,527 characters). The eval runner resolves `claude` with `shutil.which` (Windows cannot start the bare name of a `.cmd` shim), skips stream-json events whose `message` is not an object, and points `FINWRIGHT_OVERLAY` at an invented overlay it writes into OUT_DIR. Version 0.8.2.

### C-20261017-3 · 2026-10-17 · Importers split into fw_import.py
- because: fw.py near the red size line after 0.8.0 (C-20261017-1); the maintainer approved the split ("do what you want", 2026-10-17)
- files: scripts/fw.py (importers removed; build_parser loads fw_import; script registers itself as `fw`), scripts/fw_import.py (new: import balances, monarch map, import monarch, import bofa, import holdings, import ofx and their helpers), tests (OFX parser tests call fw_import), AGENTS.md, README.md, L-011
- No behaviour change; the commands and their output are the same. fw.py is about 1,430 lines (yellow, well clear of red) and fw_import.py about 500 (green). fw.py puts its own folder on the path before loading the importers, because `python -I` leaves it off (L-011).

### C-20261017-2 · 2026-10-17 · Use at your own risk; no promise against losses
- because: user request ("add some 'use at your own risk' and something about how the author makes no promises against irreversible and total losses")
- files: scripts/fw.py (DISCLAIMER), README.md (Use at your own risk, What it never does), SKILL.md (hard rule 6), references/rules.md (rule 15), references/new-listings.md (How to answer), plugin.json, .claude-plugin/plugin.json and marketplace.json (descriptions), tests
- Every fw.py report now ends "Use at your own risk: guidance from your own records and published research, not a licensed adviser's advice. You decide, and losses, including total ones, are yours." The README has a Use at your own risk section: no warranty, and no promise or liability from the author or contributors for any loss, including total and irreversible ones (an investment going to zero, an irreversible trade or transfer, a changed rule or rate, an error). The skill says the same in any recommendation to buy, sell or move money. Version 0.8.1.

### C-20261017-1 · 2026-10-17 · Recommend with reasons; new listings (ipo and position commands, new-listings reference)
- because: user request (run an IPO buying plan through finwright, improve it and release), user request ("part of finwright's mission is giving solid and reasonable financial advice"), R-20261017-1, T-20261017-1
- files: scripts/fw.py (ipo, position, big, positive, short, quarter_end; latest_holdings takes --as-of; DISCLAIMER), SKILL.md (description, hard rule 6, Other jobs, References), references/new-listings.md (new), references/next-dollar.md (Investing, How to answer), references/rules.md (rule 15), research/2026-10-17-ipo-buying.md (new), research/README.md, RESEARCH.md, evals/evals.json (trigger-6, outcome-1), README.md, plugin.json, .claude-plugin/plugin.json and marketplace.json (descriptions), tests
- The skill now recommends: after the numbers it says what it would do in the user's place, with the evidence, the user's figures, the main risk and what would change the answer, and names any stake the model or its maker has; the user still decides and nothing is executed. The disclaimer now reads "Guidance from your own records and published research, not a licensed adviser's advice; you decide." `fw.py ipo` turns company values or a prospectus price range and share count into per-share prices, market values, revenue multiples (flagging over 40 times, where Ritter's IPOs did worst) and the dates after listing (analysts at 10 days, the first quarter end, the lock-up). `fw.py position` shows a single-stock buy against investable, liquid and total net worth with 5% and 10% concentration bands, the emergency fund after it, and a ladder of limit orders below a reference price (whole or fractional shares, rounded down so the total never exceeds the amount). A fresh-eyes review before release found 16 issues (a ladder starting with a negative step failed on Python 3.10 and 3.11, comma lists, unchecked negative and zero inputs, output before validation, a cent of overspend, `--as-of` ignored for holdings); all were fixed and tested, and the lists became space-separated (`--valuation 1.5T 2T`, `--below 0 10 20`). Version 0.8.0; fw.py about nineteen hundred lines, still yellow and close to the red line: the next feature should come with the importer split proposed in the handoff.

### C-20261015-1 · 2026-10-15 · Where the next dollar goes: mortgage and compare commands, next-dollar reference
- because: user request (what to do with the next $10,000: I bonds, investing, paying off a nearly paid mortgage or cash), R-20261015-1
- files: scripts/fw.py (mortgage, compare, level_payment, amortize, month_after, compare_option), SKILL.md (description, Other jobs, References), references/next-dollar.md (new), research/2026-10-15-next-dollar-literature.md (new), research/README.md, RESEARCH.md, evals/evals.json (trigger-5), tests
- `fw.py mortgage` prints the payoff month, the interest left and what a lump sum or monthly extra principal saves on a fixed-rate loan, from the mortgage account's latest balance or `--balance`, with the payment given or worked out from `--original` and `--term`; it says that a partial prepayment frees no monthly cash until payoff and that escrow goes on. `fw.py compare` ranks the after-tax yields of fixed-rate choices (`NAME=RATE:none|full|federal|deductible`, or `ibond` for the current composite from rates.json) and the value of the sum after N years. references/next-dollar.md holds the questions to ask first and what the forums, blogs and research say. Version 0.7.0; fw.py about 1,730 lines, still yellow.

### C-20261014-1 · 2026-10-14 · QFX/OFX import, time-weighted return, fee drag, percent-only view; holdings fixes
- because: research/2026-10-12-data-access-routes.md (QFX downloads are the route every institution still offers), research/2026-10-12-net-worth-trackers.md (Empower's fee analyzer, Ghostfolio's restricted view, idempotent imports), the roadmap, T-20261014-1
- files: scripts/fw.py (import ofx, ofx_tree, ofx_statements; twr in returns; fees --project, --growth, --admin-fee; networth --percent-only; add_balances, replace_holdings, keep_expense_ratios, parse_classes, signed_balance; history), SKILL.md (description, the net worth check, Other jobs), references/data-routes.md (QFX and OFX downloads), references/valuation.md (Returns), tests
- Added `fw.py import ofx` for QFX and OFX downloads in both dialects: bank and card balances, and brokerage positions with cash, matched to accounts by last 4, duplicates skipped. `returns` now prints a chain-linked Modified Dietz time-weighted return beside XIRR, not annualised under a year. `fees --project` shows what fund expenses and the plan's admin fee take over 10, 20 and 30 years at an assumed growth rate. `networth --percent-only` shows shares of assets with no amounts or account names. Fixed: importing the same positions file twice, or setting a holding twice on one date, doubled it in allocation and fees (a re-import now replaces that date's holdings and keeps known expense ratios); `history` marked a method change after any import because it read every line of methods.log, and now only `config` lines count. The three balance importers share one duplicate check. A fresh-eyes review before release (T-20261014-1) led to these hardening fixes: an OFX statement whose last 4 matches two accounts is refused instead of guessed; an empty SGML tag (`<UNITPRICE>` with no value) is read as an empty leaf, so it no longer swallows the next values and zeroes a position; a position with no market value is an error; comma decimal marks, `<OFX xmlns=...>`, namespaced and self-closing tags and CHARSET:1252 files are read; a re-downloaded OFX file or a re-run `import holdings --set-balance` with a new value for the same day replaces that balance; an import that finds no holdings refuses instead of wiping the day; digit runs of 5 or more in a download's file name are cut to the last 4 before it is stored; a time-weighted period that starts empty is skipped and the annualising covers only measured periods; `fees --project` names the amount it projects. Version 0.6.0; fw.py is about 1,600 lines, in the yellow size band.

### C-20261013-5 · 2026-10-13 · Form 5500 search through the EFAST2 JSON API
- because: L-006
- files: references/old-401ks.md (The search, step 3)
- Step 3 now gives the JSON API route an agent can use when the search page refuses a fetch, the filing PDF location, and the PEO participating-employer check.

### C-20261013-4 · 2026-10-13 · Repository public; CI and security settings on
- because: user request (make the repository public)
- files: none in the skill (repository settings only)
- The repository is now public, so the CI jobs (tests, size budget, leak gate) run on every push. Secret scanning, push protection, private vulnerability reporting, Dependabot alerts, approval for fork pull request workflows and branch protection on master (the leak-gate and budget checks must pass; no force push, no deletion) are on.

### C-20261013-3 · 2026-10-13 · Public release: written for any user, private overlay, leak gate
- because: user request (publish the plugin for any user)
- files: SKILL.md (Step 0, Hard rules, Other jobs, Maintenance), every reference, LEARNINGS.md, RESEARCH.md, evals/evals.json, research/ (new, from the first research pass), tools/leak_scan.py (new), .githooks/ (new), .github/workflows/ci.yml (new), README.md, AGENTS.md, SECURITY.md, LICENSE
- The skill and references now speak of "the user". Step 0 reads an optional private overlay (`$FINWRIGHT_OVERLAY`, else `~/.finwright/OVERLAY.md`) for the user's own decisions and lessons, which win over the defaults and never enter the plugin. Lessons were rewritten with neutral evidence. The research reports moved into `research/` with personal notes removed. A leak scanner runs as a pre-commit hook and in CI against a deny-list kept outside the repository. An f-string that only Python 3.12+ parsed was fixed (L-005). Licence MIT. Version 0.5.0.

### C-20261013-2 · 2026-10-13 · Savings bond account totals count in net worth
- because: L-003
- files: scripts/fw.py (compute_networth), tests
- A `savings_bond` account's balance (a TreasuryDirect or aggregator total) now counts until bonds are listed one by one with `bond add`; from then on the Treasury value files replace it and a warning says the balance is ignored, so nothing is counted twice. Before, the balance was silently dropped.

### C-20261013-1 · 2026-10-13 · Bank of America activity CSV import
- because: user request (import Bank of America activity CSVs), L-001
- files: scripts/fw.py (import bofa, bofa_read, bofa_payee; --last4 accepts letters; hunt add prints the given next step), SKILL.md (Other jobs), references/data-routes.md (Bank of America section), tests
- Added `fw.py import bofa FILE ACCOUNT [--monthly] [--dry-run]` for the bank's activity CSV. It checks begin + credits + debits = ending and every running balance, records the ending balance (and each month's last running balance with --monthly, the ending balance standing for its own month), skips duplicates, refuses liability accounts, and prints payees grouped with IDs and confirmation numbers dropped plus the linked accounts (CRD, BRK, ACCT#) marked tracked or not. `--last4` now takes four letters or digits because some banks show linked brokerage numbers with letters (for example `BRK 9Z99`).

### C-20261012-3 · 2026-10-12 · Old 401(k) hunt, Monarch import, Bank of America routes
- because: user request (old 401(k) search, bank CSV routes, Monarch learnings), research reports 2026-10-12 finding-old-401ks, monarch-skill-learnings, monarch-web-survey
- files: scripts/fw.py (hunt, monarch map, import monarch), SKILL.md (description, Other jobs, References), references/old-401ks.md (new), references/monarch.md (new), references/data-routes.md (Bank of America section), references/safeguards.md (Monarch), references/landscape.md (Monarch rows), tests
- Added `fw.py hunt` to track one search per former employer with status, plan, EIN, recordkeeper, next step and dated notes, and a guide built on the free DOL, SSA and IRS sweeps. Added `fw.py monarch map` and `fw.py import monarch` for Monarch's balances CSV: name map, newest row per account, liabilities negated rather than passed through abs() so a card in credit is kept and flagged, unmapped accounts listed, duplicates skipped, dry run. Recorded that Bank of America has no API or MCP and ended OFX on 2025-09-30, and that Monarch's official connector is paused and grants write with read. Guard tests now cover Monarch server-name variants and the official PascalCase tool names.

### C-20261012-2 · 2026-10-12 · Consequential-action guard and safeguards reference
- because: user request ("make sure that its studied the latest in safe guards so that a transaction or other consequential action isn't made without the user's explicit permission"), R-20261012-6
- files: hooks/hooks.json, hooks/fw_guard.py, hooks/fw_guard.sh, tests/test_fw_guard.py, SKILL.md (Hard rules, References), references/safeguards.md (new), references/rules.md (rule 3), evals/evals.json (outcome-3)
- Added a PreToolUse and UserPromptSubmit guard that runs in every session. It denies trades, transfers, payments, writes on money servers, browser actions on financial sites and shell writes to broker APIs. Only the user's typed one-time code releases the exact call once, and then the native dialog still asks. The guard refuses outright in bypass or dontAsk mode. The settings-level deny, ask and hard_deny block is proposed in safeguards.md and not applied, because a plugin cannot ship it and it is the user's configuration. The research draft was hardened: the prompt path fails open so a crash cannot block every message, `check` is no longer a read verb (check_deposit), money servers are matched by name token instead of substring, shell POSTs to broker APIs are covered, and the hook uses the sh-launcher form because the Claude Code it was built on was 2.1.281.

### C-20261012-1 · 2026-10-12 · Created as an evergreen unit
- because: user request
- files: SKILL.md, RESEARCH.md, LEARNINGS.md, evergreen.json (skills: also TESTS.md and evals/evals.json)
- Initial version. Tier `moderate`, interval 30d. See R-20261012-1 for the research basis; the first test run, for a skill, is logged in TESTS.md.
