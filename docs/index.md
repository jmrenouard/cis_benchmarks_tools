---
title: CIS Benchmarks Tools Suite Documentation
description: 100% PSL security audit suite across 18 targets and 887 controls
hide:
  - navigation
  - toc
---

![CIS Benchmarks Tools Suite](assets/header-banner.svg)

# CIS Benchmarks Tools Suite

Zero-dependency security compliance audit suite (`PSL ONLY`). Live portal:
[https://cis-benchmarks.lightpath.fr/](https://cis-benchmarks.lightpath.fr/).

| Dimension | Coverage |
| :--- | :--- |
| Targets & Controls | 18 Targets / 887 Controls (MariaDB, MySQL, PG, Mongo, Cassandra, RHEL) |
| Runtime | 100% Python PSL (Zero pip, Inline SVG) |
| Transport Tiers | 4 Tiers (Local, Docker, SSH, SSH Docker) |
| Outputs | 5-State Taxonomy, SARIF v2.1.0, Dry-Run Remediation |
| AI Integration | Native PSL MCP Server (5 tools, 3 resources) & 6 Claude/Gemini Agent Skills |

- [Start Tutorials](01-tutorials/index.md)
- [How-To Guides](02-how-to-guides/index.md)
- [Reference](03-reference/index.md)
- [Explanation](04-explanation/index.md)

---

## Documentation Map (Action × Cognition)

| | **Practical (Action)** | **Theoretical (Cognition)** |
| :--- | :--- | :--- |
| **Acquisition (Study)** | [**1. Tutorials**](01-tutorials/index.md)<br/>Local, Docker, SARIF, dry-run labs | [**4. Explanation**](04-explanation/index.md)<br/>4-tier PSL architecture and ADRs |
| **Application (Work)** | [**2. How-To Guides**](02-how-to-guides/index.md)<br/>Procedural ops and triage SOPs | [**3. Reference**](03-reference/index.md)<br/>CLI flags, 18 targets, error matrix |

---

## Explore Documentation by Section

<div class="grid cards" markdown>

-   :material-school-outline:{ .lg .middle } **1. Tutorials (`01-tutorials/`)**

    ---

    Isolated labs for local/Docker audits, SARIF, and dry-run fixes.

    - [Tutorials Index](01-tutorials/index.md)
    - [Tutorial 1: Local & Docker Audit](01-tutorials/01-first-local-and-docker-audit.md)
    - [Tutorial 2: SARIF & Dry-Run Lab](01-tutorials/02-sarif-and-dry-run-remediation-lab.md)
    - [Tutorial 3: Multi-Engine & Auto-Detect](01-tutorials/03-multi-engine-and-auto-detect-lab.md)
    - [Tutorial 4: CIS Sync & Verification](01-tutorials/04-cis-sync-and-compliance-verification-lab.md)
    - [Tutorial 5: MCP Server & AI Agent Lab](01-tutorials/05-mcp-server-and-ai-agent-lab.md)
    - [Tutorial 6: Agent Skills Lab](01-tutorials/06-agent-skills-claude-and-gemini-lab.md)

-   :material-wrench-outline:{ .lg .middle }
    **2. How-To Guides (`02-how-to-guides/`)**

    ---

    Procedural operations, triage, and security runbooks.

    - [How-To Guides Index](02-how-to-guides/index.md)
    - [Remote SSH & Docker Audits](02-how-to-guides/deployment/run-remote-ssh-and-docker-audits.md)
    - [Audit PG, Mongo, Cassandra & RHEL](02-how-to-guides/deployment/audit-postgresql-mongodb-cassandra-and-rhel.md)
    - [SARIF & Dry-Run Remediation CI](02-how-to-guides/operations/integrate-sarif-and-remediation-ci.md)
    - [Automate Fleet Audits & CIS Sync](02-how-to-guides/operations/automate-fleet-audits-and-cis-sync.md)
    - [Deploy & Connect MCP Server](02-how-to-guides/operations/deploy-and-connect-mcp-server.md)
    - [Install & Use Agent Skills](02-how-to-guides/operations/install-and-use-agent-skills.md)
    - [Triage Errors & Auth Failures](02-how-to-guides/incident-response/triage-audit-errors-and-auth-failures.md)
    - [Recover SSH, Docker & Timeouts](02-how-to-guides/incident-response/recover-from-ssh-docker-and-timeout-failures.md)
    - [Protect Credentials & MCP Presets](02-how-to-guides/security/protect-credentials-and-run-mcp-presets.md)
    - [Harden Dry-Run & Least Privilege](02-how-to-guides/security/harden-dry-run-remediation-and-least-privilege-roles.md)
    - [Publishing](PUBLISHING.md) · [MCP Contract](MCP_API_EXECUTOR_CONTRACT.md)

-   :material-table-search:{ .lg .middle } **3. Reference (`03-reference/`)**

    ---

    CLI flags, 18 targets, 5 states, and failure classifiers.

    - [Reference Index](03-reference/index.md)
    - [CLI Flags & Exit Codes](03-reference/cli-and-scripts/cli-flags-and-exit-codes.md)
    - [Agent Skills Catalog](03-reference/cli-and-scripts/agent-skills-catalog.md)
    - [MCP Server & Contract](MCP_API_EXECUTOR_CONTRACT.md)
    - [Targets & Transport Matrix](03-reference/configuration/targets-and-transport-matrix.md)
    - [Error & Alert Matrix](03-reference/troubleshooting-codes/error-and-alert-matrix.md)
    - [Targets Spec](../documentation/specifications/benchmark-targets.md)
    - [Metrics Spec](../documentation/specifications/reporting-and-metrics.md)

-   :material-lightbulb-outline:{ .lg .middle }
    **4. Explanation (`04-explanation/`)**

    ---

    PSL rationale, 4-tier transport model, and ADRs.

    - [Explanation Index](04-explanation/index.md)
    - [Four-Tier PSL Architecture](04-explanation/architecture-overview/four-tier-psl-audit-architecture.md)
    - [ADR-001: PSL-Only & Offline SVG](04-explanation/design-decisions/adr-001-psl-only-and-offline-svg.md)
    - [ADR-002: Versioned Portal](04-explanation/design-decisions/adr-002-versioned-mkdocs-publishing.md)
    - [Architecture Spec](../documentation/specifications/architecture.md)
    - [Transports Spec](../documentation/specifications/execution-contexts.md)

-   :material-translate:{ .lg .middle } **Overviews & Specs**

    ---

    Bilingual overviews and QA governance specs.

    - [README EN](../README.md) · [FR](../README_fr.md)
    - [Governance Spec](../documentation/specifications/project-governance.md)
    - [QA Spec](../documentation/specifications/testing-and-quality-assurance.md)

-   :material-history:{ .lg .middle } **Releases & Governance**

    ---

    Releases, roadmap, and live portal:
    [cis-benchmarks.lightpath.fr](https://cis-benchmarks.lightpath.fr/).

    - [Release `v2.11.0`](RELEASE_NOTES_v2.11.0.md) · [Roadmap](../ROADMAP.md)

</div>
