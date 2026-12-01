---
name: cis-mysql
description: "Runs read-only CIS audits, SARIF v2.1.0 exports, and dry-run hardening for MySQL 8.0, 8.4 LTS, and 9.7 Community and Enterprise (5 targets, 359 controls) in Claude Code, Gemini CLI, and Antigravity."
---

# CIS MySQL Audit Skill

Run read-only CIS audits, SARIF v2.1.0 exports, and dry-run remediations across all 5 MySQL targets via `audit_cis.py` (100% PSL ONLY).

## 1. Targets (359 Controls)

| Target | Benchmark | Controls | Rule Spec |
| :--- | :--- | :---: | :--- |
| `mysql80` | MySQL Enterprise 8.0 (CIS v1.5.0) | 70 | `rules/mysql_80.json` |
| `mysql-community84` | MySQL Community 8.4 LTS (CIS v1.1.0) | 79 | `rules/mysql_community_84.json` |
| `mysql-enterprise84` | MySQL Enterprise 8.4 LTS (CIS v1.1.0) | 70 | `rules/mysql_enterprise_84.json` |
| `mysql-community97` | MySQL Community 9.7 (CIS v1.0.0) | 70 | `rules/mysql_community_97.json` |
| `mysql-enterprise97` | MySQL Enterprise 9.7 (CIS v1.0.0) | 70 | `rules/mysql_enterprise_97.json` |

**Community vs Enterprise**: Check `SELECT @@version, @@version_comment;`. Use `mysql-community*` for GPL builds (8.4 has 79 controls) and `mysql80` / `mysql-enterprise*` for commercial builds (Enterprise Audit, Firewall, Masking).

## 2. Safe Credentials

- Use `CIS_DB_PASSWORD` env var or `--defaults-file ~/.my.cnf` (`chmod 600 ~/.my.cnf`, `[client]` block).
- Never pass `-p`, `--password`, or `--db-password` in `argv`; avoid persistent `MYSQL_PWD` (CIS 1.4).
- Never combine `-o`/`--output` with `-j`/`--output-json`; keep stderr intact.

```bash
chmod 600 ~/.my.cnf && export CIS_DB_PASSWORD
```

## 3. Four-Tier Transports

```bash
# Local
python3 audit_cis.py -t mysql-community84 --local -u root --defaults-file ~/.my.cnf -f json -o my84.json
# Docker
python3 audit_cis.py -t mysql80 -c mysql80 -u root -f html -o my80.html
# SSH
python3 audit_cis.py -t mysql-enterprise84 -m ssh -r ops@db-host -i ~/.ssh/id_ed25519 --sudo -u root -f json -o mye84.json
# SSH + Docker
python3 audit_cis.py -t mysql-community97 -m ssh -r ops@db-host -c mysql97 -u root -f sarif -o myc97.sarif
```

## 4. SARIF & Dry-Run Remediation

Export SARIF v2.1.0 and build zero-mutation plans (`--remediation-format`: `diff`, `sql`, `ansible`, `json`; uses `SET PERSIST` on 8.0+):

```bash
python3 audit_cis.py -t mysql-enterprise97 --local -u root --defaults-file ~/.my.cnf -f sarif -o mye97.sarif
python3 audit_cis.py --remediate-dry-run --from-report my84.json -t mysql-community84 --remediation-format diff --remediation-output my84.diff
```

## 5. MCP Tools (`mcp_server.py`)

Verify `python3 mcp_server.py --check`, then call read-only tools `cis_audit_json`, `cis_audit_sarif`, or `cis_remediate_dry_run`:

```json
{"target": "mysql-community84", "mode": "local", "db_user": "root", "defaults_file": "~/.my.cnf", "output_path": "my84.json"}
```

## 6. Verification & MySQL Triage

- **Verify**: Exit `0`, flat JSON `results` list with `overall_score`, 5 states (`Pass`, `Fail`, `Error`, `Manual`, `Not Applicable`), and `sarif_exporter.validate_sarif_document`.
- **Edition mismatch**: Enterprise plugin failures on Community servers indicate wrong target key; switch to `mysql-community*`.
- **Auth / Client**: On `Access denied` or `caching_sha2_password` (`AUTH_FAILURE`), check `CIS_DB_PASSWORD`, `~/.my.cnf`, or TLS; confirm `mysql` binary (`rc 127`), `-H 127.0.0.1 -P 3306`, and `--sudo` for `/etc/my.cnf`.

Refs: `docs/03-reference/configuration/targets-and-transport-matrix.md`, `docs/MCP_API_EXECUTOR_CONTRACT.md`.
