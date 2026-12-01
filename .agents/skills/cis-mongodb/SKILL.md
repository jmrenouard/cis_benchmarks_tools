---
name: cis-mongodb
description: "Runs read-only CIS audits, SARIF v2.1.0 exports, and dry-run remediations for MongoDB 7.0 and 8.0 (46 controls) across Local, Docker, and SSH in Claude Code, Gemini CLI, and Antigravity."
---

# CIS MongoDB Audit Skill

Run read-only CIS audits, SARIF exports, and dry-run remediations for MongoDB 7.0 and 8.0 via `audit_cis.py` (100% PSL ONLY).

## 1. Targets (46 Controls)

| Target | Benchmark | Controls | Rule Spec |
| :--- | :--- | :---: | :--- |
| `mongodb7` | MongoDB 7.0 (CIS v1.2.0) | 23 | `rules/mongodb_7.json` |
| `mongodb8` | MongoDB 8.0 (CIS v1.0.0) | 23 | `rules/mongodb_8.json` |

Confirm keys via `python3 audit_cis.py --list-targets` (12 Auto, 11 Manual each).

## 2. Safe Credentials

- Pass passwords only via `CIS_DB_PASSWORD` with `-u` and `--auth-db admin`; `unset CIS_DB_PASSWORD` afterward.
- Never pass `-p`, `--password`, or `--db-password` in `argv` or MCP params; enforce `chmod 600` on SSH keys.
- Never combine `-o`/`--output` with `-j`/`--output-json`; keep `stderr` intact; `SecretSanitizer` redacts outputs.

## 3. Four-Tier Transports

```bash
chmod 600 ~/.ssh/id_ed25519 && export CIS_DB_PASSWORD
# Local
python3 audit_cis.py -t mongodb7 --local -u audit --auth-db admin -P 27017 -f json -o m7.json
# Docker
python3 audit_cis.py -t mongodb8 -c mongo8 -u audit --auth-db admin -f html -o m8.html
# SSH
python3 audit_cis.py -t mongodb7 -m ssh -r ops@db01 -i ~/.ssh/id_ed25519 --sudo -u audit --auth-db admin -f json -o m7-ssh.json
# SSH + Docker
python3 audit_cis.py -t mongodb8 -m ssh -r ops@db01 -i ~/.ssh/id_ed25519 -c mongo8 -u audit --auth-db admin -f sarif -o m8.sarif
unset CIS_DB_PASSWORD
```

## 4. SARIF & Dry-Run Remediation

Export SARIF v2.1.0 and zero-mutation previews (`--remediation-format`: `diff`, `shell`, `ansible`, `json`):

```bash
python3 audit_cis.py -t mongodb7 --local -f sarif -o m7.sarif
python3 audit_cis.py --remediate-dry-run --from-report m7.json -t mongodb7 --remediation-format diff --remediation-output m7.diff
```

Templates cover `/etc/mongod.conf` (`2.1`, `4.3`, `5.4`); others emit `manual_only` (`dry_run: true`).

## 5. MCP Tools (`mcp_server.py`)

Verify `python3 mcp_server.py --check`, then call read-only `cis_audit_json`, `cis_audit_sarif`, or `cis_remediate_dry_run`:

```json
{"target": "mongodb7", "mode": "local", "db_user": "audit", "db_port": 27017, "auth_db": "admin", "output_path": "m7.json"}
```

## 6. Verification & MongoDB Triage

- **Verify**: Exit `0`, `sarif_exporter.validate_sarif_document`, `dry_run: true`, zero `Error` rows in flat JSON `results` (`status.upper() == "ERROR"`).
- **`mongosh` (`127` / `MISSING_BINARY`)**: Install `mongosh` or target container via `-c`.
- **Port `27017` (`CONNECTION_ERROR`)**: CIS `6.1` expects non-default `net.port`; pass `-P <port>` and test `mongosh --port <port>`.
- **`authSource` (`AUTH_FAILURE`)**: Align `--auth-db admin` with the user's `authSource`; check `CIS_DB_PASSWORD` and `-u`.
- **Sudo / Manual**: Add `--sudo` for `/etc/mongod.conf` (`126`); 11 `Manual` controls (`1.1`, `3.1`-`3.5`, `4.5`, `5.2`, `6.2`-`6.3`, `7.1`) are excluded from scoring.

Refs: `docs/03-reference/configuration/targets-and-transport-matrix.md`, `docs/MCP_API_EXECUTOR_CONTRACT.md`.
