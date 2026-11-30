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
        ok = set(getattr(sys, "stdlib_module_names", {"argparse", "hashlib", "json", "os", "pathlib", "sys"})) | {p.stem for p in ROOT.glob("*.py")}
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

if __name__ == "__main__": unittest.main()
