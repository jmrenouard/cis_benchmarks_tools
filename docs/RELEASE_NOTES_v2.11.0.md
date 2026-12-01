# Release Notes — CIS Benchmarks Tools Suite v2.11.0

**Release Tag:** `v2.11.0` | **Date:** December 2026
**Stability:** Production / Enterprise Stable
**Coverage:** 18 Benchmarks, 887 Controls, 6 DB & OS Families, 4 Transports

---

## Executive Summary

CIS Benchmarks Tools Suite **v2.11.0** adds a native read-only MCP stdio
server and 6 per-technology AI agent skills. It also ships a PSL skills
installer and an enriched bilingual EN/FR documentation portal.

Every runtime component remains **100% Python Standard Library (PSL ONLY)**
with zero external dependencies.

---

## Key Highlights

- **1. Native PSL MCP Server (`mcp_server.py` / `cis-mcp-server`)**: Exposes
  5 read-only tools (`cis_list_targets`, `cis_verify_specs`, `cis_audit_json`,
  `cis_audit_sarif`, `cis_remediate_dry_run`) over JSON-RPC 2.0 stdio.
- **2. MCP Resources & Safety**: Publishes `cis://targets`, `cis://presets`,
  and `cis://contract`. Adds `--check`, `--print-client-config`, strict flag
  allowlisting, and `SecretSanitizer` redaction.
- **3. Six Agent Skills (18/18 Targets, 887/887 Controls)**: Ships skills in
  `.agents/skills/` for `cis-mariadb` (149), `cis-mysql` (359),
  `cis-postgresql` (213), `cis-mongodb` (46), `cis-cassandra` (60), and
  `cis-rhel` (60).
- **4. PSL Skills Installer (`scripts/install_agent_skills.py`)**: Supports
  Claude Code, Gemini CLI, and Antigravity via `--list`, `--verify`,
  `--target`, `--scope`, `--dry-run`, `--uninstall`, and `--json`.
- **5. Enriched EN/FR Documentation Portal**: Delivers **6 Tutorials**,
  **10 How-To Guides**, and the **Agent Skills Reference Catalog** in English
  and French. Fixes `/fr/` portal routing with zero broken links.
- **6. Expanded Release Packaging (`release.yml`)**: Bundles `mcp_server.py`,
  `conf/mcp_api_executor_presets.json`, `conf/cis_manifest.json`,
  `docs/MCP_API_EXECUTOR_CONTRACT.md`, `scripts/install_agent_skills.py`, and
  `.agents/skills/` in tarballs.

---

## Verification & Metrics

- **Unit Tests:** **367+ PSL unit tests** passing, 0 failures, zero external
  dependencies.
- **Pre-Commit:** **8/8 checks PASSED** (`scripts/pre_commit_checks.py`).
- **MCP Health:** `python mcp_server.py --check` returns `ok: true` (5 tools,
  3 resources, 4 read-only presets, 18 targets, 887 controls).
- **Skills Check:** `python scripts/install_agent_skills.py --verify --json`
  confirms 6/6 skills, 18/18 targets, and 0 errors.

---

## Related Documentation

- [Portal Home](index.md) · [MCP Contract](MCP_API_EXECUTOR_CONTRACT.md)
- [MCP Server Lab](01-tutorials/05-mcp-server-and-ai-agent-lab.md)
- [Agent Skills Lab](01-tutorials/06-agent-skills-claude-and-gemini-lab.md)
- [Deploy MCP](02-how-to-guides/operations/deploy-and-connect-mcp-server.md)
- [Install Skills](02-how-to-guides/operations/install-and-use-agent-skills.md)
- [Skills Catalog](03-reference/cli-and-scripts/agent-skills-catalog.md)
