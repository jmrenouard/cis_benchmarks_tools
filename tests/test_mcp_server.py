"""Unit tests for native MCP stdio server (PSL ONLY)."""
import ast, io, json, pathlib, subprocess, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import mcp_server as mcp


class TestMcpServer(unittest.TestCase):
    def _r(self, m, p=None, rid=1): return mcp.handle_request({"jsonrpc": "2.0", "method": m, **({} if rid is None else {"id": rid}), **({} if p is None else {"params": p})})
    def _c(self, n, a=None): return self._r("tools/call", {"name": n, "arguments": a or {}})

    def test_psl_protocol_tools_and_cli(self):
        eq, r, c, mp = self.assertEqual, self._r, self._c, ROOT / "mcp_server.py"
        ok = set(getattr(sys, "stdlib_module_names", "argparse hashlib json os pathlib re subprocess sys tempfile".split())) | {p.stem for p in ROOT.glob("*.py")}
        mods = {m for n in ast.walk(ast.parse(mp.read_text("utf-8"))) for m in ([a.name.split(".")[0] for a in n.names] if isinstance(n, ast.Import) else ([n.module.split(".")[0]] if isinstance(n, ast.ImportFrom) and n.module else []))}
        eq(mods - ok, set())
        i = r("initialize", {}, 0)["result"]
        eq((i["protocolVersion"], i["serverInfo"], set(i["capabilities"]), r("notifications/initialized", rid=None), r("ping")["result"]), ("2024-11-05", {"name": mcp.SERVER_NAME, "version": mcp.VERSION}, {"tools", "resources"}, None, {}))
        ts = r("tools/list")["result"]["tools"]
        eq(({"cis_list_targets", "cis_verify_specs"} <= {t["name"] for t in ts}, all(t["annotations"] == mcp.RO_ANN for t in ts)), (True, True))
        eq([x["uri"] for x in r("resources/list")["result"]["resources"]], list(mcp._RES))
        for u, (mt, _) in mcp._RES.items():
            x = r("resources/read", {"uri": u})["result"]["contents"][0]; eq((x["uri"], x["mimeType"], bool(x["text"])), (u, mt, True))
        eq([x["error"]["code"] for x in (r("resources/read", {"uri": "cis://x"}), mcp.handle_line("{bad"), mcp.handle_request({"x": 1}), r("bad/m"), c("cis_x"))], [-32602, -32700, -32600, -32601, -32601])
        p1, r2 = json.loads(c("cis_list_targets")["result"]["content"][0]["text"]), c("cis_verify_specs")["result"]
        p2 = r2["structuredContent"]
        eq((p1["total_targets"], p1["total_controls"], r2["isError"], p2["ok"], p2["rules"]["valid"], p2["specs"]["verified"], p2["specs"]["corrupted"]), (18, 887, False, True, 18, 22, 0))
        eq([c("cis_verify_specs", b)["error"]["code"] for b in ({"cis_types": "exe"}, {"cis_types": "--force"}, {"x": 1})], [-32602] * 3)
        cli = lambda f: subprocess.check_output([sys.executable, str(mp), f], text=True)
        h, cfg = json.loads(cli("--check")), json.loads(cli("--print-client-config"))["mcpServers"]["cis-benchmarks"]
        eq((cli("--version").strip(), h["ok"], h["targets"], h["controls"], h["presets"], cfg["command"], cfg["env"]["CIS_DB_PASSWORD"]), (f"cis-mcp-server v{mcp.VERSION}", True, 18, 887, 4, "python3", "${CIS_DB_PASSWORD}"))
        out = io.StringIO(); eq(mcp.serve_stdio(io.StringIO('{"jsonrpc":"2.0","id":1,"method":"ping"}\n{"jsonrpc":"2.0","method":"notifications/initialized"}\n\n'), out), 0)
        eq(json.loads(out.getvalue()), {"jsonrpc": "2.0", "id": 1, "result": {}})

    def test_tools_audits_remediation_and_security(self):
        from unittest.mock import patch
        eq, r, c, pg, pw, aj, sa, rm = self.assertEqual, self._r, self._c, "postgresql16", "TopSec99!", "cis_audit_json", "cis_audit_sarif", "cis_remediate_dry_run"
        a, m, cp, q, sc = (lambda **k: {"target": pg, **k}), (lambda se: patch.object(mcp.subprocess, "run", side_effect=se)), subprocess.CompletedProcess, (lambda n, d=None: c(n, d)["result"]), (lambda x: x["structuredContent"])
        hc, exp = mcp.run_health_check(), ["cis_list_targets", "cis_verify_specs", aj, sa, rm]
        eq(([t["name"] for t in r("tools/list")["result"]["tools"]], hc["ok"], hc["tools"]), (exp, True, exp))
        with mcp.tempfile.TemporaryDirectory() as td:
            P = pathlib.Path; rp = P(td) / "r.json"; rp.write_text('{"target":"postgresql16","results":[{"id":"3.1.2","status":"FAIL","output":"off"}]}', "utf-8")
            for f in mcp.rg.SUPPORTED_FORMATS:
                op = str(P(td) / f"o.{f}"); x = q(rm, {"report_path": str(rp), "remediation_format": f, "output_path": op, "target": pg}); tr = sc(x)
                eq((x["isError"], tr["dry_run"], tr["exit_code"], tr["output_sha256"], bool(tr["output"])), (False, True, 0, mcp._sha(op), True))
                if f == "json": eq(json.loads(tr["output"])["dry_run"], True)
        sd, seen = mcp.sx.build_sarif_document([{"id": "1.1", "status": "PASS"}], 100.0, {}, pg), []
        def fake(cmd, **kw):
            seen.append((cmd, kw)); P(cmd[cmd.index("--output") + 1]).write_text(json.dumps(sd if "sarif" in cmd else {"benchmark": pg, "results": []}), "utf-8")
            return cp(cmd, 0, "ok password=Leak1 CIS_DB_PASSWORD=Leak2", f"warn {pw}")
        with patch.dict(mcp.os.environ, {"CIS_DB_PASSWORD": pw}), m(fake):
            self.assertNotIn(pw, json.dumps(mcp.build_client_config()) + json.dumps(c(aj, {"target": pw})))
            rj, rs = q(aj, a(lang="fr", mode="ssh", remote="u@h", ssh_port=2222, db_host="db", db_port=5432, db_user="u", db_name="p", sudo=True)), q(sa, a())
        for x in (rj, rs):
            tr = sc(x); eq((x["isError"], tr["exit_code"], len(tr["output_sha256"]), any(s in x["content"][0]["text"] for s in ("Leak1", "Leak2", pw))), (False, 0, 64, False))
        c0, k0 = seen[0]
        eq((sc(rs)["sarif_valid"], k0["shell"], "--sudo" in c0, "--ssh-port" in c0, any(t in mcp.FORBIDDEN or pw in t for cmd, _ in seen for t in cmd)), (True, False, True, True, False))
        with m([subprocess.TimeoutExpired(["x"], 1), cp([], 0, "", "")]):
            eq((sc(q(aj, a()))["exit_code"], sc(q(sa, a()))["sarif_valid"]), (124, False))
        bad = [{"target": "bad"}, a(mode="x"), a(lang="de"), a(ssh_port=True), a(db_port=70000), a(sudo="y"), a(docker="c --apply"), a(password="x")] + [x for fl in mcp.FORBIDDEN for x in (a(docker=fl), {**a(), fl: True})]
        eq({c(aj, x)["error"]["code"] for x in bad} | {c(rm, x)["error"]["code"] for x in ({}, {"report_path": "/no/f"}, {"report_path": __file__, "remediation_format": "yaml"})}, {-32602})

if __name__ == "__main__": unittest.main()
