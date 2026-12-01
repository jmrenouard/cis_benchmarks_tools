#!/usr/bin/env python3
"""CIS agent skills CLI (PSL ONLY)."""
import argparse, json, re, shlex, shutil, sys
from pathlib import Path as P

REPO_ROOT, _S, _M, _A = P(__file__).resolve().parents[1], ".agents/skills", "SKILL.md", "audit_cis.py"
CATALOG = {f"cis-{k}": (tuple(f"{k}{v}" for v in t.split()), c) for k, t, c in (
    ("mariadb", "106 1011", 149), ("mysql", "80 -community84 -enterprise84 -community97 -enterprise97", 359),
    ("postgresql", "16 17 18", 213), ("mongodb", "7 8", 46), ("cassandra", "40 41 50", 60), ("rhel", "8 9 10", 60))}
_rt, _CR = (lambda p: p.read_text("utf-8")), {"-p", "--password", "--db-password"}
def _fm(t):
    m, d, k = re.match(r"\A---\n(.*?)\n--- *(?:\n|\Z)", t.replace("\r", ""), re.S), {}, None
    for l in (m[1].splitlines() if m else ()):
        s = l.strip()
        if not s or s[0] == "#": continue
        if k and l[0] in " \t": d[k] = f"{d[k]} {s}".strip(); continue
        if ":" not in l: return {}
        k, v = map(str.strip, l.split(":", 1))
        d[k] = "" if v in "| > |- >-".split() else (v[1:-1] if len(v) > 1 and v[0] == v[-1] in "'\"" else v)
    return d
def _chk(p, g, vf, ok, ae):
    try: ts = shlex.split(g, comments=True)
    except ValueError as x: return ae(f"{p}:{x}")
    i0 = next((i for i, t in enumerate(ts) if P(t).name in (_A, "audit-cis")), -1)
    if i0 < 0: return
    ar, u = ts[i0 + 1:], set()
    for i, t in enumerate(ar):
        if len(t) < 2 or t[0] != "-": continue
        f, eq, rh = t.partition("="); u.add(f)
        if f in _CR or t[:2] == "-p": ae(f"{p}:cred:{t}")
        elif f not in vf: ae(f"{p}:flag:{f}")
        if f in ("-t", "--target") and (rh if eq else (ar[i + 1:] or [""])[0]) not in ok: ae(f"{p}:target")
    if u & {"-o", "--output"} and u & {"-j", "--output-json"}: ae(f"{p}:-o+-j")
def verify_skills(root=REPO_ROOT):
    r = P(root); sr, e, cv, ck, ok = r / _S, [], set(), 0, set(); ae = e.append
    try: ok = set(json.loads(_rt(r / "conf/mcp_api_executor_presets.json"))["allowed_targets"])
    except Exception as x: ae(f"presets:{x}")
    if len(ok) != 18: ae(f"presets:{len(ok)}")
    sp = r / _A if (r / _A).is_file() else REPO_ROOT / _A
    vf = {"-h", "--help"} | {f for l in re.findall(r"add_argument\([^\n]+", _rt(sp) if sp.is_file() else "") for f in re.findall(r'"(--?[\w-]+)"', l)}
    for sk, (ts, _) in CATALOG.items():
        md = sr / sk / _M
        if not md.is_file(): ae(f"{sk}:missing"); continue
        ck += 1; tx = _rt(md); fm = _fm(tx)
        if fm.get("name") != sk or not fm.get("description", "").strip(): ae(f"{sk}:frontmatter")
        if m := re.search(r"\b(?:ACTION_LOGBOOK|RCA_REGISTER)\b|\b(?:ACT|RCA)-", tx): ae(f"{sk}:leak:{m[0]}")
        for t in ts: cv.add(t) if re.search(rf"(?<![\w-]){t}(?![\w-])", tx) else ae(f"{sk}:target:{t}")
        for m in re.finditer(r"(?ms)^ *(`{3,}|~{3,}) *(?:bash|sh|shell)\b[^\n]*\n(.*?)^ *\1 *$", tx):
            p, rw = f"{sk}:{tx.count(chr(10), 0, m.start()) + 1}", m[2]
            if re.search(r"2>\s*/dev/null", rw): ae(f"{p}:2>/dev/null")
            for g in re.split(r"\|\||&&|[|;\n]", re.sub(r"\\\s*\n", " ", rw)):
                if "audit" in g: _chk(p, g, vf, ok, ae)
    if miss := sorted(ok - cv): ae(f"uncovered:{','.join(miss)}")
    return {"ok": not e, "skills_checked": ck, "targets_covered": len(cv & ok), "errors": e}
