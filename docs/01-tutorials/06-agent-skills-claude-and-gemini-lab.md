# Tutorial 6: Agent Skills Lab

> **Goal:** Verify 6 skills, install `cis-postgresql,cis-rhel` in
> `/tmp/cis-skills-lab`, check MCP, and uninstall.

> [!WARNING]
> **Isolated Lab Only:** Keep lab files in `/tmp/cis-skills-lab`.

## Prerequisites

- Python `3.8+` checkout of `cis_benchmarks_tools`
- [Tutorial 5](05-mcp-server-and-ai-agent-lab.md)

## Step 1: List and Verify

```bash
rm -rf /tmp/cis-skills-lab && mkdir -p /tmp/cis-skills-lab
CLI="python3 scripts/install_agent_skills.py"
$CLI --list
$CLI --verify
```

Expected: 6 skills (18 targets, 887 controls), exit `0`.

## Step 2: Dry-Run and Install

```bash
SK="cis-postgresql,cis-rhel"
$CLI --target claude --skills "$SK" --dest /tmp/cis-skills-lab/.claude/skills --dry-run
$CLI --target claude --skills "$SK" --dest /tmp/cis-skills-lab/.claude/skills
$CLI --target gemini --skills "$SK" --dest /tmp/cis-skills-lab/.gemini/skills
```

Expected: `--dry-run` writes zero files. Both exit `0`.

## Step 3: Inspect Frontmatter and MCP

```bash
head -n 8 /tmp/cis-skills-lab/.claude/skills/cis-postgresql/SKILL.md
python3 mcp_server.py --check
```

Expected: YAML frontmatter (`name: cis-postgresql`) and MCP health JSON.

## Step 4: Uninstall and Clean Up

```bash
$CLI --uninstall --target claude --skills "$SK" --dest /tmp/cis-skills-lab/.claude/skills
$CLI --uninstall --target gemini --skills "$SK" --dest /tmp/cis-skills-lab/.gemini/skills
rm -rf /tmp/cis-skills-lab
```

Expected: both `--uninstall` calls exit `0`.

## Next Steps

- [Install Agent Skills](../02-how-to-guides/operations/install-and-use-agent-skills.md)
- [Agent Skills Catalog](../03-reference/cli-and-scripts/agent-skills-catalog.md)
- [Four-Tier PSL Architecture](../04-explanation/architecture-overview/four-tier-psl-audit-architecture.md)
