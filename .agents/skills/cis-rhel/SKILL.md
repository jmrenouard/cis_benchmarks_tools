---
name: cis-rhel
description: "Runs read-only CIS Benchmark and DISA STIG audits, SARIF v2.1.0 exports, and dry-run remediations for Red Hat Enterprise Linux 8, 9, and 10 (60 controls) across Local, Docker, and SSH in Claude Code, Gemini CLI, and Antigravity."
---

# CIS Red Hat Enterprise Linux (RHEL) Audit Skill

Run read-only CIS Benchmark and DISA STIG audits, SARIF exports, and dry-run remediations for RHEL 8, 9, and 10 via `audit_cis.py` (100% PSL ONLY).

## 1. Targets (60 Controls)

| Target | Benchmark / STIG | Controls | Rule Spec |
| :--- | :--- | :---: | :--- |
| `rhel8` | RHEL 8 (CIS v4.0.0 / STIG v2.0.0) | 20 | `rules/rhel_8.json` |
| `rhel9` | RHEL 9 (CIS v2.0.0 / STIG v1.0.0) | 20 | `rules/rhel_9.json` |
| `rhel10` | RHEL 10 (CIS v1.0.1) | 20 | `rules/rhel_10.json` |

Confirm keys via `python3 audit_cis.py --list-targets`.

## 2. Privilege & Credential Boundary

- Use `--sudo` for root checks (`sshd -T`, `sestatus`, `sysctl`, `modprobe`, `auditd`); runs non-interactive `sudo -n` (requires `NOPASSWD` sudoers).
- SSH uses `BatchMode=yes`; enforce `chmod 600` on SSH keys (`-i`) and key-based login.
- Never pass passwords in `argv` or `-p`/`--password`/`--db-password`; never combine `-o`/`--output` with `-j`/`--output-json`; keep `stderr` intact.

## 3. Four-Tier Transports

```bash
chmod 600 ~/.ssh/id_ed25519
# Local
python3 audit_cis.py -t rhel8 --local --sudo -f json -o rhel8.json
# Docker
python3 audit_cis.py -t rhel9 -c rhel9-app -f html -o rhel9.html
# SSH
python3 audit_cis.py -t rhel9 -m ssh -r ops@rhel01 --sudo -i ~/.ssh/id_ed25519 --ssh-port 22 -f json -o rhel9-ssh.json
# SSH + Docker
python3 audit_cis.py -t rhel10 -m ssh -r ops@rhel01 -i ~/.ssh/id_ed25519 -c rhel10-app -f sarif -o rhel10.sarif
```

## 4. SARIF & Dry-Run Remediation

Export SARIF v2.1.0 and zero-mutation previews (`--remediation-format`: `shell`, `ansible`, `diff`, `json`):

```bash
python3 audit_cis.py -t rhel9 --local --sudo -f sarif -o rhel9.sarif
python3 audit_cis.py --remediate-dry-run --from-report rhel9-ssh.json -t rhel9 --remediation-format shell --remediation-output rhel9.sh
```

Templates cover `1.1.1.1`, `1.3.1.2`, `5.2.1`, `5.2.2`, and `5.3.1`; others emit `manual_only` (`dry_run: true`).

## 5. MCP Tools (`mcp_server.py`)

Verify `python3 mcp_server.py --check`, then call read-only `cis_audit_json`, `cis_audit_sarif`, or `cis_remediate_dry_run`:

```json
{"target": "rhel9", "mode": "ssh", "remote": "ops@rhel01", "ssh_port": 22, "ssh_key": "~/.ssh/id_ed25519", "sudo": true, "output_path": "rhel9.json"}
```

## 6. Verification & RHEL Triage

- **Verify**: Exit `0`, `sarif_exporter.validate_sarif_document`, `dry_run: true`, zero `Error` rows in flat JSON `results` (`status.upper() == "ERROR"`).
- **SSH Port (`CONNECTION_ERROR`)**: Pass `--ssh-port <port>`, enforce `chmod 600` on `-i` key, test `ssh -o BatchMode=yes -i ~/.ssh/id_ed25519 ops@rhel01 true`.
- **Sudoers (`126` / `PERMISSION_DENIED`)**: `sudo -n` rejects prompts; grant least-privilege `NOPASSWD` sudoers.
- **SELinux (`1.3.1.1`/`1.3.1.2`)**: Containers lack `sestatus` (`127`) or host SELinuxfs; run SELinux checks on hosts via `--local --sudo` or `-m ssh --sudo`.
- **`Manual` controls**: Excluded from `Pass / (Pass + Fail) * 100` with `Error` and `Not Applicable`; SARIF emits `kind: "review"`, dry-run emits `manual_only`.

Refs: `docs/03-reference/configuration/targets-and-transport-matrix.md`, `docs/MCP_API_EXECUTOR_CONTRACT.md`.
