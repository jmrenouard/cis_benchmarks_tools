#!/usr/bin/env python3
"""Read-only native MCP JSON-RPC 2.0 stdio server (PSL ONLY)."""
import argparse, hashlib, json, os, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
import audit_cis

PROTOCOL_VERSION, SERVER_NAME, VERSION = "2024-11-05", "cis-benchmarks-tools", audit_cis.__version__
_P, _C, _M = ROOT / "conf/mcp_api_executor_presets.json", ROOT / "docs/MCP_API_EXECUTOR_CONTRACT.md", ROOT / "conf/cis_manifest.json"
RO_ANN, _JM = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True}, "application/json"
_rj = lambda p: json.loads(pathlib.Path(p).read_text("utf-8"))
_jd = lambda x: json.dumps(x, separators=(",", ":"))
_sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest() if p and os.path.isfile(p) else None
_err = lambda rid, c, m: {"jsonrpc": "2.0", "id": rid, "error": {"code": c, "message": str(m)}}
_sc = lambda p, r=(): {"type": "object", "properties": p, "additionalProperties": False, **({"required": list(r)} if r else {})}
class RpcError(Exception):
    def __init__(self, code, msg): super().__init__(msg); self.code, self.msg = code, msg
def _ck(a, ok):
    a = {} if a is None else a
    if not isinstance(a, dict) or any(k not in ok for k in a): raise RpcError(-32602, "Disallowed params")
    return a
def _cs(v, k):
    if not isinstance(v, str) or not v.strip() or any(c in v for c in "\x00\r\n") or v.strip().startswith("-"): raise RpcError(-32602, f"Invalid {k}")
    return v.strip()
def _targets():
    ts = [{"target": k, "script": s, "name": n, "controls": c} for k, (s, n, c) in audit_cis.TARGET_MAP.items()]
    return {"tool": "cis_list_targets", "read_only": True, "total_targets": len(ts), "total_controls": sum(x["controls"] for x in ts), "targets": ts}
def _verify_specs(args):
    a = _ck(args, {"cis_types"})
    raw = "md" if a.get("cis_types") is None else _cs(a["cis_types"], "cis_types").lower()
    fts = ("md", "pdf") if raw == "all" else tuple(t.strip() for t in raw.split(",") if t.strip())
    if not fts or any(t not in ("md", "pdf") for t in fts): raise RpcError(-32602, f"Invalid cis_types: {raw}")
    rfs, inv, sp = sorted((ROOT / "rules").glob("*.json")), [], {"total": 0, "verified": 0, "missing": 0, "corrupted": 0}
    for f in rfs:
        try: d = _rj(f); (not (isinstance(d, list) and d)) and inv.append(f.name)
        except Exception: inv.append(f.name)
    for e in _rj(_M).get("benchmarks", {}).values():
        for ft in fts:
            exp = e.get(f"{ft}_sha256") or e.get(ft)
            if exp:
                sp["total"] += 1; act = _sha(ROOT / "CIS_DATA" / f"{e['stem']}.{ft}")
                sp["missing" if not act else ("verified" if act.lower() == exp.lower() else "corrupted")] += 1
    ok = bool(rfs) and not inv and not sp["corrupted"] and not sp["missing"]
    return {"tool": "cis_verify_specs", "read_only": True, "cis_types": list(fts), "ok": ok, "rules": {"total": len(rfs), "valid": len(rfs) - len(inv), "invalid": inv}, "specs": sp}, not ok

TOOL_DEFINITIONS = [{"name": n, "description": d, "inputSchema": s, "annotations": dict(RO_ANN)} for n, d, s in (
    ("cis_list_targets", "List 18 targets.", _sc({})), ("cis_verify_specs", "Verify rules/specs.", _sc({"cis_types": {"type": "string"}})))]
TOOLS = {"cis_list_targets": lambda a: (_ck(a, set()), _targets())[1:] + (False,), "cis_verify_specs": _verify_specs}
_RS = (("cis://targets", "Targets", _JM, lambda: json.dumps(_targets(), sort_keys=True)),
       ("cis://presets", "Presets", _JM, lambda: _P.read_text("utf-8")), ("cis://contract", "Contract", "text/markdown", lambda: _C.read_text("utf-8")))
