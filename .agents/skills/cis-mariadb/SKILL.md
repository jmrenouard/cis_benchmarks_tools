---
name: cis-mariadb
description: "Runs read-only CIS audits, SARIF v2.1.0 exports, and dry-run hardening for MariaDB 10.6 and 10.11 (149 controls) across Local, Docker, and SSH in Claude Code, Gemini CLI, and Antigravity."
---

# CIS MariaDB Audit Skill

Run read-only CIS audits, SARIF v2.1.0 exports, and dry-run remediations for MariaDB 10.6 and 10.11 via `audit_cis.py` (100% PSL ONLY).

## 1. Targets (149 Controls)

| Target | Benchmark | Controls | Rule Spec |
| :--- | :--- | :---: | :--- |
| `mariadb106` | MariaDB 10.6 (CIS v1.1.0) | 74 | `rules/mariadb_106.json` |
| `mariadb1011` | MariaDB 10.11 (CIS v1.0.0) | 75 | `rules/mariadb_1011.json` |

Verify version (`SELECT VERSION();`) and confirm keys with `python3 audit_cis.py --list-targets`.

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
python3 audit_cis.py -t mariadb1011 --local -u root --defaults-file ~/.my.cnf -f json -o m1011.json
# Docker
python3 audit_cis.py -t mariadb106 -c mariadb106 -u root -f html -o m106.html
# SSH
python3 audit_cis.py -t mariadb1011 -m ssh -r ops@db-host -i ~/.ssh/id_ed25519 --sudo -u root -f json -o m1011-ssh.json
# SSH + Docker
python3 audit_cis.py -t mariadb106 -m ssh -r ops@db-host -c mariadb106 -u root -f sarif -o m106.sarif
```

## 4. SARIF & Dry-Run Remediation

Export SARIF v2.1.0 and build zero-mutation previews (`--remediation-format`: `diff`, `sql`, `ansible`, `json`):

```bash
python3 audit_cis.py -t mariadb1011 --local -u root --defaults-file ~/.my.cnf -f sarif -o m1011.sarif
python3 audit_cis.py --remediate-dry-run --from-report m1011.json -t mariadb1011 --remediation-format diff --remediation-output m1011.diff
```

## 5. MCP Tools (`mcp_server.py`)

Verify `python3 mcp_server.py --check`, then call read-only tools `cis_audit_json`, `cis_audit_sarif`, or `cis_remediate_dry_run`:

```json
{"target": "mariadb1011", "mode": "local", "db_user": "root", "defaults_file": "~/.my.cnf", "output_path": "m1011.json"}
```

## 6. Verification & MariaDB Triage

- **Verify**: Exit `0`, 5 states (`Pass`, `Fail`, `Error`, `Manual`, `Not Applicable`), and `sarif_exporter.validate_sarif_document`.
- **`results` dict format**: MariaDB emits `results` as `dict[category, list[control]]` with top-level `target`; flatten with `sarif_exporter.normalize_control_results`.
- **Client / Socket**: Install `mariadb` (`rc 127` / `MISSING_BINARY`, fallback `mysql`); pass `-H 127.0.0.1 -P 3306` on socket mismatch (`CONNECTION_ERROR`).
- **Auth / Sudo**: Use `--sudo` for `/etc/mysql` checks; check `chmod 600 ~/.my.cnf` or `CIS_DB_PASSWORD`.

Refs: `docs/03-reference/configuration/targets-and-transport-matrix.md`, `docs/MCP_API_EXECUTOR_CONTRACT.md`.
