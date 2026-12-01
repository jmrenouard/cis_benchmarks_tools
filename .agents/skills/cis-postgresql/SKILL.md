---
name: cis-postgresql
description: "Runs read-only CIS audits, SARIF v2.1.0 exports, and dry-run hardening for PostgreSQL 16, 17, and 18 (213 controls) across Local, Docker, and SSH in Claude Code, Gemini CLI, and Antigravity."
---

# CIS PostgreSQL Audit Skill

Run read-only CIS audits, SARIF v2.1.0 exports, and dry-run remediations for PostgreSQL 16, 17, and 18 via `audit_cis.py` (100% PSL ONLY).

## 1. Targets (213 Controls)

| Target | Benchmark | Controls | Rule Spec |
| :--- | :--- | :---: | :--- |
| `postgresql16` | PostgreSQL 16 (CIS v1.1.0) | 71 | `rules/postgresql_16.json` |
| `postgresql17` | PostgreSQL 17 (CIS v1.1.0) | 71 | `rules/postgresql_17.json` |
| `postgresql18` | PostgreSQL 18 (CIS v1.0.0) | 71 | `rules/postgresql_18.json` |

Check major release (`SHOW server_version;`) and confirm keys via `python3 audit_cis.py --list-targets`.

## 2. Safe Credentials

- Use `CIS_DB_PASSWORD` env var or `--defaults-file ~/.pgpass` (`chmod 600 ~/.pgpass`, `host:port:database:user:password`).
- Pass `-u postgres -D postgres` (or a read-only audit role); never pass `-p`, `--password`, or `--db-password` in `argv`, and avoid persistent `PGPASSWORD` (CIS 1.6).
- Never combine `-o`/`--output` with `-j`/`--output-json`; keep stderr intact.

```bash
chmod 600 ~/.pgpass && export CIS_DB_PASSWORD
```

## 3. Four-Tier Transports

```bash
# Local
python3 audit_cis.py -t postgresql17 --local --sudo -u postgres -D postgres --defaults-file ~/.pgpass -f json -o pg17.json
# Docker
python3 audit_cis.py -t postgresql16 -c postgres16 -u postgres -D postgres -f html -o pg16.html
# SSH
python3 audit_cis.py -t postgresql18 -m ssh -r ops@pg-host -i ~/.ssh/id_ed25519 --sudo -u postgres -D postgres -f json -o pg18.json
# SSH + Docker
python3 audit_cis.py -t postgresql18 -m ssh -r ops@pg-host -c postgres18 -u postgres -D postgres -f sarif -o pg18.sarif
```

## 4. SARIF & Dry-Run Remediation

Export SARIF v2.1.0 and build zero-mutation plans (`--remediation-format`: `diff`, `sql`, `ansible`, `json`; emits `ALTER SYSTEM SET ...; SELECT pg_reload_conf();` for `postgresql.auto.conf`):

```bash
python3 audit_cis.py -t postgresql17 --local --sudo -u postgres -D postgres --defaults-file ~/.pgpass -f sarif -o pg17.sarif
python3 audit_cis.py --remediate-dry-run --from-report pg17.json -t postgresql17 --remediation-format diff --remediation-output pg17.diff
```

## 5. MCP Tools (`mcp_server.py`)

Verify `python3 mcp_server.py --check`, then call read-only tools `cis_audit_json`, `cis_audit_sarif`, or `cis_remediate_dry_run`:

```json
{"target": "postgresql17", "mode": "local", "sudo": true, "db_user": "postgres", "db_name": "postgres", "defaults_file": "~/.pgpass", "output_path": "pg17.json"}
```

## 6. Verification & PostgreSQL Triage

- **Verify**: Exit `0`, flat JSON `results` list with `overall_score`, 5 states (`Pass`, `Fail`, `Error`, `Manual`, `Not Applicable`), and `sarif_exporter.validate_sarif_document`.
- **`psql` / Connectivity**: Confirm `psql` exists (`rc 127` / `MISSING_BINARY`) and `pg_isready -h localhost -p 5432` succeeds (pass `-H`/`-P 5432` if custom).
- **`pg_hba.conf` Auth (`AUTH_FAILURE`)**: `Peer authentication failed` or `password authentication failed` indicates `pg_hba.conf` rejected the socket or `scram-sha-256` login; align `-u postgres`, `-H 127.0.0.1`, or `chmod 600 ~/.pgpass`.
- **`--sudo` (`rc 126` / `PERMISSION_DENIED`)**: Bare-metal local/SSH audits need `--sudo` (`sudo -n`) to inspect `$PGDATA`, `pg_hba.conf`, and `postgresql.conf`.

Refs: `docs/03-reference/configuration/targets-and-transport-matrix.md`, `docs/MCP_API_EXECUTOR_CONTRACT.md`.
