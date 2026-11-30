# Automate Fleet Audits and CIS Specification Sync

Read [Reference Index](../../03-reference/index.md) before you start.

## Prerequisites

1. Make sure that Python `3.8+` exists on the controller.
2. Make sure that `conf/cis_manifest.json` exists in the repository.
3. Confirm Docker Engine access before you run `--auto-detect`.

## Safety Instructions

**CAUTION:** Always run `--sync-cis` with `--dry-run` before a live sync.
Live sync writes files to `CIS_DATA/` and overwrites local edits.

**CAUTION:** Never use `--force` unless a `SHA-256` check fails.
Forced sync replaces verified specification files from the remote source.

**CAUTION:** Never run `--all` or `--auto-detect` inside read-only MCP calls.
Bulk flags break read-only boundaries and overload shared hosts.

## Procedure

1. Verify `SHA-256` checksums for local specification files in `CIS_DATA/`:

   ```bash
   python3 audit_cis.py --verify-cis --cis-types md
   ```

2. Preview updates with `--sync-cis`, `--dry-run`, and `--cis-types`:

   ```bash
   python3 audit_cis.py --sync-cis --dry-run --cis-types md,pdf
   python3 audit_cis.py --sync-cis --dry-run -t postgresql16 --cis-types md
   ```

3. Run container discovery and local audits with `--auto-detect`:

   ```bash
   python3 audit_cis.py --auto-detect
   ```

4. Run sequential audits across all 18 targets with `--all`:

   ```bash
   python3 audit_cis.py --all --local -f json -l en
   ```

5. Export all five formats (`html`, `json`, `xml`, `txt`, `sarif`):

   ```bash
   python3 audit_cis.py -t rhel9 --local -f html -o reports/rhel9.html
   python3 audit_cis.py -t rhel9 --local -f json -o reports/rhel9.json
   python3 audit_cis.py -t rhel9 --local -f xml -o reports/rhel9.xml
   python3 audit_cis.py -t rhel9 --local -f txt -o reports/rhel9.txt
   python3 audit_cis.py -t rhel9 --local -f sarif -o reports/rhel9.sarif
   ```

6. Run parallel fleet audits across all five formats with
   `audit_orchestrator.py`:

   ```bash
   python3 audit_orchestrator.py --all -j 4 -f html,json,xml,txt,sarif -o reports/fleet
   ```

**NOTE:** `--verify-cis` exits with code `1` if any checked file is missing
or corrupt.

## Verification

1. Confirm exit code `0` and `Corrupted: 0` from `--verify-cis`.
2. Confirm that `--sync-cis --dry-run` prints `Downloaded: 0` and `Failed: 0`.
3. Confirm that all five format files exist in `reports/`
   (`ls -lh reports/rhel9.*`).
4. Validate the generated SARIF document:

   ```bash
   python3 -c "import json, sarif_exporter as s; ok, m = s.validate_sarif_document(json.load(open('reports/rhel9.sarif', encoding='utf-8'))); print(m); assert ok"
   ```

## Rollback

1. Stop any active `audit_cis.py` or `audit_orchestrator.py` process.
2. Delete partial report files from `reports/` and `reports/fleet/`.
3. Delete incomplete `.part` files inside `CIS_DATA/`.
4. Re-run `--verify-cis --cis-types md` to confirm specification integrity.

## Related Documentation

- [CLI Flags & Exit Codes](../../03-reference/cli-and-scripts/cli-flags-and-exit-codes.md)
- [Targets & Transport Matrix](../../03-reference/configuration/targets-and-transport-matrix.md)
- [Four-Tier PSL Architecture](../../04-explanation/architecture-overview/four-tier-psl-audit-architecture.md)
- [ADR-001: PSL-Only & Offline SVG](../../04-explanation/design-decisions/adr-001-psl-only-and-offline-svg.md)
