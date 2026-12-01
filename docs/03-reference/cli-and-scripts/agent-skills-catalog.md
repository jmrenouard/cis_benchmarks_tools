# Agent Skills Catalog

6 canonical skills and `scripts/install_agent_skills.py` (100% PSL).

## 1. Skills (18 Targets / 887 Controls)

| Skill | Targets | Ctrls | Path |
| :--- | :--- | :---: | :--- |
| `cis-mariadb` | `mariadb106`, `mariadb1011` | 149 | `.agents/skills/cis-mariadb/SKILL.md` |
| `cis-mysql` | `mysql80`, `mysql-community84`, `mysql-enterprise84`, `mysql-community97`, `mysql-enterprise97` | 359 | `.agents/skills/cis-mysql/SKILL.md` |
| `cis-postgresql` | `postgresql16`, `postgresql17`, `postgresql18` | 213 | `.agents/skills/cis-postgresql/SKILL.md` |
| `cis-mongodb` | `mongodb7`, `mongodb8` | 46 | `.agents/skills/cis-mongodb/SKILL.md` |
| `cis-cassandra` | `cassandra40`, `cassandra41`, `cassandra50` | 60 | `.agents/skills/cis-cassandra/SKILL.md` |
| `cis-rhel` | `rhel8`, `rhel9`, `rhel10` | 60 | `.agents/skills/cis-rhel/SKILL.md` |

## 2. Client Destinations

| Client | `--target` | Project | User |
| :--- | :--- | :--- | :--- |
| Claude Code | `claude` | `.claude/skills/` | `~/.claude/skills/` |
| Gemini CLI | `gemini` | `.gemini/skills/` | `~/.gemini/skills/` |
| Antigravity | `antigravity` | `.agents/skills/` | `~/.gemini/config/skills/` |

## 3. CLI Flags & Exit Codes

| Flags | Values | Behavior |
| :--- | :--- | :--- |
| `--list`, `--verify`, `--json` | switches | List, verify 6 files, JSON output. |
| `--target`, `--scope` | `claude\|gemini\|antigravity\|all`, `project\|user` | Client, scope. |
| `--skills`, `--mode` | `<csv\|all>`, `copy\|symlink` | Filter, mode. |
| `--dest`, `--root` | `<dir>` | Dest or repo root. |
| `--dry-run`, `--force`, `--uninstall` | switches | Preview, force, remove. |

Exit codes: `0` success, `1` validation/runtime error, `2` invalid args.

## 4. Security Invariants

- **PSL ONLY:** Standard Library only.
- **Read-Only:** `audit_cis.py`, `mcp_server.py`, `--remediate-dry-run`
  (zero live edits).
- **Secrets:** `CIS_DB_PASSWORD` only (no `-p`/`--password`), intact `stderr`,
  `SecretSanitizer` redaction.

## Related

- [CLI Flags](cli-flags-and-exit-codes.md)
- [Install Skills](../../02-how-to-guides/operations/install-and-use-agent-skills.md)
