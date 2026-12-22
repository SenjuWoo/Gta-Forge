"""Agent contract: the checks every forge CLI and its MCP bridge must pass.

Shared shape across forges; only BASE (how to start this CLI) differs. Runs under
unittest and pytest, standard library only.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ["-m", "gtaforge"]
PYTHONPATH = ["src"]
BRIDGE = ROOT / "forge_mcp.py"


def cli(*args: str, timeout: float = 180) -> subprocess.CompletedProcess:
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    if PYTHONPATH:
        env["PYTHONPATH"] = os.pathsep.join([str(ROOT / p) for p in PYTHONPATH] + [env.get("PYTHONPATH", "")])
    return subprocess.run([sys.executable, *BASE, *args], cwd=ROOT, env=env, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=timeout, stdin=subprocess.DEVNULL)


class AgentContract(unittest.TestCase):
    def test_capabilities_and_plan_accept_json(self):
        for args in (("capabilities", "--json"), ("plan", "make a new thing", "--json")):
            r = cli(*args)
            self.assertNotEqual(r.returncode, 2, f"{args}: usage error\n{r.stdout}\n{r.stderr}")
            json.loads(r.stdout[r.stdout.index("{") if "{" in r.stdout else 0:] or "null")

    def test_usage_error_is_one_json_envelope(self):
        """--json usage error: one JSON document on stdout, stderr empty, exit 2, error + fix + next."""
        for args, fix, nxt in ((("no-such-command-xyz", "--json"), "gtaforge --help", "gtaforge capabilities"),
                               (("--json",), "gtaforge --help", "gtaforge capabilities"),
                               (("vi", "--json"), "gtaforge vi --help", "gtaforge capabilities vi"),
                               (("rpf", "nope", "--json"), "gtaforge rpf --help", "gtaforge capabilities rpf")):
            r = cli(*args)
            self.assertEqual((r.returncode, r.stderr), (2, ""), args)
            env = json.loads(r.stdout)
            self.assertEqual(len(r.stdout.strip().splitlines()), 1, "compact when piped")
            self.assertEqual((env["ok"], env["fix"], env["next"], env["exit"]), (False, fix, nxt, 2), args)
            self.assertTrue(env["error"].startswith("usage:"))

    def test_a_mistyped_command_names_the_closest_one(self):
        for args, fix in ((("pln", "a trainer"), "gtaforge plan"), (("vi", "stats"), "gtaforge vi status")):
            r = cli(*args)
            self.assertEqual((r.returncode, json.loads(r.stdout)["fix"]), (2, fix), args)

    def test_listings_are_bounded(self):
        """capabilities and doctor stay under 8 KB by default; the full dumps sit behind --full."""
        ceiling = 8 * 1024
        brief = cli("capabilities", "--json")
        self.assertLess(len(brief.stdout.encode("utf-8")), ceiling)
        data = json.loads(brief.stdout)
        self.assertNotIn("args", data["commands"][0])
        self.assertIn("capabilities", data["next"])
        one = json.loads(cli("capabilities", "vi", "--json").stdout)
        self.assertIn("--no-variants", {a["name"] for a in one["args"]})
        self.assertNotIn("--game", {a["name"] for a in one["args"]}, "global options are listed once")
        full = json.loads(cli("capabilities", "--full", "--json").stdout)
        self.assertEqual({c["command"] for c in full["commands"]}, {c["command"] for c in data["commands"]})
        self.assertTrue(all("args" in c for c in full["commands"]))
        doc = cli("doctor", "--json")
        self.assertLess(len(doc.stdout.encode("utf-8")), ceiling)
        self.assertTrue(json.loads(doc.stdout)["summary"]["next"].startswith(("gtaforge", "powershell")))
        for args in (("knowledge",), ("facts",), ("vi", "status"), ("vi", "tools")):
            r = cli(*args, "--json")
            self.assertLess(len(r.stdout.encode("utf-8")), ceiling, args)
        for ask in ("add a blackjack table", "make a mod menu that spawns a custom car with new weapons and sound"):
            self.assertLess(len(cli("plan", ask, "--json").stdout.encode("utf-8")), 1536, ask)

    def test_help_and_version_never_act(self):
        for args in (("--help",), ("--version",), ("doctor", "--help"), ("vi", "--help"), ("deploy", "--help")):
            r = cli(*args, timeout=30)
            self.assertEqual((r.returncode, r.stderr), (0, ""), args)
            if args == ("--version",):
                self.assertRegex(r.stdout, r"^\d+\.\d+\.\d+\s*$")

    @unittest.skipUnless(BRIDGE.is_file(), "this forge ships its own MCP server")
    def test_mcp_bridge_stdio_handshake(self):
        msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize",
                 "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}}},
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
                {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "x_capabilities", "arguments": {}}},
                {"jsonrpc": "2.0", "id": 4, "method": "no/such"}]
        feed = "".join(json.dumps(m) + "\n" for m in msgs)
        env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(ROOT / x) for x in PYTHONPATH] + [os.environ.get("PYTHONPATH", "")]))
        r = subprocess.run([sys.executable, str(BRIDGE)], input=feed, capture_output=True, text=True,
                           encoding="utf-8", timeout=240, cwd=ROOT, env=env)
        replies = {m["id"]: m for m in map(json.loads, r.stdout.splitlines())}
        init = replies[1]["result"]
        self.assertEqual(init["protocolVersion"], "2025-06-18")
        tid = init["serverInfo"]["name"]
        names = [t["name"] for t in replies[2]["result"]["tools"]]
        for k in ("plan", "capabilities", "doctor", "run"):  # a richer server may add tools; these four are the contract
            self.assertIn(f"{tid}_{k}", names)
        self.assertIn("error", replies[3])  # wrong prefix is refused, not guessed
        self.assertEqual(replies[4]["error"]["code"], -32601)
        call = {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": f"{tid}_capabilities", "arguments": {}}}
        r = subprocess.run([sys.executable, str(BRIDGE)], input=json.dumps(call) + "\n", capture_output=True,
                           text=True, encoding="utf-8", timeout=240, cwd=ROOT, env=env)
        res = json.loads(r.stdout)["result"]
        self.assertFalse(res["isError"], res)
        self.assertTrue(res["structuredContent"]["commands"])


if __name__ == "__main__":
    unittest.main()
