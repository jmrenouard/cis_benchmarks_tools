# Tutorials

> [!NOTE]
> Practice CIS audits inside `/tmp/cis-*` before auditing production systems.

| Lesson | Outcome | Commands |
| :--- | :--- | :--- |
| [1. First Local & Docker Audit](01-first-local-and-docker-audit.md) | List 18 targets, run local JSON audit, audit container, verify SVG | `audit_cis.py --local`, `--docker` |
| [2. SARIF & Dry-Run Remediation Lab](02-sarif-and-dry-run-remediation-lab.md) | Export SARIF v2.1.0, generate dry-run `diff`/`sql`/`json` | `sarif_exporter.py`, `--remediate-dry-run` |
| [3. Multi-Engine & Auto-Detect Lab](03-multi-engine-and-auto-detect-lab.md) | Run `--auto-detect`, audit 5 engines, export 5 formats in EN/FR | `--auto-detect`, `-f`, `-l` |
| [4. CIS Sync & Compliance Lab](04-cis-sync-and-compliance-verification-lab.md) | Verify specs, dry-run sync, inspect 5 states, export `ansible`/`shell` | `--verify-cis`, `--sync-cis`, `--from-report` |
| [5. MCP Server & AI Agent Lab](05-mcp-server-and-ai-agent-lab.md) | Run native stdio MCP server, call tools, check SHA-256 | `mcp_server.py --check`, JSON-RPC 2.0 |
| [6. Agent Skills Lab](06-agent-skills-claude-and-gemini-lab.md) | Verify 6 skills, dry-run install, check MCP, uninstall | `install_agent_skills.py` |

## Next Steps

- [How-To Guides](../02-how-to-guides/index.md)
- [Reference](../03-reference/index.md)
- [Explanation](../04-explanation/index.md)
- [Portal](../index.md)
