"""Tests for agent skills CLI (PSL ONLY)."""
import ast, contextlib as cl, io, json, shutil, subprocess as sp, sys, tempfile, unittest as ut
from pathlib import Path as P
from unittest.mock import patch

sys.path.insert(0, str(P(__file__).resolve().parents[1] / "scripts")); import install_agent_skills as sk
R, M, rt, wt = sk.REPO_ROOT, sk._M, sk._rt, lambda p, s: p.write_text(s, "utf-8")

class TestAgentSkills(ut.TestCase):
    def test_cli_and_psl(self):
        eq, R0, R1, CS, f_, ex = self.assertEqual, "cis-postgresql", "cis-rhel", ".claude/skills", P.is_file, P.exists
        ok = set(getattr(sys, "stdlib_module_names", "argparse json pathlib re shlex shutil sys".split()))
        I, F = ast.Import, ast.ImportFrom
        eq({x.split(".")[0] for n in ast.walk(ast.parse(rt(P(sk.__file__)))) for x in ([a.name for a in n.names] if type(n) is I else [n.module] if type(n) is F and n.module else [])} - ok, set())
        td = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, td)
        r = P(td); c, h, sr = r / "c", r / "h", r / sk._S; hg = h / ".gemini"; (r / "conf").mkdir()
        shutil.copy(R / "conf/mcp_api_executor_presets.json", r / "conf")
        for n, (ts, _) in sk.CATALOG.items(): (sr / n).mkdir(511, True); wt(sr / n / M, f"---\nname: {n}\ndescription: {n}\n---\n```sh\n" + "\n".join(f"audit_cis.py -t {t}" for t in ts) + "\n```\n")
        def rj(*a):
            o = io.StringIO()
            with cl.redirect_stdout(o), cl.redirect_stderr(io.StringIO()): rc = sk.main(["--root", td, *a, "--json"])
            return rc, json.loads(o.getvalue())
        rc_, st = (lambda *a: rj(*a)[0]), (lambda d: [a["status"] for a in d["actions"]])
        U, T, SC, V, DR, SK = "--uninstall --target --scope --verify --dry-run --skills".split()
        K1, K2, D, PR = (SK, R1), (SK, f"{R0},{R1}"), ("--dest", str(c)), (T, "all", SC, "project")
        lr, ld = rj("--list")
        eq((lr, len(ld["skills"]), ld["total_skills"], ld["total_targets"], ld["total_controls"], rj(V)), (0, 6, 6, 18, 887, (0, {"ok": True, "skills_checked": 6, "targets_covered": 18, "errors": []})))
        md, d1 = sr / R1 / M, c / R1 / M; o = rt(md)
        for tag, txt in (("frontmatter", "---\nname: Bad\n---"), ("leak:", f"{o}\nACT-1"), ("target:rhel10", o.replace("10", "9")), *(("-o+-j" if x[1] == "o" else x.split()[0], o.replace("rhel8", f"rhel8 {x}")) for x in ("-p x", "--password x", "--db-password x", "2>/dev/null", "--bogus", "-o a -j b"))):
            wt(md, txt); rc, d = rj(V); eq((rc, tag in " ".join(d["errors"])), (1, True), tag)
        wt(md, o); eq(sp.call([sys.executable, sk.__file__, SK, "x"], stderr=sp.DEVNULL), 2)
        eq(([st(rj(T, "claude", *D, *K2, "--mode", m, DR)[1])[0] for m in ("copy", "symlink")], ex(c), rc_(*D, *K2), f_(c / R0 / M), f_(d1), ex(c / "cis-mariadb")), (["would_copy", "would_symlink"], False, 0, True, True, False))
        wt(d1, "old"); eq((rc_(*D, *K1), rt(d1), rc_(*D, *K1, "--force"), R1 in rt(d1)), (0, "old", 0, True))
        rc, d = rj(*PR, *K1)
        with patch.object(P, "home", return_value=h): ur, ud = rj(*PR[:3], "user", *K1, DR)
        eq((rc, st(d), ur, [P(a["dest"]).parent for a in ud["actions"]]), (0, ["installed"] * 2 + ["skipped"], 0, [h / CS, hg / "skills", hg / "config/skills"]))
        u = lambda *a: rc_(U, *a, *K1)
        eq((rc_(U, *D, *K2), ex(c / R1), u(*PR), f_(md), ex(r / CS / R1), u(T, "antigravity", SC, PR[3]), u(D[0], str(sr)), f_(md)), (0, False, 0, True, False, 1, 1, True))
    def test_live_catalog(self):
        self.assertEqual((all((R / sk._S / n / M).is_file() for n in sk.CATALOG), sk.verify_skills(R)), (True, {"ok": True, "skills_checked": 6, "targets_covered": 18, "errors": []}))
if __name__ == "__main__": ut.main()
