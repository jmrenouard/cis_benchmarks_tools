# Install and Use Agent Skills

Read [Agent Skills Catalog](../../03-reference/cli-and-scripts/agent-skills-catalog.md) first.

## Prerequisites

1. Verify Python `3.8+` exists on the host.
2. Clone `cis_benchmarks_tools` with `.agents/skills/`.

## Safety

**CAUTION:** Run `--dry-run` before you pass `--force`.
`--force` overwrites local edits in destination folders.

**CAUTION:** Never put passwords in `SKILL.md` or client files.
Plaintext secrets leak through version control.

## Procedure

1. Verify all 6 skills:

   ```bash
   CLI="python3 scripts/install_agent_skills.py"
   $CLI --list
   $CLI --verify
   ```

2. Preview installation:

   ```bash
   $CLI --target claude --scope project --skills all --dry-run
   ```

3. Install project and user skills:

   ```bash
   $CLI --target claude --scope project --skills all --mode copy
   $CLI --target gemini --scope project --skills all --mode copy
   $CLI --target all --scope user --skills all --mode copy
   ```

4. If you want live links, pass `--mode symlink`.
5. For another repo, pass `--root <dir>` with `--target all`.
6. To update copies, add `--force`.
7. Restart Claude Code, Gemini CLI, or Antigravity.

**NOTE:** Antigravity reads `.agents/skills/` directly in project scope.

## Verification

1. Run `$CLI --verify` and `$CLI --list --json`.
2. Confirm exit code `0`.
3. Confirm `SKILL.md` exists in each target folder.

## Rollback

1. Remove skills with `--uninstall`:

   ```bash
   $CLI --uninstall --target claude --scope project --skills all
   $CLI --uninstall --target gemini --scope project --skills all
   $CLI --uninstall --target all --scope user --skills all
   ```

2. Restart each client.
3. Confirm zero CIS skills load.

## Related

- [Agent Skills Catalog](../../03-reference/cli-and-scripts/agent-skills-catalog.md)
- [ADR-001: PSL-Only & Offline SVG](../../04-explanation/design-decisions/adr-001-psl-only-and-offline-svg.md)