def _sync(r, sk, a):
    sr, ac, er, rm, pr, tg, dr = r / _S, [], [], a.uninstall, a.scope == "project", a.target, a.dry_run
    sr_, ae, xp, b = sr.resolve(), er.append, rm and (a.dest or tg == "antigravity"), r if pr else P.home()
    rm_ = lambda p: p.unlink() if p.is_symlink() or p.is_file() else shutil.rmtree(p)
    dm = {"claude": b / ".claude/skills", "gemini": b / ".gemini/skills", "antigravity": sr if pr else b / ".gemini/config/skills"}
    ds = [("custom" if tg == "all" else tg, P(a.dest).expanduser())] if a.dest else [(k, v) for k, v in dm.items() if tg in ("all", k)]
    for c, d in ds:
        dr_ = d.resolve(); ins = sr_ in (dr_, *dr_.parents)
        for s in sk:
            x, y = sr / s, d / s; ex = y.exists() or y.is_symlink()
            try:
                if ins: st = "refused" if xp else "skipped"; xp and ae(f"source:{y}")
                elif rm: st = "missing" if not ex else ("would_uninstall" if dr else (rm_(y) or "uninstalled"))
                elif not (x / _M).is_file(): st = "error"; ae(f"{s}:missing")
                elif ex and not a.force: st = "skipped"
                elif dr: st = f"would_{a.mode}"
                else: d.mkdir(511, True, True); ex and rm_(y); (y.symlink_to(x.resolve(), True) if a.mode == "symlink" else shutil.copytree(x, y)); st = "installed"
            except OSError as z: st = "error"; ae(str(z))
            ac.append({"client": c, "skill": s, "dest": str(y), "status": st})
    return {"ok": not er, "dry_run": dr, "actions": ac, "errors": er}
def main(argv=None):
    p = argparse.ArgumentParser(); g, A = p.add_mutually_exclusive_group(), p.add_argument
    for fn, fs in ((g.add_argument, "--list --verify --uninstall"), (A, "--dry-run --force --json")):
        for f in fs.split(): fn(f, action="store_true")
    for f, *c in (x.split() for x in ("--target all claude gemini antigravity", "--scope project user", "--mode copy symlink")): A(f, choices=c, default=c[0])
    A("--skills", default="all"); A("--dest"); A("--root", default=REPO_ROOT)
    a = p.parse_args(argv); r, v = P(a.root).expanduser(), a.skills.strip()
    sk = list(CATALOG) if v == "all" else list({x.strip(): 0 for x in v.split(",") if x.strip()})
    if not sk or set(sk) - set(CATALOG): print(f"Bad --skills: {a.skills}", file=sys.stderr); return 2
    if a.list:
        xs = [{"name": n, "targets": list(t), "controls": c, "source": str(r / _S / n)} for n in sk for t, c in (CATALOG[n],)]
        q = {"ok": True, "total_skills": len(xs), "total_targets": sum(len(x["targets"]) for x in xs), "total_controls": sum(x["controls"] for x in xs), "skills": xs}
    else: q = verify_skills(r) if a.verify else _sync(r, sk, a)
    J = "\n".join
    if a.json: print(json.dumps(q))
    elif a.list: print(J(f"{s['name']} {s['controls']} {','.join(s['targets'])} {s['source']}" for s in xs))
    elif a.verify: q["ok"] and print("OK")
    else: print(J(f"[{i['status']}] {i['client']} {i['skill']} {i['dest']}" for i in q["actions"]))
    if not a.json and q.get("errors"): print(J(q["errors"]), file=sys.stderr)
    return int(not q["ok"])
if __name__ == "__main__": sys.exit(main())
