"""Unit and E2E tests for versioned MkDocs Material publishing and IONOS hosting (100% PSL)."""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
HOOKS, BUILD = ROOT / "scripts/mkdocs_hooks.py", ROOT / "scripts/build_versioned_docs.py"
PORTAL, REPO = "https://cis-benchmarks.lightpath.fr", "https://github.com/jmrenouard/cis_benchmarks_tools"


class _Cfg(dict):
    def __getattr__(self, k: str):
        if k in self:
            return self[k]
        raise AttributeError(k)

    __setattr__ = dict.__setitem__


def _load(name: str, path: Path):
    sys.path.insert(0, str(path.parent))
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.remove(str(path.parent))


class TestMkDocsPublishing(unittest.TestCase):
    """Validate mkdocs.yml, hooks, multi-version site builder, and E2E build."""

    def setUp(self) -> None:
        self._td = tempfile.TemporaryDirectory()
        self.tmp = Path(self._td.name)
        self.addCleanup(self._td.cleanup)

    def test_mkdocs_yml_assets_and_requirements(self) -> None:
        mk = (ROOT / "mkdocs.yml").read_text("utf-8")
        toks = (
            PORTAL, "jmrenouard/cis_benchmarks_tools", "docs_dir: docs", "scripts/mkdocs_hooks.py", "name: material",
            "navigation.tabs", "navigation.indexes", "provider: mike", "default: latest", "stylesheets/extra.css",
            "javascripts/katex.js", "katex.min.js", "auto-render.min.js", "admonition", "pymdownx.arithmatex",
            "generic: true", "pymdownx.superfences", "name: mermaid", "class: mermaid", "fence_code_format",
            "*.kdbx", "*.keyx", "*.pid", ".env",
        )
        self.assertTrue(all(t in mk for t in toks))
        soc = re.search(r"(?ms)^  social:\n.*?(?=^\S|\Z)", mk)
        self.assertTrue(soc and "lightpath" in soc.group(0).lower(), "Missing LightPath social link in mkdocs.yml")
        for tok in ("*_fr.md", "fr/", "overview-fr.md", "alternate:", "lang: fr"):
            self.assertIn(tok, mk)
        self.assertNotIn("overview-fr.md", mk.split("\nnav:", 1)[1])
        excl = mk.split("exclude_docs:", 1)[1].split("\nhooks:", 1)[0]
        self.assertTrue("ACTION_LOGBOOK.md" in excl and "RCA_REGISTER.md" in excl)
        self.assertFalse("ACTION_LOGBOOK.md" in mk.split("\nnav:", 1)[1]
                         or "RCA_REGISTER.md" in mk.split("\nnav:", 1)[1])
        nav = re.split(r"\n(?=[A-Za-z0-9_]+:)", mk.split("\nnav:", 1)[1], maxsplit=1)[0].splitlines()
        self.assertEqual([m.group(1).strip() for l in nav if (m := re.match(r"^  -\s+['\"]?([^'\":\n]+?)['\"]?:", l))],
                         ["Home", "Tutorials", "How-To Guides", "Reference", "Explanation", "Releases & Governance"])
        self.assertTrue(all((ROOT / p).is_file() for p in (
            "docs/index.md", "docs/stylesheets/extra.css", "docs/assets/logo.svg", "docs/assets/header-banner.svg")))
        kjs, rq, gi = [(ROOT / p).read_text("utf-8") for p in
                       ("docs/javascripts/katex.js", "requirements-docs.txt", ".gitignore")]
        self.assertTrue("document$.subscribe" in kjs and "renderMathInElement" in kjs and "site_dist/" in gi)
        self.assertTrue(".worktrees/" in gi and all(
            p in rq for p in ("mkdocs>=", "mkdocs-material>=", "pymdown-extensions>=")))

    def test_hooks_alerts_slugify_and_importability_without_mkdocs(self) -> None:
        blk = {m: None for m in ("mkdocs", "mkdocs.structure", "mkdocs.structure.files", "pathspec", "pathspec.gitignore")}
        with patch.dict(sys.modules, blk):
            h = _load("mkdocs_hooks_nodeps", HOOKS)
            try:
                s = ("> [!NOTE]\n> A\n\n> [!TIP]\n> B\n\n> [!IMPORTANT]\n> C\n\n> [!WARNING]\n> D\n\n"
                     "> [!CAUTION]\n> E\n\n```md\n> [!NOTE]\n> K\n```\n")
                out, fen = h.convert_github_alerts(s).split("```md", 1)
                self.assertTrue(all(a in out for a in ("!!! note", "!!! tip", "!!! info", "!!! warning", "!!! danger")))
                self.assertTrue("> [!NOTE]" in fen and not any(
                    f"[!{t}]" in out for t in ("NOTE", "TIP", "IMPORTANT", "WARNING", "CAUTION")))
                self.assertEqual((h.gfm_slugify("Docs & Hub"), h.gfm_slugify("cli_flags"),
                                  h.gfm_slugify("Évaluation (18)")), ("docs--hub", "cli_flags", "évaluation-18"))
                (self.tmp / "docs").mkdir()
                (self.tmp / "docs/index.md").write_text("# H\n", encoding="utf-8")
                cfg = _Cfg({"docs_dir": str(self.tmp / "docs"), "site_url": "", "edit_uri": "", "mdx_configs": {}, "nav": []})
                h.on_config(cfg)
                self.assertEqual(cfg["edit_uri"], "edit/main/docs/")
            finally:
                sys.modules.pop("mkdocs_hooks_nodeps", None)

    def test_hooks_rewrite_relative_links_and_exclusions(self) -> None:
        h = _load("mkdocs_hooks", HOOKS)
        ov = ('<img src="docs/assets/logo.svg" />\n[E](README.md) [F](README_fr.md) [R](ROADMAP.md) [P](docs/index.md) '
              '[S](documentation/specifications/architecture.md) [C](audit_cis.py) [K](s.kdbx) [X](v.keyx) [P](d.pid) '
              '[E](.env) [R](id_rsa) [B](CIS_DATA/b.pdf)\n```md\n[Keep](README_fr.md)\n```\n')
        out, fen = h.rewrite_relative_links(ov, "overview-en.md", ref="v2.10.0").split("```md", 1)
        self.assertTrue(all(x in out for x in (
            '<img src="../assets/logo.svg"', "](overview-en.md)", "](overview-fr.md)", "](ROADMAP.md)",
            "](index.md)", "](specs/architecture.md)", f"]({REPO}/blob/v2.10.0/audit_cis.py)")))
        self.assertTrue("[Keep](README_fr.md)" in fen and not any(
            b in out for b in ("s.kdbx", "v.keyx", "d.pid", "(.env)", "id_rsa", "b.pdf")))
        self.assertIn('<img src="assets/logo.svg"', h.rewrite_relative_links(
            '<img src="docs/assets/logo.svg" />', "overview-en.md", use_directory_urls=False))
        d2 = h.rewrite_relative_links(
            "[R](../../../README.md) [S](../../../documentation/specifications/reporting-and-metrics.md) "
            "[A](../../../audit_cis.py) [Ref](../../03-reference/index.md)",
            "02-how-to-guides/deployment/run-remote-ssh-and-docker-audits.md", ref="main")
        self.assertTrue(all(x in d2 for x in (
            "](../../overview-en.md)", "](../../specs/reporting-and-metrics.md)",
            f"]({REPO}/blob/main/audit_cis.py)", "](../../03-reference/index.md)")))

    def test_hooks_historical_tag_fallbacks_and_nav_pruning(self) -> None:
        h, dd = _load("mkdocs_hooks", HOOKS), self.tmp / "docs"
        for rel in ("README.md", ".agents/AGENTS.md", "reports/mariadb_manual_controls_justification.md",
                    "archive/scripts/standardize_generate_html_report.py", "docs/index.md", "docs/ACTION_LOGBOOK.md",
                    "docs/RELEASE_NOTES_v2.9.0.md", "docs/RELEASE_NOTES_v2.9.1.md", "docs/RELEASE_NOTES_v2.10.0.md"):
            (self.tmp / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.tmp / rel).write_text("# x\n", encoding="utf-8")
        lrw = h.rewrite_relative_links(
            "[A](.agents/AGENTS.md) [M](reports/mariadb_manual_controls_justification.md) "
            "[S](../scripts/standardize_generate_html_report.py)", "ACTION_LOGBOOK.md", ref="v2.9.1", docs_dir=dd)
        self.assertTrue(
            f"{REPO}/blob/v2.9.1/.agents/AGENTS.md" in lrw and "](.agents/AGENTS.md)" not in lrw
            and f"{REPO}/blob/v2.9.1/reports/mariadb_manual_controls_justification.md" in lrw)
        self.assertEqual(h.rewrite_relative_links(
            "[T](01-tutorials/index.md) [H](02-how-to-guides/index.md)", "index.md", ref="v2.9.0",
            docs_dir=dd, available_root_docs=("overview-en.md", "specs/project-governance.md"),
        ), "[T](overview-en.md) [H](overview-en.md)")
        v290_dd = self.tmp / "v290/docs"
        v290_dd.mkdir(parents=True)
        (v290_dd / "index.md").write_text("# Old\n", encoding="utf-8")
        self.assertNotIn("v2.10.0", h.rewrite_relative_links(
            "[Release `v2.10.0`](RELEASE_NOTES_v2.10.0.md)", "index.md", ref="v2.9.0",
            docs_dir=v290_dd, available_root_docs=("overview-en.md", "ROADMAP.md")))
        self.assertEqual(h.rewrite_relative_links("[H](02-how-to-guides/index.md)", "index.md", ref="v2.10.0",
                                                  docs_dir=dd), "[H](specs/execution-contexts.md)")
        self.assertEqual(h.rewrite_relative_links(
            "[R](03-reference/index.md)", "index.md", ref="v2.10.0", docs_dir=dd,
            available_root_docs=("overview-en.md", "specs/benchmark-targets.md")), "[R](specs/benchmark-targets.md)")
        nav = [{"Home": "index.md"}, {"HT": ["02-how-to-guides/x.md"]}, {"Exp": [{"EN": "overview-en.md"},
               {"FR": "overview-fr.md"}]}, {"Releases & Governance": [{"R": "RELEASE_NOTES_v9.9.9.md"},
                                                                     {"Log": "ACTION_LOGBOOK.md"}]}]
        flat = json.dumps(h.prune_nav_for_existing_files(nav, dd, self.tmp))
        pos = [flat.index(f"RELEASE_NOTES_{v}.md") for v in ("v2.10.0", "v2.9.1", "v2.9.0")]
        self.assertTrue("Home" in flat and "HT" not in flat and "overview-en.md" in flat and "overview-fr.md" not in flat)
        self.assertEqual((pos, "v9.9.9" not in flat), (sorted(pos), True))

    def test_hooks_on_config_and_virtual_edit_url(self) -> None:
        h, dd = _load("mkdocs_hooks", HOOKS), self.tmp / "docs"
        dd.mkdir()
        (dd / "index.md").write_text("# H\n", encoding="utf-8")
        pg = types.SimpleNamespace(file=types.SimpleNamespace(src_uri="overview-en.md", src_path="overview-en.md"), edit_url="x")
        for ref, uri, eurl in (("WORKTREE", "edit/main/docs/", f"{REPO}/edit/main/README.md"), ("v2.10.0", "", None)):
            with patch.dict(os.environ, {"CIS_DOCS_REF": ref, "CIS_DOCS_SITE_URL": f"{PORTAL}/main"}):
                cfg = _Cfg({"docs_dir": str(dd), "site_url": "", "edit_uri": "x", "repo_url": REPO,
                            "mdx_configs": {"toc": {}}, "nav": [{"Home": "index.md"}]})
                h.on_config(cfg)
                h.on_page_markdown("# O\n", pg, cfg, None)
                self.assertEqual((cfg["edit_uri"], cfg["site_url"], pg.edit_url), (uri, f"{PORTAL}/main/", eurl))
                self.assertIs(cfg["mdx_configs"]["toc"]["slugify"], h.gfm_slugify)
        fr_cfg = _Cfg({"docs_dir": str(dd), "site_url": "", "repo_url": REPO, "theme": {"language": "fr"},
                       "extra": {"alternate": [{"lang": "en", "link": "../"}, {"lang": "fr", "link": "./"}]},
                       "mdx_configs": {"toc": {}}, "nav": [{"Home": "index.md"}]})
        with patch.dict(os.environ, {"CIS_DOCS_REF": "main", "CIS_DOCS_SITE_URL": f"{PORTAL}/main/fr"}):
            h.on_config(fr_cfg)
        self.assertEqual((h._lang(fr_cfg), fr_cfg["extra"]["alternate"]),
                         ("fr", [{"lang": "en", "link": "/main/"}, {"lang": "fr", "link": "/main/fr/"}]))
        self.assertEqual(fr_cfg["extra"]["seo_hreflang"], [
            {"lang": "en", "href": f"{PORTAL}/main/"},
            {"lang": "fr", "href": f"{PORTAL}/main/fr/"},
            {"lang": "x-default", "href": f"{PORTAL}/main/"},
        ])
        self.assertEqual(fr_cfg["extra"]["cf_beacon_token"], h.DEFAULT_CF_BEACON_TOKEN)
        self.assertEqual(fr_cfg["extra"]["homepage_title"], "CIS Benchmarks Tools — Durcissement & Audit CIS")
        fr_rw = h.rewrite_relative_links(
            "[EN](README.md) [Idx](docs/fr/index.md) [Pub](docs/PUBLISHING.md)", "overview-fr.md",
            ref="main", docs_dir=dd, available_root_docs=("overview-fr.md",),
            included_docs=("index.md", "overview-fr.md"), lang="fr")
        self.assertEqual(
            fr_rw, f"[EN]({REPO}/blob/main/README.md) [Idx](index.md) [Pub]({REPO}/blob/main/docs/PUBLISHING.md)")
        (dd / "fr").mkdir()
        (dd / "fr/index.md").write_text("# FR\n", encoding="utf-8")
        (dd / "fr/01-tutoriels").mkdir()
        (dd / "fr/01-tutoriels/01-demo.md").write_text("# D\n", encoding="utf-8")
        (dd / "fr/g").mkdir()
        (dd / "fr/g/1.md").write_text("#\n", "utf-8")
        inc = ("index.md", "overview-fr.md", "01-tutoriels/01-demo.md", "g/1.md")
        self.assertEqual(h.rewrite_relative_links(
            "[T](01-tutoriels/01-demo.md) [O](../../README_fr.md)", "index.md", ref="main", docs_dir=dd,
            available_root_docs=("overview-fr.md",), included_docs=inc, lang="fr",
        ), "[T](01-tutoriels/01-demo.md) [O](overview-fr.md)")
        self.assertEqual(h.rewrite_relative_links(
            "[H](../index.md) [G](../g/1.md)", "01-tutoriels/01-demo.md", ref="main", docs_dir=dd, included_docs=inc, lang="fr",
        ), "[H](../index.md) [G](../g/1.md)")
        self.assertNotIn("v2.11.0", h.rewrite_relative_links(
            "[R](RELEASE_NOTES_v2.11.0.md)", "index.md", ref="v2.10.0", docs_dir=dd, available_root_docs=("ROADMAP.md",)))
        (dd / "e.md").write_text("#\n", "utf-8")
        fn = [{"T": ["01-tutoriels/01-demo.md", "e.md"]}]
        self.assertEqual(h.prune_nav_for_existing_files(fn, dd, self.tmp, "fr"), [{"T": ["01-tutoriels/01-demo.md"]}])
        self.assertEqual(h.prune_nav_for_existing_files(fn, self.tmp / "no", self.tmp, "fr"), [])
        pg.file.src_uri = "01-tutoriels/01-demo.md"
        with patch.dict(os.environ, {"CIS_DOCS_REF": "main"}):
            h.on_page_markdown("# D\n", pg, fr_cfg, None)
        self.assertEqual(pg.edit_url, f"{REPO}/edit/main/docs/fr/01-tutoriels/01-demo.md")
        for d_p in ("03-reference", "fr/03-reference"):
            (dd / d_p).mkdir()
            (dd / d_p / "index.md").write_text("# Ref\n", "utf-8")
        (dd / "MCP_API_EXECUTOR_CONTRACT.md").write_text("# C\n", "utf-8")
        ec = _Cfg({"docs_dir": str(dd), "site_url": f"{PORTAL}/v2.11.0/", "theme": {"language": "en"}})
        fc = _Cfg({"docs_dir": str(dd), "site_url": f"{PORTAL}/v2.11.0/fr/", "theme": {"language": "fr"}})
        self.assertEqual(h.resolve_page_hreflang("03-reference/index.md", ec)[1]["href"], f"{PORTAL}/v2.11.0/fr/03-reference/")
        self.assertEqual(h.resolve_page_hreflang("03-reference/index.md", fc)[0]["href"], f"{PORTAL}/v2.11.0/03-reference/")
        self.assertEqual(len(h.resolve_page_hreflang("MCP_API_EXECUTOR_CONTRACT.md", ec)), 2)

    def test_hooks_on_files_excludes_private_files_and_mounts_virtual_docs(self) -> None:
        h = _load("mkdocs_hooks", HOOKS)
        (self.tmp / "docs").mkdir()
        for rel in ("README.md", "README_fr.md", "ROADMAP.md", "documentation/specifications/architecture.md"):
            (self.tmp / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.tmp / rel).write_text("# Doc\n", encoding="utf-8")
        mk_pkg, mk_str, mk_files = (types.ModuleType(n) for n in ("mkdocs", "mkdocs.structure", "mkdocs.structure.files"))
        inc = types.SimpleNamespace(INCLUDED="included", EXCLUDED="excluded")

        class _File:
            def __init__(self, uri: str, abs_src_path: str = "") -> None:
                self.src_uri, self.abs_src_path, self.inclusion = uri, abs_src_path, inc.INCLUDED

            @classmethod
            def generated(cls, _cfg, uri: str, abs_src_path: str = ""):
                return cls(uri, abs_src_path)

        class _Files(list):
            def get_file_from_path(self, uri: str):
                return next((f for f in self if f.src_uri == uri), None)

        mk_files.File, mk_files.Files, mk_files.InclusionLevel = _File, _Files, inc
        mk_pkg.structure, mk_str.files = mk_str, mk_files
        bad = ("a.log", "manual.pdf", "CIS_DATA/b.pdf", "s.kdbx", "v.keyx", "d.pid", ".env", ".env.prod", "id_rsa", "id_rsa.pub")
        seeded = [_File("index.md"), *(_File(u) for u in bad)]
        with patch.dict(sys.modules, {"mkdocs": mk_pkg, "mkdocs.structure": mk_str, "mkdocs.structure.files": mk_files}):
            res = h.on_files(_Files(seeded), _Cfg({"docs_dir": str(self.tmp / "docs")}))
            fr_seeded = [_File(u) for u in ("index.md", "03-reference/index.md", "fr/03-reference/index.md", "a.log", "manual.pdf")]
            fr_res = h.on_files(_Files(fr_seeded), _Cfg({"docs_dir": str(self.tmp / "docs"), "theme": {"language": "fr"}}))
        uris = {f.src_uri for f in res}
        self.assertTrue({"index.md", "overview-en.md", "ROADMAP.md", "specs/architecture.md"} <= uris)
        self.assertNotIn("overview-fr.md", uris)
        self.assertFalse(any(u in uris for u in bad))
        self.assertTrue(all(f.inclusion == inc.EXCLUDED for f in seeded[1:]))
        fr_uris = {f.src_uri for f in fr_res}
        self.assertTrue({"index.md", "overview-fr.md", "03-reference/index.md"} <= fr_uris and not {"fr/03-reference/index.md", "a.log", "manual.pdf"} & fr_uris)

    def test_builder_semver_manifest_htaccess_redirect_zip_and_privacy(self) -> None:
        b = _load("build_versioned_docs", BUILD)
        self.assertEqual((b.parse_semver_tag("v2.10.0"), b.parse_semver_tag("main")), ((2, 10, 0), None))
        man = b.build_versions_manifest(["v2.9.0", "v2.10.0", "v2.9.1"], include_main=True)
        self.assertEqual(([e["version"] for e in man], man[0]["aliases"], man[-1]["aliases"]),
                         (["v2.10.0", "v2.9.1", "v2.9.0", "main"], ["latest"], ["dev"]))
        self.assertEqual(b.build_versions_manifest([], include_main=True)[0]["aliases"], ["latest", "dev"])
        ht = b.render_htaccess("v2.10.0", main_version="main")
        self.assertTrue(all(t in ht for t in (
            "Options -Indexes -MultiViews", "DirectoryIndex index.html", "RewriteEngine On", "R=301", "R=302",
            "ACTION_LOGBOOK|RCA_REGISTER", "R=404,L",
            "adr-002-diataxis-versioned-mkdocs-publishing", "adr-002-versioned-mkdocs-publishing/", "R=301,L",
            "RewriteRule ^([^/]+)/fr/fr/(.*)$ /$1/fr/$2 [R=301,L]",
            "^latest(?:/(.*))?$", "/v2.10.0/$1", "^dev(?:/(.*))?$", "/main/$1",
            "ErrorDocument 404 /v2.10.0/404.html", "max-age=300",
            "SetEnvIf Request_URI", 'X-Robots-Tag "noindex, follow" env=NOINDEX_DOC', "no-cache, no-store, must-revalidate")))
        self.assertNotIn("<If ", ht)
        self.assertIn("Sitemap: https://cis-benchmarks.lightpath.fr/sitemap.xml", b.render_robots_txt(PORTAL))
        self.assertIn("<sitemapindex", b.render_root_sitemap_xml([f"{PORTAL}/v2.10.0/sitemap.xml"]))
        self.assertIn(f"{PORTAL}/v2.10.0/", b.render_llms_txt(PORTAL, "v2.10.0"))
        self.assertIn("26999CE6D22B64092F4F3CB9159AC386", b.BINGSITEAUTH_XML)
        rd = b.render_redirect_html("/v2.10.0/", "CIS Docs")
        self.assertTrue("<!doctype html>" in rd.lower() and "/v2.10.0/" in rd and 'http-equiv="refresh"' in rd.lower())
        evil, repo, priv = self.tmp / "e.zip", self.tmp / "repo", self.tmp / "priv"
        with zipfile.ZipFile(evil, "w") as zf:
            zf.writestr("../x.txt", "bad")
        with self.assertRaises(ValueError):
            b._safe_extract_zip(evil, self.tmp / "out")
        for s in ("docs", "scripts", "rules", "CIS_DATA", ".git"):
            (repo / s).mkdir(parents=True)
        for bad in (repo, self.tmp, repo / "docs", repo / "CIS_DATA", repo / ".git"):
            with self.assertRaisesRegex(ValueError, "protected"):
                b.build_versioned_site(repo_root=repo, output_dir=bad, skip_tags=True)
        for i, name in enumerate((".env", "run.log", "report.pdf", "CIS_DATA/spec.pdf", "v.kdbx", "k.keyx", "d.pid", "id_rsa")):
            sub = priv / str(i) / Path(name).parent
            sub.mkdir(parents=True, exist_ok=True)
            (priv / str(i) / name).write_text("S=1\n", encoding="utf-8")
            with self.assertRaises(RuntimeError):
                b.assert_no_private_files(priv / str(i))

    def test_builder_e2e_multi_version_worktree_and_tags(self) -> None:
        if importlib.util.find_spec("mkdocs") is None or not (ROOT / ".git").exists() or not shutil.which("git"):
            self.skipTest("mkdocs and git required")
        tags = set(subprocess.run(["git", "-C", str(ROOT), "tag", "--list"],
                                  capture_output=True, text=True).stdout.splitlines())
        if not {"v2.10.0", "v2.9.1", "v2.9.0"}.issubset(tags):
            self.skipTest("Tags unavailable")
        out = self.tmp / "site_dist"
        proc = subprocess.run(
            [sys.executable, str(BUILD), "--output", str(out), "--base-url", PORTAL,
             "--main-ref", "WORKTREE", "--tags", "v2.10.0", "v2.9.1", "v2.9.0"],
            cwd=str(ROOT), capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(all((out / r).is_file() for r in (
            "versions.json", "index.html", ".htaccess", "robots.txt", "sitemap.xml", "llms.txt", "BingSiteAuth.xml",
            "latest/index.html", "dev/index.html", "main/index.html",
            "main/fr/index.html", "main/fr/01-tutoriels/05-lab-serveur-mcp-et-agents-ia/index.html",
            "main/fr/02-guides-pratiques/exploitation/deployer-et-connecter-serveur-mcp/index.html",
            "main/fr/03-reference/catalogue-skills-agents/index.html",
            "main/stylesheets/extra.css", "main/javascripts/katex.js",
            "main/fr/stylesheets/extra.css", "main/fr/javascripts/katex.js",
            "v2.10.0/index.html", "v2.9.1/index.html", "v2.9.0/index.html",
            "v2.10.0/fr/index.html", "v2.9.1/fr/index.html", "v2.9.0/fr/index.html")))
        for lang, rel in (
            ("en", "main/index.html"), ("fr", "main/fr/index.html"),
            ("en", "v2.10.0/index.html"), ("fr", "v2.10.0/fr/index.html"),
        ):
            ver = rel.split("/", 1)[0]
            html_txt = (out / rel).read_text("utf-8")
            head = html_txt[:4000]
            self.assertIn(f'lang="{lang}"', head)
            self.assertIn(f'href="{PORTAL}/{ver}/" hreflang="en"', head)
            self.assertIn(f'href="{PORTAL}/{ver}/fr/" hreflang="fr"', head)
            self.assertIn(f'href="{PORTAL}/{ver}/" hreflang="x-default"', head)
            self.assertIn('property="og:title"', head)
            self.assertIn('name="twitter:card"', head)
            self.assertIn('"@type":"SoftwareApplication"', head)
            self.assertIn("4f21dfaecbf84a1ead1f66472f9ee343", html_txt)
        v210_en = (out / "v2.10.0/index.html").read_text("utf-8")[:2000]
        v210_fr = (out / "v2.10.0/fr/index.html").read_text("utf-8")[:2000]
        self.assertIn("<title>CIS Benchmarks Tools Suite Documentation</title>", v210_en)
        self.assertIn("<title>CIS Benchmarks Tools — Durcissement & Audit CIS</title>", v210_fr)
        self.assertNotIn("<title>Accueil</title>", v210_fr)
        for p_rel in ("main/03-reference/index.html", "main/fr/03-reference/index.html"):
            h_txt = (out / p_rel).read_text("utf-8")[:3000]
            self.assertIn(f'href="{PORTAL}/main/03-reference/" hreflang="en"', h_txt)
            self.assertIn(f'href="{PORTAL}/main/fr/03-reference/" hreflang="fr"', h_txt)
        mc = (out / "main/MCP_API_EXECUTOR_CONTRACT/index.html").read_text("utf-8")[:3000]
        self.assertTrue(f'href="{PORTAL}/main/MCP_API_EXECUTOR_CONTRACT/" hreflang="en"' in mc and 'hreflang="fr"' not in mc)
        for leak in (
            "main/overview-fr/index.html", "main/fr/overview-en/index.html",
            "main/fr/01-tutorials/index.html", "main/fr/04-explanation/index.html", "main/fr/fr",
        ):
            self.assertFalse((out / leak).exists(), leak)
        self.assertIn("RewriteRule ^([^/]+)/fr/fr/(.*)$", (out / ".htaccess").read_text("utf-8"))
        man = json.loads((out / "versions.json").read_text("utf-8"))
        self.assertEqual([e["version"] for e in man], ["v2.10.0", "v2.9.1", "v2.9.0", "main"])
        self.assertTrue("latest" in man[0]["aliases"] and "dev" in man[-1]["aliases"])
        self.assertNotIn("v2.10.0", (out / "v2.9.0/index.html").read_text("utf-8"))
        self.assertNotIn("v2.10.0", (out / "v2.9.1/index.html").read_text("utf-8"))

    def test_mkdocs_fr_yml_isolation_and_config(self) -> None:
        fr_cfg = (ROOT / "mkdocs.fr.yml").read_text("utf-8")
        soc = re.search(r"(?ms)^  social:\n.*?(?=^\S|\Z)", fr_cfg)
        self.assertTrue(soc and "lightpath" in soc.group(0).lower(), "Missing LightPath social link in mkdocs.fr.yml")
        for tok in (
            "language: fr", "https://cis-benchmarks.lightpath.fr/fr/", "provider: mike",
            "*_en.md", "overview-en.md", "01-tutorials/", "02-how-to-guides/",
            "03-reference/", "04-explanation/", "ROADMAP.md",
            "alternate:", "link: ../", "link: ./",
            "Accueil: index.md", "Tutoriels:", "Guides pratiques:",
        ):
            self.assertIn(tok, fr_cfg)
        self.assertNotIn("01-tutorials/01-", fr_cfg)
        self.assertNotIn("fr/", fr_cfg.split("\nnav:", 1)[1])


if __name__ == "__main__":
    unittest.main()
