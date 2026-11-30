# Release Notes — CIS Benchmarks Tools Suite v2.10.0

**Release Tag:** `v2.10.0` | **Date:** November 2026
**Stability:** Production / Enterprise Stable
**Target Coverage:** 18 Benchmarks, 887 Audit Rules, 6 DB & OS Families,
4 Transport Tiers

---

## Executive Summary

CIS Benchmarks Tools Suite **v2.10.0** delivers enterprise readiness across the
codebase (35 Python modules, ~25,600 lines, 100% PSL ONLY). It resolves all
**12 Ponytail audit findings** and standardizes scoring across 18 targets.

The release also eliminates credentials from process tables and purges dead CDN
templates for offline inline SVG reports. Unit test readiness is certified with
**314 passing unit tests**.

---

## Key Highlights & Remediations

- **1. Process Credential Protection (`Finding 1`)**: Pass database passwords
  via child environment dictionaries (`MYSQL_PWD`, `PGPASSWORD`,
  `CIS_DB_PASSWORD`). This prevents leakage in host `ps aux`.
- **2. Standardized Compliance Scoring (`Finding 3`)**: All 18 targets use the
  official standard formula:

$$
\text{Score} = \frac{\text{Pass}}{\text{Pass} + \text{Fail}} \times 100
$$

The formula excludes `Manual`, `N/A`, and `Error` controls from the denominator.
This prevents artificial score inflation.

- **3. Unified Execution Drivers & SSH (`Findings 5 & 11`)**: `SSHExecutor`
  applies `cwd`, and sudo routes via `as_user="root"`. Four container probes
  now batch into one round-trip.
- **4. Accurate RHEL Error Taxonomy (`Finding 4`)**: Exit codes `-1`, `126`, and
  `127` classify as `ERROR` instead of false `FAIL`. Manual checks evaluate to
  `MANUAL`, and checks are `None`-safe.
- **5. Manual Control Deduplication (`Finding 2`)**: Engines no longer execute
  manual checks twice in MariaDB and MySQL. This halves SSH and Docker
  round-trips.
- **6. Portable Dashboards & Explicit Accounting (`Finding 6`)**: Relative
  paths (`os.path.relpath`) replace `file://` links. The engine tallies `N/A`
  explicitly.
- **7. Clean Bundling & Timeouts (`Findings 8 & 9`)**: `bundle_audit_cis.py`
  uses non-destructive version injection. Timeouts require explicit
  `returncode == -1`.
- **8. Numeric Safety & Dead Code Cleanup (`Findings 10 & 12`)**: Numeric
  checks use anchored regex (`^\s*(-?\d+)\s*$`). Duplicate uncast branches in
  NoSQL engines are removed.
- **9. 100% Offline SVG Reports (`Finding 7`)**: Dead CDN templates are purged
  across all 18 engines. Reports render offline inline SVG.

---

## Verification & Test Metrics

- **Automated Unit Tests:** **314 passed**, 0 failed, 1 skipped (live Docker
  probe optional).
- **Pre-Commit Routine:** **8/8 validation checks PASSED** via
  `scripts/pre_commit_checks.py`.
- **PSL Compliance:** **100% Python Standard Library ONLY** (zero external
  dependencies).
- **Certification:** Documented in `TEST_READY.md`.