RESOURCES = [{"uri": u, "name": n, "mimeType": m} for u, n, m, _ in _RS]
_RES = {u: (m, fn) for u, _, m, fn in _RS}
_ST = {"initialize": {"protocolVersion": PROTOCOL_VERSION, "capabilities": {"tools": {}, "resources": {}}, "serverInfo": {"name": SERVER_NAME, "version": VERSION}},
       "ping": {}, "tools/list": {"tools": TOOL_DEFINITIONS}, "resources/list": {"resources": RESOURCES}}

def handle_request(req):
    if not isinstance(req, dict) or req.get("jsonrpc") != "2.0" or not isinstance(req.get("method"), str):
        return _err(req.get("id") if isinstance(req, dict) else None, -32600, "Invalid Request")
    m, hid, rid = req["method"], "id" in req, req.get("id")
    if m == "notifications/initialized" or (not hid and m.startswith("notifications/")): return None
    p = req.get("params") if isinstance(req.get("params"), dict) else {}
    try:
        if m in _ST: res = _ST[m]
        elif m == "tools/call":
            tn = p.get("name")
            if not isinstance(tn, str): raise RpcError(-32602, "Bad params")
            if tn not in TOOLS: raise RpcError(-32601, f"Unknown tool: {tn}")
            pl, bad = TOOLS[tn](p.get("arguments", {}))
            res = {"content": [{"type": "text", "text": json.dumps(pl, sort_keys=True)}], "structuredContent": pl, "isError": bad}
        elif m == "resources/read":
            u = p.get("uri")
            if u not in _RES: raise RpcError(-32602, f"Unknown URI: {u}")
            res = {"contents": [{"uri": u, "mimeType": _RES[u][0], "text": _RES[u][1]()}]}
        else: raise RpcError(-32601, f"Unknown method: {m}")
        r = {"jsonrpc": "2.0", "id": rid, "result": res}
    except RpcError as e: r = _err(rid, e.code, e.msg)
    except Exception as e: r = _err(rid, -32603, f"Internal error: {e}")
    return r if hid else None

def handle_line(ln):
    if not ln.strip(): return None
    try: return handle_request(json.loads(ln))
    except json.JSONDecodeError: return _err(None, -32700, "Parse error")

def serve_stdio(in_s=None, out_s=None):
    out = out_s or sys.stdout
    for ln in (in_s or sys.stdin):
        r = handle_line(ln)
        if r is not None: out.write(_jd(r) + "\n"); out.flush()
    return 0

def run_health_check():
    c, tg = _rj(_P), _targets(); prs, nt = c.get("presets", {}), tg["total_targets"]
    ok = (c.get("read_only") is True and len(prs) == 4 and nt == 18 and set(c.get("allowed_targets", ())) == set(audit_cis.TARGET_MAP)
          and all(v.get("read_only") and not v.get("mutating") for v in prs.values()) and len(TOOL_DEFINITIONS) >= 2 and all(t["annotations"] == RO_ANN for t in TOOL_DEFINITIONS) and _C.is_file())
    return {"ok": ok, "server": SERVER_NAME, "version": VERSION, "protocol_version": PROTOCOL_VERSION, "read_only": True,
            "targets": nt, "controls": tg["total_controls"], "presets": len(prs), "tools": list(TOOLS), "resources": list(_RES)}

def build_client_config(): return {"mcpServers": {"cis-benchmarks": {"command": "python3", "args": [str(ROOT / "mcp_server.py")], "env": {"CIS_DB_PASSWORD": "${CIS_DB_PASSWORD}"}}}}

def main(argv=None):
    p = argparse.ArgumentParser()
    for f in ("--check", "--print-client-config"): p.add_argument(f, action="store_true")
    p.add_argument("--version", action="version", version=f"cis-mcp-server v{VERSION}")
    a = p.parse_args(argv)
    if a.check: s = run_health_check(); print(_jd(s)); return int(not s["ok"])
    if a.print_client_config: print(json.dumps(build_client_config(), indent=2)); return 0
    return serve_stdio()

if __name__ == "__main__": sys.exit(main())
