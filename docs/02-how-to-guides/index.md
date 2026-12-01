# How-To Guides and Operational Runbooks

Operational procedures and on-call runbooks for
**CIS Benchmarks Tools Suite** (`v2.11.0`).

| Category | Guide | Purpose |
| :--- | :--- | :--- |
| Deployment | [Run Remote SSH and Docker Audits](deployment/run-remote-ssh-and-docker-audits.md) | Audit containers, SSH hosts, remote Docker |
| Deployment | [Audit PostgreSQL, MongoDB, Cassandra, and RHEL](deployment/audit-postgresql-mongodb-cassandra-and-rhel.md) | Audit PostgreSQL, MongoDB, Cassandra, RHEL |
| Operations | [Integrate SARIF and Remediation in CI](operations/integrate-sarif-and-remediation-ci.md) | Export SARIF v2.1.0 and dry-run fixes |
| Operations | [Automate Fleet Audits and CIS Sync](operations/automate-fleet-audits-and-cis-sync.md) | Auto-detect, `--all`, sync, all 5 formats |
| Operations | [Deploy and Connect the MCP Server](operations/deploy-and-connect-mcp-server.md) | Register `cis-mcp-server` in MCP clients |
| Operations | [Install and Use Agent Skills](operations/install-and-use-agent-skills.md) | Install, verify, update, uninstall 6 skills |
| Operations | [Publishing Guide](../PUBLISHING.md) | Build wheels and publish releases |
| Incident | [Triage Audit Errors and Auth Failures](incident-response/triage-audit-errors-and-auth-failures.md) | Classify `Error` states and auth faults |
| Incident | [Recover from SSH, Docker, and Timeout Failures](incident-response/recover-from-ssh-docker-and-timeout-failures.md) | Resolve SSH, Docker `-c`, CLI, and timeout faults |
| Security | [Protect Credentials and Run MCP Presets](security/protect-credentials-and-run-mcp-presets.md) | Inject `CIS_DB_PASSWORD` and MCP presets |
| Security | [Harden Dry-Run Remediation and Least-Privilege Roles](security/harden-dry-run-remediation-and-least-privilege-roles.md) | Lock option files, read-only roles, dry-run plans |
| Security | [MCP Contract](../MCP_API_EXECUTOR_CONTRACT.md) | Read-only JSON, SARIF, dry-run contract |

- [Portal](../index.md)
- [Tutorials](../01-tutorials/index.md)
- [Reference](../03-reference/index.md)
- [Explanation](../04-explanation/index.md)
