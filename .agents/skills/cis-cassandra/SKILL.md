---
name: cis-cassandra
description: "Runs read-only CIS audits, SARIF v2.1.0 exports, and dry-run remediations for Apache Cassandra 4.0, 4.1, and 5.0 (60 controls) across Local, Docker, and SSH in Claude Code, Gemini CLI, and Antigravity."
---

# CIS Apache Cassandra Audit Skill

Run read-only CIS audits, SARIF exports, and dry-run remediations for Apache Cassandra 4.0, 4.1, and 5.0 via `audit_cis.py` (100% PSL ONLY).

## 1. Targets (60 Controls)

| Target | Benchmark | Controls | Rule Spec |
| :--- | :--- | :---: | :--- |
| `cassandra40` | Cassandra 4.0 (CIS v1.3.0) | 20 | `rules/cassandra_40.json` |
| `cassandra41` | Cassandra 4.1 (CIS v1.0.0) | 20 | `rules/cassandra_41.json` |
| `cassandra50` | Cassandra 5.0 (CIS v1.1.0) | 20 | `rules/cassandra_50.json` |

Confirm keys via `python3 audit_cis.py --list-targets` (12 Auto, 8 Manual each).

## 2. Safe Credentials

- Pass secrets via `CIS_DB_PASSWORD` or `--defaults-file ~/.cassandra/cqlshrc` (`chmod 600`) with `-P 9042` and `-u`.
- Never pass `-p`, `--password`, or `--db-password` in `argv` or MCP params; `unset CIS_DB_PASSWORD` afterward.
- Enforce `chmod 600` on SSH keys; never combine `-o`/`--output` with `-j`/`--output-json`; keep `stderr` intact; `SecretSanitizer` redacts outputs.

## 3. Four-Tier Transports

```bash
chmod 600 ~/.cassandra/cqlshrc ~/.ssh/id_ed25519 && export CIS_DB_PASSWORD
# Local
python3 audit_cis.py -t cassandra40 --local -u audit -P 9042 --defaults-file ~/.cassandra/cqlshrc -f json -o c40.json
# Docker
python3 audit_cis.py -t cassandra41 -c cass41 -P 9042 -f html -o c41.html
# SSH
python3 audit_cis.py -t cassandra50 -m ssh -r ops@node01 -i ~/.ssh/id_ed25519 --sudo -u audit -P 9042 -f json -o c50-ssh.json
# SSH + Docker
python3 audit_cis.py -t cassandra50 -m ssh -r ops@node01 -i ~/.ssh/id_ed25519 -c cass50 -P 9042 -f sarif -o c50.sarif
unset CIS_DB_PASSWORD
```

## 4. SARIF & Dry-Run Remediation

Export SARIF v2.1.0 and zero-mutation previews (`--remediation-format`: `diff`, `shell`, `ansible`, `json`):

```bash
python3 audit_cis.py -t cassandra40 --local -P 9042 -f sarif -o c40.sarif
python3 audit_cis.py --remediate-dry-run --from-report c40.json -t cassandra40 --remediation-format ansible --remediation-output c40.yml
```

Templates cover `/etc/cassandra/cassandra.yaml` (`2.1`, `2.2`); others emit `manual_only` (`dry_run: true`).

## 5. MCP Tools (`mcp_server.py`)

Verify `python3 mcp_server.py --check`, then call read-only `cis_audit_json`, `cis_audit_sarif`, or `cis_remediate_dry_run`:

```json
{"target": "cassandra40", "mode": "local", "db_user": "audit", "db_port": 9042, "defaults_file": "~/.cassandra/cqlshrc", "output_path": "c40.json"}
```

## 6. Verification & Cassandra Triage

- **Verify**: Exit `0`, `sarif_exporter.validate_sarif_document`, `dry_run: true`, zero `Error` rows in flat JSON `results` (`status.upper() == "ERROR"`).
- **`cqlsh` / `nodetool` (`127` / `MISSING_BINARY`)**: Install client tools or audit container via `-c`.
- **`cassandra.yaml` (`126` / `PERMISSION_DENIED`)**: Add `--sudo` to read `/etc/cassandra/cassandra.yaml`, `cassandra-env.sh`, and `system.log`.
- **CQL / JMX ports (`CONNECTION_ERROR`)**: Check CQL `9042` (`-P 9042`, `rpc_address`), JMX `7199` (`nodetool`), and gossip `7000`/`7001`.
- **Auth / Manual**: Check `CIS_DB_PASSWORD`, `chmod 600 ~/.cassandra/cqlshrc`, and roles (`3.1`/`3.2`); 8 `Manual` controls (`1.1`, `1.6`, `3.3`, `3.5`-`3.8`, `4.2`) are excluded from scoring.

Refs: `docs/03-reference/configuration/targets-and-transport-matrix.md`, `docs/MCP_API_EXECUTOR_CONTRACT.md`.
