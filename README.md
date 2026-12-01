# 🛡️ CIS Benchmarks Tools Suite (v2.10.0)

> **Enterprise-Grade Automated Security Compliance Audit Engine for Databases and Linux Systems (100% Python Standard Library - PSL ONLY).**

[![PyPI version](https://img.shields.io/pypi/v/cis-benchmarks-tools.svg)](https://pypi.org/project/cis-benchmarks-tools/)
[![Docker Image Version](https://img.shields.io/docker/v/jmrenouard/cis-benchmarks-tools?sort=semver&logo=docker&label=Docker%20Hub)](https://hub.docker.com/r/jmrenouard/cis-benchmarks-tools)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)
[![Python: 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![PSL Compliance](https://img.shields.io/badge/Dependencies-Zero%20External%20(PSL%20ONLY)-brightgreen.svg)](https://docs.python.org/3/library/)
[![Release](https://img.shields.io/badge/Release-v2.10.0-success.svg)](https://github.com/jmrenouard/cis_benchmarks_tools/releases)
[![Docs](https://img.shields.io/badge/Docs-cis--benchmarks.lightpath.fr-0ea5e9?style=flat-square&logo=materialformkdocs)](https://cis-benchmarks.lightpath.fr/)

**Docs**: [Online Portal (`https://cis-benchmarks.lightpath.fr/`)](https://cis-benchmarks.lightpath.fr/) · [Docs Home](docs/index.md) · [Tutorials](docs/01-tutorials/index.md) · [How-To](docs/02-how-to-guides/index.md) · [Reference](docs/03-reference/index.md) · [Explanation](docs/04-explanation/index.md) · [FR](README_fr.md)

---

## 📋 Overview

**CIS Benchmarks Tools** is a lightweight, zero-dependency automated security audit suite designed to evaluate system and database configurations against official **CIS (Center for Internet Security) Benchmarks** and **DISA STIG** security guidelines.

### Key Highlights
- 🔒 **100% Python Standard Library (PSL ONLY)**: Zero `pip` dependencies. Runs standalone on any standard Python 3 installation without installing external packages.
- 🎯 **4-Tier Execution Context Engine**: Seamless auto-detection and execution across 4 distinct deployment topologies:
  1. **Local Machine** (`--mode local` / `--local`)
  2. **Remote SSH** (`--mode ssh` / `--remote user@host` / `--ssh user@host`)
  3. **Docker Container (Local)** (`--docker <container_name>`)
  4. **Docker Container (Remote SSH)** (`--remote user@host --docker <container_name>`)
- 📊 **5-State Compliance Taxonomy**:
  - `Pass`: Verified compliant check.
  - `Fail`: Security non-compliance detected.
  - `Error`: Command or environment execution error (guaranteed distinct from security failures).
  - `Manual`: Procedural manual check with structured operational guides and diagnostic commands.
  - `Not Applicable (N/A)`: Variable, plugin, or feature not applicable in the evaluated environment.
- 🔑 **Database Authentication & Credentials Injection**:
  - Full support for `--db-user`, `--db-password`, `--db-host`, `--db-port`, `--db-name`, `--defaults-file`, `--auth-db`, and standard environment variables (`MYSQL_PWD`, `PGPASSWORD`, etc.).
  - Automatic password masking (`***`) in audit output logs and HTML reports.
- 🩺 **Zero Command Error & Full Diagnostic Telemetry**: Complete preservation of `stderr` diagnostics without destructive `2>/dev/null` redirection.
- 📈 **100% Offline Pure Inline SVG Charts**: Donut charts and category progress bars generated natively in Python PSL without CDN or external JavaScript dependencies.
- 🗄️ **18 Audit Targets & 887 Controls**: Comprehensive coverage for MariaDB, MySQL, PostgreSQL, MongoDB, Apache Cassandra, and Red Hat Enterprise Linux (RHEL 8 / 9 / 10).
- 🌐 **Multi-Language Support (i18n)**: English (`--lang en`) and French (`--lang fr`) CLI and HTML reports.
- 📄 **Multi-Format Exporters (`--format html|json|xml|txt|sarif`)**: HTML, JSON (SIEM/DevSecOps), XML (JUnit/STIG), TXT, and SARIF v2.1.0 reports.
- 🤖 **AI Integration**: Native PSL MCP server (`mcp_server.py` / `cis-mcp-server`, 5 read-only tools, 3 resources) & 6 per-technology Agent Skills (`.agents/skills/`, `scripts/install_agent_skills.py`).

---

## 🗄️ Supported Audit Targets (18 Benchmarks / 887 Controls)

### Database Engines (15 Benchmarks)

| Target Key | Database Engine | Version / Profile | CIS Benchmark | Controls | Script | Rule Spec |
|---|---|---|---|:---:|---|---|
| `mariadb106` | MariaDB | 10.6 | v1.1.0 | 74 | [`audit_cis_mariadb_106.py`](audit_cis_mariadb_106.py) | [`rules/mariadb_106.json`](rules/mariadb_106.json) |
| `mariadb1011` | MariaDB | 10.11 | v1.0.0 | 75 | [`audit_cis_mariadb_1011.py`](audit_cis_mariadb_1011.py) | [`rules/mariadb_1011.json`](rules/mariadb_1011.json) |
| `mysql80` | MySQL Enterprise | 8.0 | v1.5.0 | 70 | [`audit_cis_mysql_80.py`](audit_cis_mysql_80.py) | [`rules/mysql_80.json`](rules/mysql_80.json) |
| `mysql-community84` | MySQL Community | 8.4 LTS | v1.1.0 | 79 | [`audit_cis_mysql_community_84.py`](audit_cis_mysql_community_84.py) | [`rules/mysql_community_84.json`](rules/mysql_community_84.json) |
| `mysql-enterprise84` | MySQL Enterprise | 8.4 LTS | v1.1.0 | 70 | [`audit_cis_mysql_enterprise_84.py`](audit_cis_mysql_enterprise_84.py) | [`rules/mysql_enterprise_84.json`](rules/mysql_enterprise_84.json) |
| `mysql-community97` | MySQL Community | 9.7 Innovation | v1.0.0 | 70 | [`audit_cis_mysql_community_97.py`](audit_cis_mysql_community_97.py) | [`rules/mysql_community_97.json`](rules/mysql_community_97.json) |
| `mysql-enterprise97` | MySQL Enterprise | 9.7 Innovation | v1.0.0 | 70 | [`audit_cis_mysql_enterprise_97.py`](audit_cis_mysql_enterprise_97.py) | [`rules/mysql_enterprise_97.json`](rules/mysql_enterprise_97.json) |
| `postgresql16` | PostgreSQL | 16 | v1.1.0 | 71 | [`audit_cis_postgresql_16.py`](audit_cis_postgresql_16.py) | [`rules/postgresql_16.json`](rules/postgresql_16.json) |
| `postgresql17` | PostgreSQL | 17 | v1.1.0 | 71 | [`audit_cis_postgresql_17.py`](audit_cis_postgresql_17.py) | [`rules/postgresql_17.json`](rules/postgresql_17.json) |
| `postgresql18` | PostgreSQL | 18 | v1.0.0 | 71 | [`audit_cis_postgresql_18.py`](audit_cis_postgresql_18.py) | [`rules/postgresql_18.json`](rules/postgresql_18.json) |
| `mongodb7` | MongoDB | 7.0 | v1.2.0 | 23 | [`audit_cis_mongodb_7.py`](audit_cis_mongodb_7.py) | [`rules/mongodb_7.json`](rules/mongodb_7.json) |
| `mongodb8` | MongoDB | 8.0 | v1.0.0 | 23 | [`audit_cis_mongodb_8.py`](audit_cis_mongodb_8.py) | [`rules/mongodb_8.json`](rules/mongodb_8.json) |
| `cassandra40` | Apache Cassandra | 4.0 | v1.3.0 | 20 | [`audit_cis_cassandra_40.py`](audit_cis_cassandra_40.py) | [`rules/cassandra_40.json`](rules/cassandra_40.json) |
| `cassandra41` | Apache Cassandra | 4.1 | v1.0.0 | 20 | [`audit_cis_cassandra_41.py`](audit_cis_cassandra_41.py) | [`rules/cassandra_41.json`](rules/cassandra_41.json) |
| `cassandra50` | Apache Cassandra | 5.0 | v1.1.0 | 20 | [`audit_cis_cassandra_50.py`](audit_cis_cassandra_50.py) | [`rules/cassandra_50.json`](rules/cassandra_50.json) |

### Linux Operating Systems & STIG (3 Benchmarks)

| Target Key | Operating System | Profile / STIG | CIS Benchmark | Controls | Script | Rule Spec |
|---|---|---|---|:---:|---|---|
| `rhel8` | Red Hat Enterprise Linux | RHEL 8 CIS & STIG | v4.0.0 / v2.0.0 | 20 | [`audit_cis_rhel_8.py`](audit_cis_rhel_8.py) | [`rules/rhel_8.json`](rules/rhel_8.json) |
| `rhel9` | Red Hat Enterprise Linux | RHEL 9 CIS & STIG | v2.0.0 / v1.0.0 | 20 | [`audit_cis_rhel_9.py`](audit_cis_rhel_9.py) | [`rules/rhel_9.json`](rules/rhel_9.json) |
| `rhel10` | Red Hat Enterprise Linux | RHEL 10 CIS | v1.0.1 | 20 | [`audit_cis_rhel_10.py`](audit_cis_rhel_10.py) | [`rules/rhel_10.json`](rules/rhel_10.json) |

---

## 🚀 Usage & Execution Examples

### Requirements
- **Python 3.8+** (Standard Installation, PSL only)
- **Docker** (Optional, for containerized audit targets)

### 0. Quick Install from PyPI
```bash
pip install cis-benchmarks-tools
audit-cis --list-targets
```

### 0b. Quickstart with Docker Hub
```bash
docker run --rm jmrenouard/cis-benchmarks-tools --list-targets
docker run --rm -v $(pwd)/reports:/app/reports jmrenouard/cis-benchmarks-tools --target mariadb106 -o /app/reports/audit.html
```

### 1. List Available Targets
```bash
python3 audit_cis.py --list-targets
```

### 2. Local Machine Audit (`--mode local` / `--local`)
```bash
# PostgreSQL 16 local audit generating an HTML report
python3 audit_cis.py --target postgresql16 --local --format html

# RHEL 9 local audit exporting to JSON for SIEM ingestion
python3 audit_cis.py --target rhel9 --local --format json -o reports/audit_rhel9.json
```

### 3. Docker Container Audit (`--docker <container_name>`)
```bash
# Audit a running local MySQL 8.0 container directly
python3 audit_cis_mysql_80.py --docker mysql80-test

# Audit a MariaDB container using the unified entrypoint
python3 audit_cis.py --target mariadb106 --docker mariadb106-container --format html
```

### 4. Remote SSH Audit (`--mode ssh` / `--remote user@host`)
```bash
# Remote PostgreSQL 17 audit over SSH
python3 audit_cis.py --target postgresql17 --ssh admin@192.168.1.50 --format html

# Remote Docker audit over SSH (container running on a remote server)
python3 audit_cis.py --target mysql80 --ssh admin@192.168.1.50 --docker prod-mysql-container
```

### 5. Auditing with Database Credentials
```bash
# Provide credentials directly via CLI flags
python3 audit_cis_mysql_80.py --db-user root --db-password 'SecretPass123!' --db-host 127.0.0.1 --db-port 3306

# Pass options file for MySQL / PostgreSQL
python3 audit_cis_mysql_80.py --defaults-file /root/.my.cnf
```

### 6. Auto-Detection & Sequential Suite Execution
```bash
# Automatically detect active database services and audit them
python3 audit_cis.py --auto-detect

# Execute all 18 benchmarks sequentially
python3 audit_cis.py --all
```

### 7. Native PSL MCP Server & Agent Skills
```bash
python3 mcp_server.py --check && cis-mcp-server --print-client-config
python3 scripts/install_agent_skills.py --verify && python3 scripts/install_agent_skills.py --dry-run
```
- **Tutorials**: [5. MCP Server Lab](docs/01-tutorials/05-mcp-server-and-ai-agent-lab.md) · [6. Agent Skills Lab](docs/01-tutorials/06-agent-skills-claude-and-gemini-lab.md)
- **How-To & Ref**: [Deploy MCP](docs/02-how-to-guides/operations/deploy-and-connect-mcp-server.md) · [Install Skills](docs/02-how-to-guides/operations/install-and-use-agent-skills.md) · [Skills Catalog](docs/03-reference/cli-and-scripts/agent-skills-catalog.md)

---

## 🏗️ Architecture & Strict Design Principles

1. **Python Standard Library (PSL ONLY)**:
   - Absolutely no third-party package dependencies (`requests`, `jinja2`, `yaml`, `paramiko`, etc.).
   - Guaranteed to execute seamlessly in air-gapped, hardened, or restricted enterprise environments.
2. **Shared Core Engine (`cis_core_engine.py`)**:
   - Centralized `BaseAuditEngine`, `AuditScoresTuple`, and dynamic scoring algorithms shared across all benchmark targets.
3. **Polymorphic Execution Drivers (`execution_drivers.py`)**:
   - Decoupled `BaseExecutor` hierarchy (`LocalExecutor`, `DockerExecutor`, `SSHExecutor`, `RemoteSSHContainerExecutor`) with 6-probe `RuntimeDetector` and execution context metadata cards.
4. **Zero Plaintext Secret Exposure**:
   - Sensitive database credentials are systematically injected via environment variables (`MYSQL_PWD`, `PGPASSWORD`, `CIS_DB_PASSWORD`) and masked in process tables (`ps aux`) and output logs (`SecretSanitizer`).
5. **Decoupled Rule Specifications (`rules/*.json`)**:
   - Every benchmark's check definitions, preconditions, regexes, and remediation steps are stored in standalone JSON files under `rules/`.
6. **Diagnostic Telemetry Integrity**:
   - `stderr` streams are systematically preserved without destructive `2>/dev/null` masking.
7. **Offline First (Pure Inline SVG)**:
   - Complete visual reports with native inline SVG donut and category charts without requiring Internet access or external CDNs.
8. **Script Inventory Governance (`IMP-005`)**:
   - Strictly maintained 15 active production tools in `scripts/`; all superseded migration and generator scripts archived under `archive/scripts/`.

---

## 📦 Packaging & Release Pipeline

The suite follows PyPA standards (100% PSL runtime) and publishes automatically to **PyPI** (`pypi-publish.yml`) and **Docker Hub** (`jmrenouard/cis-benchmarks-tools` via `docker-publish.yml`) upon release publication or manual `workflow_dispatch` (including `testpypi` support). Versioned MkDocs Material documentation (`docs-publish.yml`) publishes automatically to [`https://cis-benchmarks.lightpath.fr/`](https://cis-benchmarks.lightpath.fr/). See the [Publishing Guide](docs/PUBLISHING.md) and the read-only [MCP `api_executor` Contract](docs/MCP_API_EXECUTOR_CONTRACT.md).

---

## 📜 License

This project is licensed under the GNU General Public License v3.0 (GPL-3.0-or-later) - see the [LICENSE](LICENSE) file for details.