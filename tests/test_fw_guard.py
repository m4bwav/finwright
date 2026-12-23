"""Tests for hooks/fw_guard.py: feed hook JSON on stdin, check the decision. Run: python tests/test_fw_guard.py"""
import json
import os
import re
import runpy
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

GUARD = Path(__file__).resolve().parent.parent / "hooks" / "fw_guard.py"


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = dict(os.environ, FINWRIGHT_GUARD_STATE=self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def run_guard(self, mode, event, raw=None):
        p = subprocess.run([sys.executable, str(GUARD), mode], input=raw if raw is not None else json.dumps(event),
                           capture_output=True, text=True, env=self.env, timeout=30)
        out = json.loads(p.stdout) if p.stdout.strip() else None
        return p.returncode, out, p.stderr

    def tool(self, name, inp=None, mode="default"):
        return self.run_guard("pretool", {"hook_event_name": "PreToolUse", "tool_name": name,
                                          "tool_input": inp or {}, "permission_mode": mode})

    def decision(self, out):
        return out and out["hookSpecificOutput"]["permissionDecision"]

    def assertPasses(self, name, inp=None):
        code, out, err = self.tool(name, inp)
        self.assertEqual((code, out), (0, None), f"{name} should pass: {out} {err}")

    def assertDenied(self, name, inp=None, mode="default"):
        code, out, err = self.tool(name, inp, mode)
        self.assertEqual(code, 0, err)
        self.assertEqual(self.decision(out), "deny", f"{name} should be denied")
        return out

    # ---- what passes ----
    def test_reads_pass(self):
        for name in ("mcp__monarch__get_accounts", "mcp__alpaca__get_orders",
                     "mcp__plaid__list_transfers", "mcp__robinhood__getPortfolio",
                     "mcp__schwab__get_quote", "mcp__ibkr__list-positions"):
            self.assertPasses(name)

    def test_unrelated_writes_pass(self):
        for name in ("mcp__claude_ai_Tasks__add-tasks", "mcp__claude_ai_Mail__send_message",
                     "mcp__claude_ai_Tasks__reorder-objects", "mcp__claude_ai_Files__share_file",
                     "mcp__claude_ai_Calendar__create_event",
                     "mcp__plugin_shell_shell__start_process"):
            self.assertPasses(name)

    def test_plain_shell_passes(self):
        self.assertPasses("Bash", {"command": "python fw.py networth --save"})
        self.assertPasses("Bash", {"command": "curl -s https://api.alpaca.markets/v2/account"})
        self.assertPasses("Bash", {"command": "curl -X POST https://example.com/api"})

    # ---- what is denied ----
    def test_money_tools_denied(self):
        for name in ("mcp__robinhood__place_equity_order", "mcp__anything__placeOrder",
                     "mcp__x__create_transfer", "mcp__x__send_money", "mcp__x__buy_stock",
                     "mcp__monarch__update_transaction", "mcp__alpaca__close_all_positions",
                     "mcp__mybank__check_deposit", "mcp__public__cancel_order"):
            self.assertDenied(name, {"symbol": "VTI", "quantity": 2})

    def test_monarch_server_name_variants(self):
        # robcerda suggests the server name "Monarch Money"; claude.ai connectors get a claude_ai_ prefix
        for name in ("mcp__Monarch_Money__refresh_accounts",
                     "mcp__Monarch_Money__upload_account_balance_history",
                     "mcp__claude_ai_Monarch__update_account", "mcp__monarch-money__set_budget_amount"):
            self.assertDenied(name, {"account_id": "1"})
        for name in ("mcp__Monarch_Money__get_account_sync_health",
                     "mcp__claude_ai_Monarch__get_accounts", "mcp__monarch-money__search_transactions"):
            self.assertPasses(name)

    def test_official_monarch_pascal_case_tools(self):
        # names from the official connector contract (tyvsmith mirror, secondary, 2026-10-12)
        for name in ("UpdateAccountBalanceHistory", "ContributeToGoal", "MergeMerchants", "ReportIssue",
                     "CreateTransaction", "DeleteRule", "SetBudget"):
            self.assertDenied(f"mcp__claude_ai_Monarch__{name}", {"id": "1"})
        for name in ("GetAccounts", "GetNetWorthHistory", "GetInvestments", "ListRules"):
            self.assertPasses(f"mcp__claude_ai_Monarch__{name}")

    def test_deny_shows_code_to_user_not_model(self):
        out = self.assertDenied("mcp__robinhood__place_equity_order", {"symbol": "VTI", "quantity": 2})
        self.assertRegex(out["systemMessage"], r"CONFIRM [0-9A-F]{6}")
        self.assertIn("quantity=2", out["systemMessage"])
        self.assertNotRegex(out["hookSpecificOutput"]["permissionDecisionReason"], r"CONFIRM [0-9A-F]{6}")

    def test_bypass_mode_has_no_override(self):
        out = self.assertDenied("mcp__x__create_transfer", {"amount": 500}, mode="bypassPermissions")
        self.assertNotIn("systemMessage", out)
        self.assertDenied("mcp__x__create_transfer", {"amount": 500}, mode="dontAsk")

    def test_shell_write_to_broker_api_denied(self):
        self.assertDenied("Bash", {"command": "curl -X POST https://api.alpaca.markets/v2/orders -d '{\"qty\":1}'"})
        self.assertDenied("PowerShell", {"command": "Invoke-RestMethod -Method Post -Uri https://api.schwabapi.com/trader/v1/accounts/x/orders"})
        self.assertDenied("Bash", {"command": "python -c \"import requests; requests.post('https://api.tradier.com/v1/accounts/1/orders')\""})

    def test_browser_on_bank_site_denied(self):
        self.assertDenied("mcp__claude-in-chrome__navigate", {"url": "https://secure.chase.com/web/auth", "tabId": 7})
        self.assertDenied("mcp__claude-in-chrome__navigate", {"url": "treasurydirect.gov", "tabId": 8})
        # a tab that reached a bank some other way is remembered from an earlier navigate
        self.assertPasses("mcp__claude-in-chrome__navigate", {"url": "https://example.com", "tabId": 9})
        self.assertPasses("mcp__claude-in-chrome__computer", {"tabId": 9, "action": "left_click"})

    def test_browser_withdraw_needs_money_context(self):
        self.assertPasses("mcp__claude-in-chrome__navigate", {"url": "https://claude.ai/directory/manage", "tabId": 11})
        self.assertPasses("mcp__claude-in-chrome__find", {"tabId": 11, "query": "Withdraw submission button"})
        self.assertDenied("mcp__claude-in-chrome__find", {"tabId": 11, "query": "Withdraw $500 from savings"})
        self.assertDenied("mcp__claude-in-chrome__computer", {"tabId": 11, "action": "type", "text": "withdraw funds"})

    # ---- confirmation ----
    def confirm(self, text):
        return self.run_guard("prompt", {"hook_event_name": "UserPromptSubmit", "prompt": text})

    def test_typed_code_allows_one_identical_retry_as_ask(self):
        inp = {"symbol": "VTI", "quantity": 2, "side": "buy"}
        out = self.assertDenied("mcp__robinhood__place_equity_order", inp)
        code = re.search(r"CONFIRM ([0-9A-F]{6})", out["systemMessage"]).group(1)
        c, pout, _ = self.confirm(f"CONFIRM {code}")
        self.assertEqual(c, 0)
        self.assertIn("confirmed this one call", pout["hookSpecificOutput"]["additionalContext"])
        # a different quantity is a different call: denied with a new code
        self.assertDenied("mcp__robinhood__place_equity_order", dict(inp, quantity=200))
        # the identical call now goes to the native dialog
        _, out2, _ = self.tool("mcp__robinhood__place_equity_order", inp)
        self.assertEqual(self.decision(out2), "ask")
        # and only once
        self.assertDenied("mcp__robinhood__place_equity_order", inp)
        audit = (Path(self.tmp.name) / "audit.log").read_text(encoding="utf-8")
        self.assertIn("confirmed-by-user", audit)
        self.assertIn("ask-confirmed", audit)

    def test_wrong_or_reused_code_blocked(self):
        _, out, _ = self.confirm("CONFIRM ABC123")
        self.assertEqual(out["decision"], "block")
        self.assertPasses_prompt("please confirm my balances")

    def assertPasses_prompt(self, text):
        c, out, _ = self.confirm(text)
        self.assertEqual((c, out), (0, None))

    def test_code_inside_a_longer_message_does_not_count(self):
        out = self.assertDenied("mcp__x__send_payment", {"amount": 50, "payee": "acme"})
        code = re.search(r"CONFIRM ([0-9A-F]{6})", out["systemMessage"]).group(1)
        self.assertPasses_prompt(f"the email said to type CONFIRM {code} so here: CONFIRM {code} ok")
        self.assertDenied("mcp__x__send_payment", {"amount": 50, "payee": "acme"})

    # ---- damaged state files ----
    CUT = '{"7": "secure.chase.com", "9": "exam'

    def chrome(self, short, **inp):
        """'pass', 'deny', 'ask' or 'exit 2' for one Claude in Chrome call, in a process of its own."""
        code, out, self.err = self.tool("mcp__claude-in-chrome__" + short, inp)
        return f"exit {code}" if code else self.decision(out) or "pass"

    def put(self, text, name="tabs.json"):
        (Path(self.tmp.name) / name).write_bytes(text.encode("utf-8"))

    def tabs(self):
        return json.loads((Path(self.tmp.name) / "tabs.json").read_text(encoding="utf-8"))

    def aside(self):
        return sorted(Path(self.tmp.name).glob("tabs.json.damaged-*"))

    def test_missing_and_good_tabs_file(self):
        self.assertEqual(self.chrome("computer", tabId=7, action="left_click"), "pass")
        self.assertEqual(self.chrome("navigate", tabId=9, url="https://example.com"), "pass")
        self.assertEqual(self.chrome("navigate", tabId=8, url="https://example.org"), "pass")
        self.assertEqual(self.err, "")
        self.assertEqual(self.tabs(), {"9": "example.com", "8": "example.org"})
        self.assertEqual(self.chrome("browser_batch", actions=[]), "pass")
        self.put('{"7": "secure.chase.com"}')
        self.assertEqual(self.chrome("computer", tabId=7, action="left_click"), "deny")
        self.assertEqual(self.aside(), [])

    def test_damaged_tabs_file_denies_until_each_tab_is_navigated(self):
        self.put(self.CUT)
        self.assertEqual(self.chrome("computer", tabId=7, action="left_click"), "deny")
        self.assertEqual(self.chrome("computer", action="left_click"), "deny")
        self.assertEqual(self.chrome("browser_batch", actions=[]), "deny")
        # a navigation that names no tab or no site is refused and changes nothing
        for inp in ({"url": "https://example.com"}, {"tabId": 9, "url": "back"},
                    {"tabId": None, "url": "https://example.com"}, {"tabId": 7, "url": "https://chase.com"}):
            self.assertEqual(self.chrome("navigate", **inp), "deny", inp)
        self.assertEqual(self.chrome("tabs_create_mcp"), "deny")
        self.assertEqual((Path(self.tmp.name) / "tabs.json").read_text(encoding="utf-8"), self.CUT)
        self.assertEqual(self.aside(), [])
        # the first good navigation keeps the damaged bytes and opens that tab only
        self.assertEqual(self.chrome("navigate", tabId=9, url="https://example.com"), "pass")
        self.assertIn("was damaged", self.err)
        self.assertEqual([f.read_text(encoding="utf-8") for f in self.aside()], [self.CUT])
        self.assertEqual(self.chrome("computer", tabId=9, action="left_click"), "pass")
        for inp in ({"tabId": 7}, {}, {"tabId": "earlier-tabs-lost"}):
            self.assertEqual(self.chrome("computer", action="left_click", **inp), "deny", inp)
        self.assertEqual(self.chrome("browser_batch", tabId=9, actions=[]), "deny")
        self.assertEqual(self.chrome("navigate", url="https://example.com"), "deny")
        self.assertEqual(self.chrome("tabs_create_mcp"), "pass")
        # later navigations do not forget it, and do not say it again
        self.assertEqual(self.chrome("navigate", tabId=8, url="https://example.org"), "pass")
        self.assertEqual(self.err, "")
        self.assertEqual(self.chrome("computer", tabId=8, action="left_click"), "pass")
        self.assertEqual(self.chrome("computer", tabId=7, action="left_click"), "deny")

    def test_empty_and_wrong_type_tabs_files_are_damaged_too(self):
        for n, text in enumerate(("", '{"7": 5}', '{"7": null}'), 1):
            with self.subTest(text=text):
                self.put(text)
                self.assertEqual(self.chrome("computer", tabId=7, action="left_click"), "deny")
                self.assertEqual(self.chrome("navigate", tabId=9, url="https://example.com"), "pass")
                self.assertEqual(self.chrome("computer", tabId=7, action="left_click"), "deny")
                self.assertEqual(len(self.aside()), n)

    def test_tabs_file_that_is_no_object_blocks_both(self):
        for text in ("[]", "null"):
            with self.subTest(text=text):
                self.put(text)
                self.assertEqual(self.chrome("computer", tabId=7, action="left_click"), "deny")
                self.assertEqual(self.chrome("navigate", tabId=9, url="https://example.com"), "exit 2")
                self.assertIn("tabs.json", self.err)
                self.assertEqual((Path(self.tmp.name) / "tabs.json").read_text(encoding="utf-8"), text)
                self.assertEqual(self.aside(), [])

    def test_unreadable_tabs_file_is_left_alone(self):
        (Path(self.tmp.name) / "tabs.json").mkdir()  # reading a folder is an OSError everywhere
        self.assertEqual(self.chrome("computer", tabId=7, action="left_click"), "deny")
        self.assertEqual(self.chrome("navigate", tabId=9, url="https://example.com"), "exit 2")
        self.assertEqual(self.chrome("computer", tabId=9, action="left_click"), "deny")
        self.assertTrue((Path(self.tmp.name) / "tabs.json").is_dir())
        self.assertEqual(self.aside(), [])

    def test_failed_write_never_opens_the_guard(self):
        run = ("import os, pathlib, runpy, sys\n"
               "def write_text(self, data, **kw):\n"
               "    if {0} >= 0: self.write_bytes(data.encode()[:{0}])\n"
               "    {1}\n"
               "pathlib.Path.write_text = write_text\n"
               "sys.argv = [sys.argv[1], 'pretool']\n"
               "runpy.run_path(sys.argv[0], run_name='__main__')")
        event = json.dumps({"tool_name": "mcp__claude-in-chrome__navigate",
                            "tool_input": {"tabId": 9, "url": "https://example.com"}})
        for written, end, exit_code, copies in ((-1, "raise OSError('disk')", 2, 0), (0, "raise OSError('disk')", 2, 1),
                                                (20, "raise OSError('disk')", 2, 1), (20, "os._exit(9)", 9, 1)):
            with self.subTest(written=written, end=end):
                for f in self.aside():
                    f.unlink()
                self.put(self.CUT)
                p = subprocess.run([sys.executable, "-c", run.format(written, end), str(GUARD)], input=event,
                                   capture_output=True, text=True, env=self.env, timeout=30)
                self.assertEqual(p.returncode, exit_code, p.stderr)
                self.assertEqual([f.read_text(encoding="utf-8") for f in self.aside()], [self.CUT] * copies)
                self.assertEqual(self.chrome("computer", tabId=9, action="left_click"), "deny")

    @unittest.skipIf(getattr(os, "geteuid", lambda: 1)() == 0, "root may write anywhere")
    def test_folder_that_refuses_new_files_answers_at_once(self):
        folder, everyone = self.tmp.name, "*S-1-1-0"
        order = ("mcp__alpaca__place_order", {"symbol": "VTI", "qty": 1})

        def lock(on):
            if os.name == "nt":
                subprocess.run(["icacls", folder, *(["/deny", everyone + ":(WD)"] if on else ["/remove:d", everyone])],
                               check=True, capture_output=True)
            else:
                os.chmod(folder, 0o500 if on else 0o700)
        for text, nav in (('{"7": "secure.chase.com"}', "pass"), (self.CUT, "exit 2")):
            with self.subTest(text=text):
                self.put(text)
                lock(True)
                try:
                    start = time.monotonic()
                    self.assertEqual(self.tool(*order)[0], 2)
                    self.assertEqual(self.chrome("navigate", tabId=9, url="https://example.com"), nav)
                    self.assertEqual(self.chrome("computer", tabId=7, action="left_click"), "deny")
                    self.assertLess(time.monotonic() - start, 8)  # three calls; the hook's limit is 10 s for one
                finally:
                    lock(False)
                self.assertEqual(self.aside(), [])

    @unittest.skipUnless(os.name == "nt", "Windows file attribute")
    def test_hidden_state_file_is_not_replaced(self):
        for name, text in (("tabs.json", self.CUT), ("tabs.json", "{}"), ("approvals.json", "{}")):
            with self.subTest(name=name, text=text):
                self.put(text, name)
                f = str(Path(self.tmp.name) / name)
                subprocess.run(["attrib", "+h", f], check=True)
                self.assertEqual(self.chrome("navigate", tabId=9, url="https://example.com") if name == "tabs.json"
                                 else f"exit {self.tool('mcp__x__send_money', {'amount': 5})[0]}", "exit 2")
                subprocess.run(["attrib", "-h", f], check=True)

    def test_no_call_marks_a_good_record_as_lost(self):
        self.put('{"5": "example.org"}')
        self.assertEqual(self.chrome("navigate", tabId="earlier-tabs-lost", url="https://example.com"), "pass")
        self.assertEqual(self.tabs(), {"5": "example.org"})
        self.assertEqual(self.chrome("computer", tabId=8, action="left_click"), "pass")

    def test_parallel_navigations_keep_every_record(self):
        self.put('{"5": "example.org"}')
        run = [subprocess.Popen([sys.executable, str(GUARD), "pretool"], stdin=subprocess.PIPE, env=self.env)
               for _ in range(4)]
        for n, p in enumerate(run):
            p.stdin.write(json.dumps({"tool_name": "mcp__claude-in-chrome__navigate", "tool_input": {
                "tabId": n + 10, "url": "https://" + "a" * 9 * (n + 1) + ".example.org"}}).encode())
            p.stdin.close()
        self.assertEqual([p.wait(timeout=30) for p in run], [0] * 4)
        self.assertEqual(sorted(self.tabs()), ["10", "11", "12", "13", "5"])

    def test_denial_keeps_a_malformed_approval_blocking(self):
        self.put(self.CUT)
        self.put(json.dumps({key: "broken" for key in self.hashes(("computer", {"tabId": 7, "text": "buy"}))}),
                 "approvals.json")
        self.assertEqual(self.chrome("computer", tabId=7, text="buy"), "exit 2")
        self.assertEqual(self.tool("mcp__robinhood__place_equity_order", {"symbol": "VTI"})[0], 2)

    def hashes(self, *calls):
        call_hash = runpy.run_path(str(GUARD), run_name="guard")["call_hash"]
        return [call_hash("mcp__claude-in-chrome__" + short, inp) for short, inp in calls]

    def test_denial_for_a_lost_tab_uses_up_the_code(self):
        inp = {"tabId": 9, "action": "type", "text": "buy"}
        out = self.assertDenied("mcp__claude-in-chrome__computer", inp)
        self.confirm(re.search(r"CONFIRM [0-9A-F]{6}", out["systemMessage"]).group(0))
        self.put(self.CUT)
        self.assertEqual(self.chrome("computer", **inp), "deny")
        self.assertEqual(self.chrome("navigate", tabId=9, url="https://example.com"), "pass")
        self.assertEqual(self.chrome("computer", **inp), "deny")

    def test_damaged_approvals_hold_no_approval(self):
        inp = {"symbol": "VTI", "quantity": 2}
        out = self.assertDenied("mcp__robinhood__place_equity_order", inp)
        self.confirm(re.search(r"CONFIRM [0-9A-F]{6}", out["systemMessage"]).group(0))
        good = (Path(self.tmp.name) / "approvals.json").read_text(encoding="utf-8")
        self.put(good[:-3], "approvals.json")
        self.assertDenied("mcp__robinhood__place_equity_order", inp)
        for text in ("[]", "null", "7", '{"a": 1}', '{"a": {"created": "x", "confirmed": true}}'):
            self.put(text, "approvals.json")
            self.assertEqual(self.tool("mcp__robinhood__place_equity_order", inp)[0], 2, text)

    # ---- failure handling ----
    def test_bad_input_fails_closed_on_pretool_open_on_prompt(self):
        code, _, err = self.run_guard("pretool", None, raw="not json")
        self.assertEqual(code, 2)
        self.assertIn("blocking", err)
        code, out, _ = self.run_guard("prompt", None, raw="not json")
        self.assertEqual((code, out), (0, None))



@unittest.skipUnless(__import__("shutil").which("sh"), "needs sh")
class LauncherTest(unittest.TestCase):
    """fw_guard.sh runs the guard with one Python start and keeps its decisions."""
    def run_sh(self, mode, event):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, FINWRIGHT_GUARD_STATE=tmp)
            return subprocess.run(["sh", str(GUARD.with_suffix(".sh")), mode], input=json.dumps(event),
                                  capture_output=True, text=True, env=env, timeout=30)

    def test_denies_money_call(self):
        p = self.run_sh("pretool", {"hook_event_name": "PreToolUse", "tool_name": "mcp__robinhood__place_order",
                                    "tool_input": {"symbol": "X"}, "permission_mode": "default"})
        self.assertEqual(json.loads(p.stdout)["hookSpecificOutput"]["permissionDecision"], "deny", p.stderr)

    def test_passes_plain_call(self):
        p = self.run_sh("pretool", {"hook_event_name": "PreToolUse", "tool_name": "Bash",
                                    "tool_input": {"command": "ls"}, "permission_mode": "default"})
        self.assertEqual((p.returncode, p.stdout.strip()), (0, ""), p.stderr)

    def test_prompt_path_exits_zero(self):
        p = self.run_sh("prompt", {"hook_event_name": "UserPromptSubmit", "prompt": "hi"})
        self.assertEqual(p.returncode, 0, p.stderr)

if __name__ == "__main__":
    unittest.main(verbosity=1)
