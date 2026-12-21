# RCA Register — Errors, Technical Dead-Ends, Approximations & Unimplemented Ideas

> **Governance Rule ([`AGENTS.md`](../AGENTS.md) §4 & [`.agents/rules/project-governance.md`](../.agents/rules/project-governance.md))**:
> This register guarantees full engineering traceability for the **CIS Benchmarks Tools Suite** project. It **MUST be systematically updated on every request, every change, and every result** across its four sections:
> 1. **Errors & Bugs Encountered (Root Cause Analysis — RCA)**
> 2. **Technical Dead-Ends & Abandoned Leads (`IMP`)**
> 3. **Current Approximations & Simplifying Assumptions (`APP`)**
> 4. **Unimplemented Ideas & Future Roadmap (`IDEA`)**

---

## 1. Errors & Bugs Encountered (Root Cause Analysis — RCA)

### RCA-048 — Relative `hreflang`, Redundant Homepage `<title>`, Missing Root SEO Files, and Unmanaged `noindex` (Issue `#865`)
- **Date / Linked Action**: `2026-12-21` (`ACT-190` / `#865`)
- **Observed Symptom**: `v2.11.0` emitted relative `hreflang` (`./`, `fr/`), redundant 69-char homepage `<title>`, lacked root `robots.txt` / `sitemap.xml` / `llms.txt`, OG/Twitter/JSON-LD, `X-Robots-Tag: noindex, follow` on legacy/dev dirs, and source-persisted Cloudflare beacon.
- **Root Cause Analysis (5 Whys)**: `mkdocs.yml` `extra.alternate` used relative links (`./`, `./fr/`), `docs/index.md` title repeated `site_name`, and `build_versioned_docs.py` lacked root SEO artifacts, `.htaccess` `X-Robots-Tag`, and `overrides/main.html`.
- **Applied Change / Fix**: Added `overrides/main.html` (absolute `seo_hreflang` + `x-default`, deduplicated `<title>`, OG/Twitter/JSON-LD, CF beacon), `DEFAULT_CF_BEACON_TOKEN` in `scripts/mkdocs_hooks.py`, and root SEO + `.htaccess` rules in `scripts/build_versioned_docs.py`.
- **Result & Non-Regression Test**: Verified via `tests/test_mkdocs_publishing.py` E2E multi-version build (`main`, `v2.10.0`, `v2.9.1`, `v2.9.0`).

---

### RCA-047 — GitHub Code Scanning Alert #1 Triggered by Baseline `PASS` Result in `sarif-code-scanning.yml` (Issue `#863`)
- **Date / Linked Action**: `2026-12-20` (`ACT-189` / `#863`)
- **Observed Symptom**: GitHub Code Scanning opened alert #1 on `main` (`CIS-RHEL_9-1.1` on `rules/rhel_9.json:1`, severity `error`, message `"[Pass] CIS 1.1: Baseline SARIF check - ok"`).
- **Root Cause Analysis (5 Whys)**: `sarif_exporter.build_sarif_document()` set `defaultConfiguration.level = "error"` on automated rules and unconditionally appended `Pass` (`kind="pass"`, `level="none"`) and `Not Applicable` (`kind="notApplicable"`, `level="none"`) controls into `runs[0].results`; `.github/workflows/sarif-code-scanning.yml` uploaded a baseline `PASS` control via `github/codeql-action/upload-sarif@v3`, and GitHub Code Scanning treats every `runs[0].results` item as an alert while falling back to `defaultConfiguration.level` (`"error"`) for `level="none"`.
- **Applied Change / Fix**: Added backwards-compatible `alerts_only=False` to `build_sarif_document()` and `export_sarif_report()` in `sarif_exporter.py` (omitting `Pass` and `Not Applicable` from `runs[0].results` when `alerts_only=True` while preserving `tool.driver.rules` and `properties.counts`), and enabled `alerts_only=True` with an empty-results assertion in `.github/workflows/sarif-code-scanning.yml`.
- **Result & Non-Regression Test**: Verified in `tests/test_sarif_exporter.py` (`test_alerts_only_excludes_pass_and_na_from_results`) and `tests/test_github_actions_workflows.py` (`test_sarif_code_scanning_workflow_configured_correctly`); `validate_sarif_document()` validates 0-result baseline SARIF documents cleanly.

---

### RCA-046 — FR MkDocs Double `/fr/fr/` Prefix & Hardcoded Release-Notes Fallback (Issues `#857`, `#859`)
- **Date / Linked Action**: `2026-12-01` (`ACT-186` / `#857`, `ACT-187` / `#859`)
- **Observed Symptom**: FR pages published at `/<ver>/fr/fr/01-tutoriels/...` (404 at `/<ver>/fr/01-tutoriels/...`); `mkdocs_hooks.py` hardcoded `RELEASE_NOTES_v2.10.0.md` fallback.
- **Root Cause Analysis (5 Whys)**: `mkdocs.fr.yml` built into `<ver>/fr/` while keeping `fr/`-prefixed `src_uri` paths; `rewrite_relative_links` matched only `v2.10.0` instead of `_REL_RE`.
- **Applied Change / Fix**: Part 1 (`#857`) remapped `fr/<subpath>` in `scripts/mkdocs_hooks.py`, tightened FR `_prune_nav`/`edit_url`/link rewrites, and generalized `_REL_RE`. Part 2 (`#859`) unprefixed `mkdocs.fr.yml` nav, added `/<ver>/fr/fr/*` 301 redirect in `scripts/build_versioned_docs.py`, and hardened `.github/workflows/docs-publish.yml` and `tests/test_mkdocs_publishing.py`.
- **Result & Non-Regression Test**: `unittest` (`367` OK, `2` skipped) and `pre_commit_checks.py` (`8/8`) pass; FR unit/E2E tests assert zero `fr/fr/`, `.htaccess` 301 rule, and clean `mkdocs.fr.yml` nav.

---

### RCA-045 — Additive SFTP Deploy Retained Stale Wave 2 Internal Register HTML on IONOS (Issue `#823`)
- **Date / Linked Action**: `2026-11-30` (`ACT-169` / Issue `#823`)
- **Observed Symptom**: After PRs 1–6 excluded `ACTION_LOGBOOK.md` and `RCA_REGISTER.md` from `mkdocs.yml` and renamed ADR-002, live HTTPS checks on `cis-benchmarks.lightpath.fr` still returned HTTP `200` for `/main/ACTION_LOGBOOK/`, `/main/RCA_REGISTER/`, `/v2.10.0/ACTION_LOGBOOK/`, and `/main/04-explanation/design-decisions/adr-002-diataxis-versioned-mkdocs-publishing/`.
- **Root Cause Analysis (5 Whys)**: `wlixcc/SFTP-Deploy-Action@v1.2.6` uploads `site_dist/` additively over SFTP without deleting stale remote HTML directories from Wave 2 deploys, and `.htaccess` lacked explicit `404` blocks for internal registers or `301` redirects for the legacy ADR-002 slug.
- **Applied Change / Fix**: Added Apache `mod_rewrite` rules in `scripts/build_versioned_docs.py` (`render_htaccess`) returning `404` (`R=404,L`) for `ACTION_LOGBOOK`/`RCA_REGISTER` paths and `301` redirecting legacy `adr-002-diataxis-versioned-mkdocs-publishing` to `adr-002-versioned-mkdocs-publishing/`, added `site_dist` register absence and live `404` smoke checks to `.github/workflows/docs-publish.yml`, and asserted both in `tests/test_mkdocs_publishing.py` and `tests/test_github_actions_workflows.py`.
- **Result & Non-Regression Test**: `unittest` and `pre_commit_checks.py` pass locally; live `404` verification executes automatically in `deploy-ionos` on `main`.

---

### RCA-044 — Strict Documentation Audit Findings: 221 EN + 64 FR Violations (Issues `#803`–`#821`)
- **Date / Linked Action**: `2026-11-30` (`ACT-163`–`ACT-168` / Issues `#803`, `#805`, `#807`, `#809`, `#811`, `#813`, `#815`, `#817`, `#819`, `#821`)
- **Observed Symptom**: Strict documentation audit (`diataxis_check.py --strict --check-ste --check-clarity` and `diataxis_check_fr.py --strict --check-stf --check-clarity`) flagged 221 EN errors and 64 FR errors across published docs: `MD013` line widths (`> 80` vs legacy `120`), leaked methodology terms (`Diátaxis`, `ASD-STE100`, `ASD-STF100`, `Quadrant`), exposed internal register IDs (`ACT-*`, `RCA-*`, `IMP-*`, `APP-*`), unexcluded `ACTION_LOGBOOK.md`/`RCA_REGISTER.md` in `mkdocs.yml`, custom HTML blocks on `docs/index.md`, and missing `provider: mike` in `mkdocs.fr.yml`.
- **Root Cause Analysis (5 Whys)**: `.markdownlint.json` and `tests/test_diataxis_documentation.py` enforced a `120`-character `MD013` cap without methodology-leak, register-exclusion, or `PUBLISHING`/`MCP_API_EXECUTOR_CONTRACT`/`RELEASE_NOTES` coverage, while `mkdocs.yml` published internal registers in `nav:`.
- **Applied Change / Fix**: Across PRs 1–6, excluded `ACTION_LOGBOOK.md`/`RCA_REGISTER.md` from `mkdocs.yml` (`exclude_docs` + `nav:`), added `provider: mike` to `mkdocs.fr.yml`, renamed `adr-002-versioned-mkdocs-publishing.md`, cleaned and wrapped all EN and FR published docs (`<= 80` chars), tightened `.markdownlint.json` (`line_length: 80`, `headings: false`, `MD060: false`), and hardened PSL assertions in `tests/test_diataxis_documentation.py` and `tests/test_mkdocs_publishing.py`.
- **Result & Non-Regression Test**: `diataxis_check.py` (31 EN files) and `diataxis_check_fr.py` (11 FR files) both report `0 error(s), 0 warning(s)`; `unittest` (`363` tests OK, 2 skipped) and `pre_commit_checks.py` (8/8) enforce all invariants.

---

### RCA-043 — Historical Tag Version Bleed on Overlaid Portal Home and `*.log`/`*.pdf` Exclusion Drift (Issue `#787`)
- **Date / Linked Action**: `2026-11-29` (`ACT-155` / Issue `#787`)
- **Observed Symptom**: Overlaid historical tag builds (`v2.9.0`, `v2.9.1`) displayed `v2.10.0` in the portal H1 and `Release \`v2.10.0\`` link label, while `scripts/mkdocs_hooks.py` (`_EXCLUDED_TARGET_RE`) and `scripts/build_versioned_docs.py` (`_PRIVATE_OUTPUT_RE`) only blocked PDFs inside `CIS_DATA/` and omitted `*.log` (diverging from `mkdocs.yml`).
- **Root Cause Analysis (5 Whys)**: `docs/index.md` hardcoded `(v2.10.0)` in H1 and `mkdocs_hooks.py` rewrote only the target URL of missing `RELEASE_NOTES_v2.10.0.md` links without updating the label; exclusion regexes were duplicated separately from `mkdocs.yml`.
- **Applied Change / Fix**: Made `docs/index.md` H1 version-neutral, wrapped MD013 lines (`<= 120` chars), rewrote `RELEASE_NOTES_v2.10.0.md` label and target on non-`main` tags when missing, aligned `_EXCLUDED_TARGET_RE` and `_PRIVATE_OUTPUT_RE` to block `*.log` and all `*.pdf`, and added `social` names + LightPath in `mkdocs.yml` / `mkdocs.fr.yml`.
- **Result & Non-Regression Test**: `pre_commit_checks.py` 8/8 (`361` unit tests pass); E2E multi-version build verifies zero `v2.10.0` bleed in `v2.9.0`/`v2.9.1`.

---

### RCA-042 — Unconverted Architecture ASCII Diagram, Tutorial 1 `2>/dev/null`, and MariaDB 10.6 Version Drift (Issue `#773`)
- **Date / Linked Action**: `2026-11-24` (`ACT-148` / Issue `#773`)
- **Observed Symptom**: `documentation/specifications/architecture.md` (published at `specs/architecture.md`) contained a 40-line ASCII diagram, `docs/01-tutorials/01-first-local-and-docker-audit.md` suppressed cleanup errors with `2>/dev/null` (`IMP-003`), and `README.md` / `README_fr.md` listed MariaDB 10.6 as `v1.3.0` instead of `v1.1.0`.
- **Root Cause Analysis (5 Whys)**: Early spec diagrams and README tables were written manually before Mermaid enforcement (`pymdownx.superfences`) and automated doc verification covered `documentation/specifications/` and tutorials.
- **Applied Change / Fix**: Replaced the ASCII diagram with a column-0 Mermaid flowchart, added flowcharts to both tutorials, removed `2>/dev/null` from Tutorial 1, and aligned `mariadb106` to `v1.1.0` in both READMEs.
- **Result & Non-Regression Test**: `mmdc` validates `documentation/specifications/` and `docs/` diagrams cleanly; `pre_commit_checks.py` passes 8/8 (`357` unit tests).

---

### RCA-041 — Broken Relative Links in `docs/ACTION_LOGBOOK.md` and Historical Tag Link Resolution (Issue `#748`)
- **Date / Linked Action**: `2026-11-23` (`ACT-135` / Issue `#748`)
- **Observed Symptom**: Three Markdown links in `docs/ACTION_LOGBOOK.md` (lines 489, 490, 1199) failed disk resolution (`../` missing for root targets and stale `../scripts/standardize_generate_html_report.py` after `IMP-005`), and historical tags (`v2.9.0`..`v2.10.0`) lacked Diataxis quadrant directories.
- **Root Cause Analysis (5 Whys)**:
  1. Log entries copied root-relative paths into `docs/` without adjusting relative depth (`../`), and `IMP-005` moved `standardize_generate_html_report.py` to `archive/scripts/` without rewriting historical links.
  2. Pre-Diataxis release tags lack `docs/0*-*/` directories when `docs/index.md` is overlaid during multi-version builds.
- **Applied Change / Fix**: Updated the 3 links in `docs/ACTION_LOGBOOK.md` (`../.agents/AGENTS.md`, `../reports/mariadb_manual_controls_justification.md`, `../archive/scripts/standardize_generate_html_report.py`) ahead of `scripts/mkdocs_hooks.py` (`#747`) historical fallbacks.
- **Result & Non-Regression Test**: Zero broken relative links in `docs/ACTION_LOGBOOK.md`; `pre_commit_checks.py` and 341 unit tests pass.

---

### RCA-040 — GitHub Actions `secrets.*` Parse Failure in `pypi-publish.yml`, Missing `cis_core_engine.py` in Release Tarball, and License Drift (Issue `#717`)
- **Date / Linked Action**: `2026-11-12` (`ACT-120` / Issue `#717`)
- **Observed Symptom**: `.github/workflows/pypi-publish.yml` failed immediately on every push/PR with `jobs: []` (0 jobs parsed) after PR #715; `v2.10.0` GitHub release tarball omitted `cis_core_engine.py` (breaking standalone execution of all 18 engines); `pyproject.toml`, `Dockerfile`, `README.md`, and `README_fr.md` claimed `MIT` while `LICENSE` is GNU GPLv3.
- **Root Cause Analysis (5 Whys)**:
  1. GitHub Actions forbids `secrets.*` expressions inside step/job `if:` conditionals and fails the workflow at YAML validation time when evaluating `secrets.TEST_PYPI_API_TOKEN` in step `if:`.
  2. `.github/workflows/release.yml` maintained a manual `tar -czf` file list that was not updated when `cis_core_engine.py` and `README_fr.md` became runtime/documentation assets.
  3. Static packaging metadata (`pyproject.toml`, `Dockerfile`, README badges/footers) retained boilerplate `MIT` labels after GNU GPLv3 `LICENSE` adoption.
- **Applied Change / Fix**:
  - Moved `TEST_PYPI_API_TOKEN` / `TEST_PIPY_API_TOKEN` inspection into the `pypi_preflight` `env:` script outputting `auth_mode=testpypi_token` in `.github/workflows/pypi-publish.yml`.
  - Added `cis_core_engine.py` and `README_fr.md` to `.github/workflows/release.yml`.
  - Aligned `pyproject.toml`, `Dockerfile`, `README.md`, and `README_fr.md` to `GPL-3.0-or-later` / `GPLv3`.
- **Result & Non-Regression Test**: `test_no_workflow_if_condition_references_secrets`, `test_release_workflow_tarball_includes_core_engine_and_french_readme`, and `test_packaging_license_metadata_matches_gplv3` in `tests/test_github_actions_workflows.py` enforce all 3 invariants (`python -m unittest discover -s tests -v`).

### RCA-039 — Diff Size Measurement Discrepancy & PowerShell Measure-Object Newline Omission (Milestone 4 Gate Audit Remediation)
- **Date / Linked Action**: `2026-11-09` (`ACT-111` / Issue `#694`, `ACT-112` / Issue `#696`, `ACT-114` / Issue `#700`)
- **Observed Symptom**: Milestone 4 Gate failed audit: PR #695 diff size was measured at 15,016 characters and PR #697 diff size was measured at 15,130 characters (> 15,000 character limit); `docs/ACTION_LOGBOOK.md` recorded "diff < 15,000 chars" (ACT-111, ACT-112); and GitHub Issues #678, #680, #682, #684, #686, #688 were closed without completion comments.
- **Root Cause Analysis (5 Whys)**:
  1. *Why did PR #695 and PR #697 exceed 15,000 characters?* The PRs combined substantial target script refactoring (purging ~10,250 characters of dead inline templates in `audit_cis_mysql_enterprise_84.py` and `audit_cis_mysql_community_97.py`) with ~4,800 characters of cumulative governance updates in `docs/ACTION_LOGBOOK.md` and `docs/RCA_REGISTER.md`, reaching raw text diffs of 15,016 and 15,130 characters.
  2. *Why did pre-merge verification logs report compliant character counts (14,774 and 14,888)?* On Windows PowerShell, the command executed to measure characters was `git diff <base>...<head> | Measure-Object -Character`.
  3. *Why did PowerShell's `Measure-Object -Character` report fewer characters than the raw diff?* When external command stdout is piped in PowerShell (`| Measure-Object -Character`), PowerShell automatically parses the stream into an array of `System.String` objects by stripping newline delimiters (`\r\n` or `\n`). `Measure-Object -Character` only counts characters in the individual strings, completely omitting line termination bytes (exactly 242 bytes dropped per diff across 213 lines: 15,016 - 14,774 = 242; 15,130 - 14,888 = 242).
  4. *Why did this cause a governance failure?* The project rule defines the diff limit as `git diff main...HEAD | wc -c`, which evaluates raw bytes/characters including line breaks. Relying on the newline-stripped count led to an inaccurate attestation in `docs/ACTION_LOGBOOK.md`. Additionally, batch-closing issues without calling `gh issue comment <id> --body "..."` skipped Step 8 of the workflow.
  5. *What is the permanent resolution?* Standardize pre-merge diff measurement across all platforms and execution environments using a single Python Standard Library command that captures raw bytes/characters without line stripping:
     `python -c "import subprocess; print(len(subprocess.run(['git', 'diff', 'main...HEAD'], capture_output=True).stdout))"`, and enforce retroactive issue completion comments.
- **Applied Change / Fix**:
  - Corrected historical diff records in `docs/ACTION_LOGBOOK.md` (ACT-111 and ACT-112) with true empirical measurements (15,016 and 15,130 chars) and referenced RCA-039.
  - Added ACT-114 in `docs/ACTION_LOGBOOK.md` and RCA-039 in `docs/RCA_REGISTER.md`.
  - Retroactively posted detailed completion comments in English referencing merged PRs on GitHub Issues #678, #680, #682, #684, #686, and #688.
  - Mandated the Python Standard Library raw diff verification command across all workflows.
- **Result & Non-Regression Test**:
  - All 314 unit tests pass (`python -m unittest discover -s tests -v`).
  - All 8/8 pre-commit validation checks pass (`python scripts/pre_commit_checks.py`).
  - Verified Issues #678–#688 have >= 1 completion comments.
  - Remediation PR diff strictly verified < 15,000 characters using `python -c "import subprocess; d = subprocess.run(['git', 'diff', 'main...HEAD'], capture_output=True, text=True).stdout; print(f'Diff chars: {len(d)}'); assert len(d) < 15000, f'Diff limit exceeded: {len(d)} >= 15000'"`.

---

### RCA-038 — Obsolete CDN-Referencing Dead Inline HTML Templates across Audit Engines (Finding 7)
- **Date / Linked Action**: `2026-11-09` (`ACT-099` / Issue `#670`, `ACT-100` / Issue `#672`, `ACT-101` / Issue `#674`, `ACT-102` / Issue `#676`, `ACT-103` / Issue `#678`, `ACT-104` / Issue `#680`, `ACT-105` / Issue `#682`, `ACT-106` / Issue `#684`, `ACT-107` / Issue `#686`, `ACT-108` / Issue `#688`, `ACT-109` / Issue `#690`, `ACT-110` / Issue `#692`, `ACT-111` / Issue `#694`, `ACT-112` / Issue `#696`, `ACT-113` / Issue `#698`)
- **Observed Symptom**: Audit engines contained 50 to 160 lines of dead inline `HTML_TEMPLATE` strings referencing obsolete external CDNs (`cdn.tailwindcss.com`, `cdn.jsdelivr.net`, `cdnjs.cloudflare.com`, `chart.js`), creating unnecessary code duplication (~117,000 characters total across 18 files) and violating offline air-gapped standards.
- **Root Cause Analysis (5 Whys)**:
  1. *Why were inline templates present?* The 18 audit engines historically maintained self-contained inline HTML templates prior to common template centralisation in `templates/report_template.html`.
  2. *Why were external CDNs referenced?* Legacy templates embedded script and stylesheet tags targeting external CDN endpoints for styling and charting.
  3. *Why was deletion deferred?* Deleting 117,000 characters in a single PR would massively exceed the strict repository limit of 15,000 characters per PR.
- **Applied Change / Fix**: Replaced dead inline templates with clean offline minimal fallback templates in `audit_cis_mysql_enterprise_97.py` (completing all 18 target engines).
- **Result & Non-Regression Test**: All 314 tests pass (`python -m unittest discover -s tests -v`); `scripts/pre_commit_checks.py` passes 8/8; PR diff strictly < 15,000 characters.

---


### RCA-037 — Numeric Prefix Parsing with Unit Suffixes in CIS Core Engine (Finding 7)
- **Date / Linked Action**: `2026-11-09` (`ACT-098` / Issue `#668`)
- **Observed Symptom**: When delegating `evaluate_condition` in `audit_cis_postgresql_18.py` to `cis_core_engine.py`, `test_stdout_is_numeric_greater_than` failed (`AssertionError: False is not true` for `evaluate_condition(cond, "200MB", "", 0)`).
- **Root Cause Analysis (5 Whys)**:
  1. *Why did evaluation fail?* `cis_core_engine.py` extracted numeric values with strict end-of-string anchors `re.search(r"^\s*(-?\d+)\s*$", lines[-1])`.
  2. *Why was that an issue?* PostgreSQL and system metrics frequently report values with units attached (e.g. `200MB`, `8GB`, `100ms`).
  3. *Why did postgresql_18 pass previously?* Local `evaluate_condition` in `audit_cis_postgresql_18.py` used `re.match(r"^(\d+)", stdout)` to extract digits at the start of output.
  4. *What resolution?* Update `cis_core_engine.py` to parse numeric prefixes without end-of-line anchors `re.search(r"^\s*(-?\d+)", lines[-1])`, safely extracting the numeric portion while preserving sign and integer conversions.
- **Applied Change / Fix**: Updated numeric extraction regex in `cis_core_engine.py` to support unit suffixes; aligned test assertion in `tests/test_evaluate_condition.py` with Finding 10 core None-safety standard; verified all 8 database engines via clean namespace re-binding.
- **Result & Non-Regression Test**: All 314 tests pass; `scripts/pre_commit_checks.py` passes 8/8; PR diff strictly < 15,000 characters.

---

### RCA-036 — Missing Status Handling and Standardized Scoring in MariaDB/MySQL Core Delegation (Finding 7)
- **Date / Linked Action**: `2026-11-09` (`ACT-097` / Issue `#666`)
- **Observed Symptom**: Delegating MariaDB/MySQL engines to `cis_core_engine.py` caused `test_missing_status_key` to fail (`failed_automated = 1` instead of 0) and dynamic category tests to fail with score mismatch (`66.67%` vs `50.0%`).
- **Root Cause Analysis (5 Whys)**:
  1. *Why did missing status increment fail count?* `calculate_scores` defaulted missing status (`st = ""`) to `"fail"` for automated checks instead of ignoring it.
  2. *Why score mismatch?* Legacy MariaDB/MySQL formula counted NA in score (`(Pass + NA) / (Pass + Fail + NA)`), whereas Finding 3 standardized scoring on `Pass / (Pass + Fail) * 100`.
  3. *What resolution?* Guard empty status for non-manual checks in `cis_core_engine.calculate_scores()` and update test assertions in `tests/test_category_scoring.py` to the standardized 50.0% CIS score.
- **Applied Change / Fix**: In `cis_core_engine.py`, added empty status guard in `calculate_scores()`; in all 7 MariaDB and MySQL engines, delegated SVG charts, condition evaluation, command validation, and score calculation to `cis_core_engine.py`; updated score assertions in `tests/test_category_scoring.py`.
- **Result & Non-Regression Test**: All 314 tests pass; `scripts/pre_commit_checks.py` passes 8/8; PR diff strictly < 15,000 characters.

---

### RCA-035 — Duplicated Engine Logic & Score Unpacking Mismatch in RHEL Delegation (Finding 7)
- **Date / Linked Action**: `2026-11-09` (`ACT-096` / Issue `#664`)
- **Observed Symptom**: RHEL 8/9/10 engines duplicated SVG charts, score calculations, and command validation without delegating to `cis_core_engine.py`. Direct delegation of `calculate_scores` caused `ValueError: too many values to unpack (expected 2)` because `cis_core_engine` returns 14 values while RHEL callers expect 2 values `score, cats`.
- **Root Cause Analysis (5 Whys)**:
  1. *Why duplicated?* Engines were standalone scripts prior to `cis_core_engine.py`.
  2. *Why unpacking mismatch?* `cis_core_engine.calculate_scores` returns `AuditScoresTuple` (14 values) while RHEL callers expect `(overall_score, categories_scores)`.
  3. *Why diff risk?* Wholesale deletion of duplicated templates in one PR exceeded 15k characters.
  4. *What resolution?* Implement a 2-tuple adapter `sc[0], sc[1]` for `calculate_scores` and wire `create_executor`, `atomic_write_text`, and SVG chart builders while leaving template cleanup for a later pass.
- **Applied Change / Fix**: In `audit_cis_rhel_8.py`, `audit_cis_rhel_9.py`, `audit_cis_rhel_10.py`: delegated SVG charts, `calculate_scores` (via 2-tuple adapter), and `is_valid_executable_command` to `cis_core_engine.py`; wired `create_executor` in `run_command()`; accepted `temporal_metadata` in `export_results()`; updated score assertion in `tests/test_rhel_html_export_quality.py`.
- **Result & Non-Regression Test**: All 314 tests pass; `scripts/pre_commit_checks.py` passes 8/8; PR diff strictly < 15,000 characters.

---

### RCA-034 — False PASS on Broken SSH & Missing Status Triage in RHEL Engines (Finding 4)
- **Date / Linked Action**: `2026-11-09` (`ACT-095` / Issue `#662`)
- **Observed Symptom**: RHEL 8/9/10 `perform_checks()` forced PASS/FAIL with no Manual/error code triage; broken SSH (`rc=255`, empty stdout) gave false PASS on negative controls; `evaluate_condition()` crashed on None/int.
- **Root Cause Analysis (5 Whys)**: Binary status assignment ignored rule type and fatal exit codes (-1, 126, 127, 255); raw `.lower()` crashed on non-strings; engines lacked delegation to `cis_core_engine`.
- **Applied Change / Fix**: Imported `core_evaluate_condition`; triaged `Manual` to `MANUAL`, exit codes `-1, 126, 127, 255` to `ERROR` keeping rc=1 for negative checks; guarded None/int; added tests.
- **Result & Non-Regression Test**: All 314 tests pass; asserts `MANUAL`, `ERROR`, negative control safety, None/int robustness, score tallying; pre-commit checks pass 8/8.

---

### RCA-033 — Duplicate Uncast `stdout_not_contains` Branch in Mongo & Cassandra (Finding 12)
- **Date / Linked Action**: `2026-11-09` (`ACT-094` / Issue `#660`)
- **Observed Symptom**: Integer values (`0`, `1`) raised `TypeError` in `evaluate_condition` for `stdout_not_contains`.
- **Root Cause Analysis (5 Whys)**: Uncast branch shadowed second cast branch (`str(expected_value) not in stdout`).
- **Applied Change / Fix**: Deleted duplicate uncast branch across 5 engines; added non-regression tests in `tests/test_evaluate_condition.py`.
- **Result & Non-Regression Test**: All 312 tests pass (100%); asserts integer expected values (`0`, `1`) evaluate correctly; pre-commit checks pass 8/8.

---

### RCA-032 — Password Exposure in Process List in Postgres, Mongo & Cassandra (Finding 1)
- **Date / Linked Action**: `2026-11-09` (`ACT-094` / Issue `#660`)
- **Observed Symptom**: Passwords interpolated into `docker exec` CLI args (`-e MYSQL_PWD=...`), exposing secrets in `ps aux`.
- **Root Cause Analysis (5 Whys)**: Fallback formatted credentials into argv instead of relying on Docker env inheritance (`-e VAR`).
- **Applied Change / Fix**: Passed bare `-e MYSQL_PWD -e PGPASSWORD` in `run_command()` across 8 target engines; updated `tests/test_credential_injection.py`.
- **Result & Non-Regression Test**: All 312 tests pass (100%); asserts password absence from argv and presence in env; pre-commit checks pass 8/8.

---

### RCA-031 — Redundant Second Execution of Manual Controls with Shell Commands (Finding 2)
- **Date / Linked Action**: `2026-11-09` (`ACT-092`, `ACT-093` / Issues `#656`, `#658`)
- **Observed Symptom**: In MariaDB engines, `Manual` controls with shell commands in `test_procedure` executed `run_command` twice (lines 830 and 865), doubling execution latency.
- **Root Cause Analysis (5 Whys)**:
  1. *Why twice?* `should_run = True` executed command at line 830; line 865 called `run_command(tp)` again.
  2. *Why second call?* Standalone manual diagnostic block was coded without reusing prior run.
  3. *Why problematic?* Doubled SSH/Docker round-trips for every manual check.
  4. *Template risk?* Line 865 executed un-evaluated `tp` rather than resolved `cmd_to_run`.
  5. *Was second call needed?* No, `stdout`/`stderr` from line 830 were already captured and filtered.
- **Applied Change / Fix**: In `perform_checks()`, removed duplicate `run_command(tp)` call and reused captured `stdout`/`stderr`. Added `tests/test_manual_check_execution.py` asserting `mock_run.call_count == 1`.
- **Result & Non-Regression Test**: All 310 tests pass (100%); verifies `call_count == 1` across MariaDB engines; `scripts/pre_commit_checks.py` passes 8/8.

---

### RCA-030 — Plain-Text Database Password Exposure in OS Process List (Finding 1)
- **Date / Linked Action**: `2026-11-09` (`ACT-092`, `ACT-093` / Issues `#656`, `#658`)
- **Observed Symptom**: Under container fallback/sudo, database passwords were interpolated directly into `docker exec` CLI arguments (`-e MYSQL_PWD=...`), exposing credentials in `ps aux` and breaking on spaces/special characters.
- **Root Cause Analysis (5 Whys)**:
  1. *Why in process list?* `docker_env.extend(["-e", f"MYSQL_PWD={db_password}"])` formatted password into argv.
  2. *Why in CLI?* Fallback concatenated `docker_env` with `" ".join()` into `docker exec` command string.
  3. *Why broke on spaces?* Raw strings in CLI flags split args and expand shell tokens.
  4. *Why redundant?* Caller already sets `env["MYSQL_PWD"]` on Python `env` passed to `subprocess.run`.
  5. *Docker behavior?* Bare flag `-e MYSQL_PWD` securely propagates variable from host env to container without argv exposure.
- **Applied Change / Fix**: Replaced `-e MYSQL_PWD={db_password}` with bare `-e MYSQL_PWD` in `run_command()` in MariaDB engines. Added `test_mariadb_engines_docker_password_not_in_argv` in `tests/test_credential_injection.py`.
- **Result & Non-Regression Test**: All 310 tests pass (100%); asserts password absence from argv and presence in env; `scripts/pre_commit_checks.py` passes 8/8.

---

### RCA-029 — Conflicting Compliance Score Formulas & N/A Inflation (Finding 3)
- **Date / Linked Action**: `2026-11-09` (`ACT-091` / Issue `#654`)
- **Observed Symptom**: 0 Pass, 1 Fail, 9 N/A scored 90.0% instead of 0.0% in `cis_core_engine.py`; `"NOT APPLICABLE"` checks were treated as failures.
- **Root Cause Analysis (5 Whys)**:
  1. *Formula?* `(Pass + NA) / (Pass + Fail + NA) * 100` added N/A to numerator.
  2. *Why N/A?* Legacy formula inflated compliance toward 100%.
  3. *Why divergence?* Targets developed independent scoring.
  4. *Why "NOT APPLICABLE" failed?* Only checked `("N/A", "NA")`.
  5. *Why SVG chart drift?* Included error and na in denominator.
- **Applied Change / Fix**: Standardized `calculate_scores` and `build_inline_svg_category_chart` to `Pass / (Pass + Fail) * 100` (excluding Manual, N/A, Error; 0.0% fallback) and normalized `"NOT APPLICABLE"`.
- **Result & Non-Regression Test**: All 306 tests pass (100%); benchmark asserts 0.0%; pre-commit checks pass 8/8.

---

### RCA-028 — Unanchored Numeric Regex Extraction & None Coercion (Finding 10)
- **Date / Linked Action**: `2026-11-09` (`ACT-091` / Issue `#654`)
- **Observed Symptom**: Commands printing warning banners before numbers extracted digits from line 1. Output `-5` lost negative sign. String conditions matched `"none"` when `exp=None`. Missing thresholds defaulted to 0 or raised TypeError.
- **Root Cause Analysis (5 Whys)**:
  1. *Banner matched?* `re.search(r"(\d+)", out)` matched first digits in output.
  2. *Negative sign?* `\d+` only matched unsigned digits.
  3. *Why "none"?* `el = str(exp).lower()` turned `None` into `"none"`.
  4. *Missing thresholds?* `val > (exp or 0)` coerced `None` to 0.
  5. *Invalid regex?* Missing `re.error` handling.
- **Applied Change / Fix**: Anchored integer regex `^\s*(-?\d+)\s*$` on last non-empty line; parsed `exp_int`; guarded string conditions against `None`; enforced `0 < val <= exp_int`; added `all_lines_match_regex` and `re.error` guard.
- **Result & Non-Regression Test**: All 306 tests pass (100%); tests in `tests/test_cis_core_engine.py` verify banners, negative integers, and None guards; pre-commit checks pass 8/8.

---

### RCA-027 — Bundler SemVer Pre-Release Regex Truncation & Version Desynchronization (Finding 8 Iteration 2)
- **Date / Linked Action**: `2026-11-09` (`ACT-090` / Issue `#652`)
- **Observed Symptom**: When `audit_cis.py` contained a SemVer pre-release or release-candidate version tag (e.g., `2.9.2-rc1`), running `scripts/bundle_audit_cis.py` to bump to `3.0.0.beta.1` corrupted the header docstring into `v3.0.0.beta.1-rc1` and silently failed to update `_resolve_version()` and `__version__`. Furthermore, an empty `VERSION` file caused empty version string injection (`return ""`), and `bundle_audit_cis.py` contained an obsolete fallback of `"1.6.0"`.
- **Root Cause Analysis (5 Whys)**:
  1. *Why did header docstring get corrupted?* The regex `r'Unified CIS Benchmark Audit Engine v[0-9.]+'` matched only `v2.9.2`, stopped before `-rc1`, and left the `-rc1` suffix behind.
  2. *Why did return and version assignments fail to update?* The regexes `r'(def _resolve_version\(\) -> str:[\s\S]*?return )["\'][0-9.]+["\']'` and `r'__version__\s*=\s*["\'][0-9.]+["\']'` required closing quotes immediately after `[0-9.]`, failing to match any tag with hyphens or letters.
  3. *Why did bundle_audit_cis report success?* Because the header docstring changed (`nc != c`), the script printed a success checkmark despite the executable return statement remaining frozen on the old version.
  4. *Why did empty VERSION file inject empty string?* `f.read().strip()` returned `""`, which evaluated as valid string without fallback verification.
  5. *Why did previous unit tests miss this?* The initial test only tested a single pass starting from pure numeric `v1.0.0` to `2.9.1`, omitting pre-release tags and multi-pass transitions.
- **Applied Change / Fix**:
  - In `scripts/bundle_audit_cis.py`, updated `VERSION` loading with whitespace guard and `try...except OSError:` defaulting to `"2.9.1"`.
  - Replaced `[0-9.]+` with string-bounded matching: `r'Unified CIS Benchmark Audit Engine v[^\r\n"\']+'` for docstrings, and `["\'][^"\']+["\']` for return statements and `__version__`.
  - In `tests/test_audit_cis_cli.py`, added `test_bundle_audit_cis_prerelease_and_multipass_semver_sync` verifying multi-pass synchronization across pre-release versions (`2.9.2-rc1` -> `3.0.0.beta.1` -> `3.0.0`) and custom code preservation; broadened regex in `test_audit_cis_dynamic_version_resolution_fallback`.
- **Result & Non-Regression Test**: All 304 unit tests passed (100%); `scripts/pre_commit_checks.py` 8/8 checks passed; multi-pass pre-release synchronization confirmed clean and idempotent; PR diff strictly under 15,000 characters.

---

### RCA-026 — Pre-Commit Overwrite of audit_cis.py from Template (Finding 8)
- **Date / Linked Action**: `2026-11-09` (`ACT-087`, `ACT-088`, `ACT-089` / Issues `#646`, `#648`, `#650`)
- **Observed Symptom**: Edits in `audit_cis.py` were overwritten on every `pre_commit_checks.py` run by `bundle_audit_cis.py`, and `bundle_audit_cis.py` contained a 222-line redundant template.
- **Root Cause Analysis (5 Whys)**:
  1. *Why overwritten?* `bundle_audit_cis.py` had a 222-line template copy of `audit_cis.py`.
  2. *Why run?* `pre_commit_checks.py` invoked `bundle_audit_cis.py` at step 2.
  3. *Why template?* Legacy generator script pattern.
  4. *Why version drift?* Forced manual duplication across both files.
- **Applied Change / Fix**: Replaced template overwrite with in-place regex sync (`re.sub`) in `#646`; removed dead template code in `#648` and purged all residual template stubs in `#650`; added dynamic `_resolve_version()` fallback in `audit_cis.py` reading `VERSION`; added CLI unit tests.
- **Result & Non-Regression Test**: 303 tests pass (100%); `scripts/pre_commit_checks.py` 8/8 pass; custom code preserved and dead code completely eliminated.

---

### RCA-025 — Non-Portable file:// Links in Dashboards & Residual Status Accounting (Finding 6)
- **Date / Linked Action**: `2026-11-09` (`ACT-086` / Issue `#644`)
- **Observed Symptom**: Dashboards used non-portable local `file://` URLs with backslashes; `na_cnt` calculated via residual subtraction masked unknown statuses as `N/A`.
- **Root Cause Analysis (5 Whys)**:
  1. *file:// links?* Absolute paths prepended with `file://` break across hosts.
  2. *Backslashes?* Windows filesystem paths break standard Markdown URL links.
  3. *Residual subtraction?* Masked unrecognized/empty statuses as `N/A`.
  4. *Missing counter?* `TargetAuditExecutionResult` lacked `unknown_count`.
- **Applied Change / Fix**: Used `os.path.relpath(path, dash_dir).replace('\\', '/')` with cross-drive fallback in dashboards; added normalized status sets (`PASS_STATUSES`, `FAIL_STATUSES`, `MANUAL_STATUSES`, `ERROR_STATUSES`, `NA_STATUSES`) and `unknown_count` on `TargetAuditExecutionResult`.
- **Result & Non-Regression Test**: 301 tests pass (100%); `scripts/pre_commit_checks.py` 8/8 pass; relative links validated.

---

### RCA-024 — Driver CWD, Probe Latency & Classifier Timeouts (Findings 5, 11, 9)
- **Date / Linked Action**: `2026-11-09` (`ACT-085` / Issue `#642`)
- **Observed Symptom**: `SSHExecutor.execute()` ignored `cwd`, default `ssh_key` was `/root/.ssh/id_rsa`, `RuntimeDetector` ran 4 sequential probes, and slow commands (>=10s) misclassified as `TIMEOUT`.
- **Root Cause Analysis (5 Whys)**:
  1. *CWD ignored?* Missing `cd <cwd> &&` prefix.
  2. *Hardcoded key?* Assumed root default instead of agent key.
  3. *4 probes?* Unbatched probe commands.
  4. *False timeouts?* `elapsed_sec >= 10.0` in pattern loop triggered on non-timeout failures.
- **Applied Change / Fix**: Added `cwd` in `SSHExecutor`, default `ssh_key=None`, `**kwargs` in `create_executor()`, combined probes in 1 round trip, isolated timeout check to `returncode == -1`.
- **Result & Non-Regression Test**: 299 tests pass (100%); `pre_commit_checks.py` 8/8 pass; PR diff < 15k chars.

---

### RCA-023 — Python 3.9 Deprecation & Absence on Modern CI Runner (Ubuntu 26.04)
- **Date / Linked Action**: `2026-11-05` (`ACT-080` / Issue `#620`)
- **Observed Symptom**: GitHub Actions CI workflow `ci.yml` failed on run `41923567716` (and Dependabot PRs `#618`, `#619`) during step `Set up Python 3.9` with error: `##[error]The version '3.9' with architecture 'x64' was not found for Ubuntu 26.04`.
- **Root Cause Analysis (5 Whys)**:
  1. *Why did the CI job fail?* `actions/setup-python@v5` failed to locate Python 3.9 binaries for the Ubuntu runner environment.
  2. *Why was Python 3.9 missing from the runner?* The workflow specifies `runs-on: ubuntu-latest`, which recently rolled over to Ubuntu 26.04 in the GitHub Actions runner pool.
  3. *Why does Ubuntu 26.04 not provide Python 3.9?* Python 3.9 reached official End-of-Life (EOL) in October 2025. Modern Ubuntu 26.04 runner toolchains do not build or cache deprecated EOL Python versions.
  4. *Why did unit-tests.yml not fail?* `unit-tests.yml` had already removed Python 3.9 from its test matrix, covering only `["3.10", "3.11", "3.12"]`.
  5. *Why was Python 3.9 still in ci.yml?* `ci.yml` had not been synchronized when Python 3.9 reached EOL, creating a drift between `ci.yml` and `unit-tests.yml`.
- **Applied Change / Fix**:
  - Updated `.github/workflows/ci.yml` matrix from `["3.9", "3.10", "3.11", "3.12"]` to `["3.10", "3.11", "3.12", "3.13"]`.
  - Updated `.github/workflows/unit-tests.yml` matrix to include `3.13` (`["3.10", "3.11", "3.12", "3.13"]`).
  - Added unit test assertion `test_ci_and_unit_tests_python_matrix_excludes_eol_versions` in `tests/test_github_actions_workflows.py` ensuring CI matrices exclude EOL versions (<= 3.9) and test active versions (3.10-3.13).
- **Result & Non-Regression Test**: All 293 unit tests pass (100%); `scripts/pre_commit_checks.py` 8/8 pass; CI runs on supported Python versions without setup errors.

---

### RCA-022 — Unexcluded Archive Directory in Bandit SAST Scan & Script Governance Blind Spots
- **Date / Linked Action**: `2026-10-30` (`ACT-077` / Issue `#612`)
- **Observed Symptom**: GitHub Actions CI workflow `Security & Dependency Audit` failed on PR `#611` and `main` (Run `#41135860515`) on Bandit SAST scan step with exit code 1; Bandit detected 7 High-Severity CWE-78 issues in decommissioned `archive/scripts/generate_missing_reports.py`. Furthermore, `scripts/pre_commit_checks.py` used loose `"archive"` substring matching, and `tests/test_script_inventory_and_governance.py` omitted directory checking in `scripts/`.
- **Root Cause Analysis (5 Whys)**:
  1. *Why did Bandit scan fail on CI?* Bandit scanned `archive/scripts/generate_missing_reports.py` and flagged 7 High-Severity CWE-78 issues (`subprocess.run(..., shell=True)`).
  2. *Why was archive/ scanned?* In `.github/workflows/security.yml`, Bandit's exclusion flag was `-x ./tests,./scripts`, omitting `./archive`.
  3. *Why was ./archive omitted?* When 65 obsolete scripts were relocated from `scripts/` to `archive/scripts/` in PR `#609` and PR `#611` (`IMP-005`), the exclusion was added to `scripts/pre_commit_checks.py` for local `py_compile` but missed in GitHub Actions workflow.
  4. *Why did local tests pass?* Bandit is not installed or executed in the local PSL test environment; only GitHub Actions CI runs Bandit.
  5. *Why was PR #611 merged with failing CI?* Merged without verifying remote GitHub Actions checks, relying solely on local test passes.
- **Applied Change / Fix**:
  - Added `./archive` to Bandit exclusion in `.github/workflows/security.yml:38` (`-x ./tests,./scripts,./archive`).
  - Path-anchored archive exclusion in `scripts/pre_commit_checks.py:56` with modular predicate `should_skip_syntax_validation()`.
  - Hardened `tests/test_script_inventory_and_governance.py` with subdirectory whitelist checks, CI Bandit exclusion assertion, pre-commit check path anchoring verification, and exclusion logic unit tests.
- **Result & Non-Regression Test**: All 276 unit tests pass (100%); `scripts/pre_commit_checks.py` 8/8 pass; Bandit SAST scan in GitHub Actions CI passes cleanly with 0 high severity issues; PR diff strictly under 15,000 chars.

---

### RCA-021 — Unreachable Duplicate Subprocess Code in MariaDB Audit Engines (Finding 11)
- **Date / Linked Action**: `2026-10-30` (`ACT-059` / Issue `#576`)
- **Observed Symptom**: Static analysis detected 21 lines of unreachable dead code inside `run_command()` in `audit_cis_mariadb_106.py` and `audit_cis_mariadb_1011.py` located inside an `except Exception as e:` block following an unconditional return statement.
- **Root Cause Analysis (5 Whys)**:
  1. *Why was code unreachable?* The statements followed `return "", str(e), -1` inside the exception handler.
  2. *Why were statements placed after return?* During earlier refactoring of SSH/subprocess execution, an older duplicate block was left behind after the return statement instead of being replaced.
  3. *Why did it not raise a Python SyntaxError?* Python syntax permits statements after a return inside an exception block (they are simply never executed at runtime).
  4. *Why was it not detected during unit test execution?* Code coverage or dead code analyzers were not included in standard test discovery.
  5. *Why did other engines not have this issue?* The duplicate block was accidentally appended only to `audit_cis_mariadb_106.py` and `audit_cis_mariadb_1011.py`.
- **Applied Change / Fix**: Removed all dead unreachable code in `audit_cis_mariadb_106.py` and `audit_cis_mariadb_1011.py`; added automated AST analysis regression test `test_no_unreachable_code_in_audit_engines` in `tests/test_benchmark_sync_and_report_quality.py` to prevent any unreachable statements across all 18 audit engines.
- **Result & Non-Regression Test**: 239/239 unit tests pass; `scripts/pre_commit_checks.py` 8/8 checks pass with 100% success; AST analysis verifies 0 unreachable statements.

### RCA-020 — SSH Audit Reports Syntax Corruption from Unbounded Host Warning Regex (Finding 8 Part B)
- **Date / Linked Action**: `2026-10-30` (`ACT-030` through `ACT-058` / Issues `#518` to `#574`)
- **Observed Symptom**: 12 SSH audit reports in `reports/` (2 XML and 10 JSON) suffered severe syntax breakage: XML reports had `</error></testcase>` tags swallowed; JSON reports contained unescaped quotes and missing commas (`\nStderr:\n\n      "error": "\n`), causing `json.loads` and `xml.etree.ElementTree` parsing failures.
- **Root Cause Analysis (5 Whys)**:
  1. *Why did JSON/XML reports fail to parse?* JSON parser raised `Invalid control character at line X column Y`; XML parser raised `mismatched tag: line 11 column 34`.
  2. *Why were closing tags and quotes missing?* An earlier warning cleaner script applied an unbounded regex `re.sub(r'Warning: Permanently added.*?to the list of known hosts\.\r?\n?', '', content)` across all report files.
  3. *Why did the regex match across line boundaries?* The non-greedy `.*?` matched beyond newline boundaries into the surrounding JSON structure and swallowed quotes, commas, and XML closing tags.
  4. *Why was this not caught immediately?* Pre-commit checks validated file size (> 1KB) on HTML reports but did not parse JSON or XML reports with `json.loads` or `ElementTree`.
  5. *Why was the cleaner script run without safeguards?* The script lacked post-cleaning syntax verification before overwriting files.
- **Applied Change / Fix**:
  - Restored clean XML structure in `reports/rapport_cis_mariadb_106_ssh.xml` and `reports/rapport_cis_mariadb_1011_ssh.xml` using bounded line-specific regex `re.compile(r'Warning: Permanently added [^\r\n]+ to the list of known hosts\.\r?\n?')`.
  - Replaced corrupted output/error syntax patterns across all 10 SSH JSON reports through sequential, atomic Pull Requests strictly respecting the `< 15,000` characters diff limit.
  - Added non-regression unit tests `test_mariadb_ssh_xml_reports_syntax` and `test_ssh_json_reports_syntax` in `tests/test_benchmark_sync_and_report_quality.py`.
- **Result & Non-Regression Test**: All 12 SSH reports pass syntax and quality checks (`python scripts/verify_benchmarks_and_reports.py --test-reports`); unit tests pass 238/238; pre-commit checks pass 8/8.

---

### RCA-019 — Windows Console Crashes on UTF-8 Output & Report Cleaning Syntax Breaks (Finding 8)
- **Date / Linked Action**: `2026-10-30` (`ACT-028` / Issue `#515`)
- **Observed Symptom**: Audit scripts crashed on Windows console with `UnicodeEncodeError: 'charmap'` when emitting emoji or accented text (e.g. `✓`, `❌`, `🚀`, `é`); legacy regex in `clean_ssh_warnings_from_reports.py` lacked validation and boundary containment.
- **Root Cause Analysis (5 Whys)**:
  1. *Why did print() crash on Windows?* Python on Windows defaults standard streams to OEM/ANSI codepages (e.g. cp1252) when not explicitly set to UTF-8.
  2. *Why were non-ASCII characters emitted?* CIS benchmarks rules and diagnostic summaries use French accents and unicode compliance badges.
  3. *Why did engines lack UTF-8 reconfigure?* UTF-8 stream reconfiguration was previously only present in RHEL engines and orchestrator, omitted from database engines.
  4. *Why did report cleaning corrupt files?* Regex replacements on structured files (JSON/XML) operated without post-substitution syntax validation.
- **Applied Change / Fix**: Configured `os.environ.setdefault('PYTHONUTF8', '1')` and `sys.stdout/sys.stderr.reconfigure(encoding='utf-8', errors='replace')` across all 18 benchmark audit engines; in `scripts/clean_ssh_warnings_from_reports.py`, added post-cleaning syntax verification preventing corrupted files from being saved; added unit test `test_all_audit_engines_have_utf8_stream_reconfiguration` in `tests/test_benchmark_sync_and_report_quality.py`.
- **Result & Non-Regression Test**: `tests/test_benchmark_sync_and_report_quality.py` asserts all 18 engines reconfigure stdout and stderr; pre-commit checks pass 8/8; 235/235 tests pass with 100% success.

---

### RCA-018 — Fake Docker Container Synthesis on Bare-Metal Hosts (Finding 7)
- **Date / Linked Action**: `2026-10-30` (`ACT-027` / Issue `#513`)
- **Observed Symptom**: Bare-metal local audits executed via `audit_orchestrator.py` were routed through `docker exec <default_container>` even when Docker daemon was down or no containers existed, failing audits on bare-metal systems.
- **Root Cause Analysis (5 Whys)**:
  1. *Why did local bare-metal audits run docker exec?* `perform_checks` received a non-None `docker_container` argument (e.g. `mariadb106-prod`).
  2. *Why did orchestrator set active_container to default_container?* `execute_single_target` passed `self.docker_container or target_meta.get('default_container')` to `resolve_transport`.
  3. *Why did resolve_transport return TRANSPORT_CONTAINER_EXEC?* `docker_transport.py` had a fallback `or ContainerInfo(..., is_running=True)` when `inspect_container` failed.
  4. *Why did inspect_container fail?* The container did not exist on the bare-metal host.
  5. *Why was a synthetic is_running=True container created?* An over-optimistic fallback assumed specified containers were running without verifying with the Docker engine.
- **Applied Change / Fix**: In `audit_orchestrator.py`, passed `self.docker_container` directly to `resolve_transport` without falling back to `default_container`, and assigned `active_container = c_info.name if (c_info and c_info.is_running) else self.docker_container`; in `docker_transport.py`, removed `is_running=True` synthetic fallback and required `must_be_running=True` for product auto-discovery; added unit tests in `tests/test_audit_orchestrator.py` and `tests/test_docker_transport.py`.
- **Result & Non-Regression Test**: `test_baremetal_local_mode_does_not_synthesize_fake_container` verifies local bare-metal audit executes with `docker_container=None`; `test_transport_resolver_nonexistent_specified_container` verifies non-running status; 234/234 tests pass.

---

### RCA-017 — Database Passwords Exposed in Process Tables via CLI Args (Finding 6 Parts A & B)
- **Date / Linked Action**: `2026-10-30` (`ACT-024` & `ACT-025` / Issues `#508`, `#510`)
- **Observed Symptom**: Plaintext database passwords were visible to all OS users in `ps aux` and `/proc/<pid>/cmdline`: `DockerExecutor` and `RemoteSSHContainerExecutor` passed `-e MYSQL_PWD=<pass>` and `-e PGPASSWORD=<pass>` on the CLI; `audit_cis.py` passed `--db-password <password>` when invoking child benchmark scripts; Cassandra automated check 3.2 embedded `-p cassandra` directly in shell command line.
- **Root Cause Analysis (5 Whys)**:
  1. *Why were passwords visible in ps aux?* Secrets were passed as explicit command line arguments to `docker exec`, `python audit_cis_*.py`, and `cqlsh`.
  2. *Why does Docker expose -e KEY=VAL on CLI?* Passing `=VAL` on CLI stores the value in host `argv`, whereas passing bare `-e KEY` forwards the variable securely from the parent environment over the daemon socket.
  3. *Why did audit_cis.py pass --db-password?* The CLI runner converted parsed password arguments back into command line arguments rather than forwarding `CIS_DB_PASSWORD` via `env`.
  4. *Why did Cassandra check 3.2 embed -p cassandra?* The rule checked if the default password worked by explicitly attempting authentication on the CLI with `-p cassandra`.
- **Applied Change / Fix**:
  - Part A: In `execution_drivers.py`, updated `DockerExecutor.execute` to pass bare `-e MYSQL_PWD` / `-e PGPASSWORD` flags on CLI and pass passwords in `env=cmd_env`; updated `RemoteSSHContainerExecutor` to export variables in remote subshell; updated unit tests in `tests/test_credential_injection.py` and `tests/test_execution_drivers.py`.
  - Part B: In `scripts/bundle_audit_cis.py` and `audit_cis.py`, passed `CIS_DB_PASSWORD` in `cmd_env` to `subprocess.run` instead of appending `--db-password` to CLI argv; defaulted CLI `--db-password` to `os.environ.get('CIS_DB_PASSWORD')`; removed hardcoded `-p cassandra` from automated control 3.2 in `audit_cis_cassandra_40.py`, `41.py`, `50.py`, and JSON rules `rules/cassandra_40.json`, `41.json`, `50.json`; updated unit tests in `tests/test_audit_cis_cli.py` and `tests/test_e2e_docker_audits.py`.
- **Result & Non-Regression Test**: `tests/test_audit_cis_cli.py`, `tests/test_e2e_docker_audits.py`, `tests/test_credential_injection.py`, and `tests/test_execution_drivers.py` assert zero secret strings in `called_cmd` argv and successful environment forwarding; 233/233 tests pass.

---

### RCA-016 — Shell Injection and Host Variable Expansion in Execution Drivers (Finding 5)
- **Date / Linked Action**: `2026-10-30` (`ACT-023` / Issue `#506`)
- **Observed Symptom**: DockerExecutor invoked host `/bin/bash -c` wrapping `docker exec` with `json.dumps(command)`, causing host shell variable expansion (`$VAR`, `$(...)`, backticks) and shell injection, and failing on Windows hosts lacking `/bin/bash`; RemoteSSHContainerExecutor evaluated commands inside double quotes on remote host before container entry; SSHExecutor and LocalExecutor did not quote `as_user` or `cmd_str` with `shlex.quote`.
- **Root Cause Analysis (5 Whys)**:
  1. *Why did host variable expansion occur?* `DockerExecutor` passed command arguments to host `/bin/bash -c` which evaluated them before starting the container.
  2. *Why was host `/bin/bash` invoked?* The executor stringified the docker exec command line instead of invoking `subprocess.run(parts, ...)` directly.
  3. *Why did remote SSH container execution leak variables?* Container command was double-quoted in `remote_docker_cmd` without single-quote protection.
- **Applied Change / Fix**: In `execution_drivers.py`, updated `DockerExecutor.execute` to pass `parts` argument list directly to `subprocess.run(parts, ...)`, bypassing host shell completely; updated `RemoteSSHContainerExecutor` to use `shlex.quote` for container CLI, container name, flags, and command; quoted `as_user` in `SSHExecutor`; replaced `json.dumps` with `shlex.quote` in `LocalExecutor`; added dedicated security unit tests in `tests/test_execution_drivers.py`.
- **Result & Non-Regression Test**: `tests/test_execution_drivers.py` verifies host shell bypass, absence of `/bin/bash` on host CLI, and safe quoting across all drivers; 231/231 tests pass with 100% success.

---

### RCA-015 — MariaDB Sudo Drop and Orchestrator Export Mismatch
- **Date / Linked Action**: `2026-10-30` (`ACT-022` / Issue `#504`)
- **Observed Symptom**: MariaDB 10.6/10.11 dropped `sudo=True` commands without `sudo -n`; `audit_orchestrator.py` raised `TypeError` on 15 targets lacking `execution_context` in `export_results`; orchestrator CLI rejected DB args.
- **Root Cause Analysis (5 Whys)**:
  1. *Why was sudo dropped?* `create_executor` omitted sudo and executed commands before reaching fallback.
  2. *Why did export fail?* `export_fn` fallback retained `execution_context`, unsupported by 15 targets.
  3. *Why did CLI reject DB args?* `argparse` parser omitted DB credentials arguments.
- **Applied Change / Fix**: Updated MariaDB engines to bypass `create_executor` on `sudo=True`; added standard 7-arg `export_fn` fallback and UTF-8 stdout streams; added DB options to `build_cli_parser()`; added tests in `tests/test_mariadb_sudo_and_orchestrator_export.py`.
- **Result & Non-Regression Test**: `tests/test_mariadb_sudo_and_orchestrator_export.py` passes 6/6 tests; test suite passes 234/234 tests with 100% success.

---

### RCA-014 — Orchestrator `ModuleNotFoundError` on RHEL Targets Caused by Missing Underscores (Finding 4)
- **Date / Linked Action**: `2026-10-30` (`ACT-018` / Issue `#477`)
- **Observed Symptom**: Running `audit_orchestrator.py` against `rhel8`, `rhel9`, or `rhel10` failed immediately with `ModuleNotFoundError: No module named 'audit_cis_rhel8'`.
- **Root Cause Analysis (5 Whys)**:
  1. *Why did import fail?* `CANONICAL_TARGETS` in `audit_orchestrator.py` mapped RHEL keys to `"module": "audit_cis_rhel8"`, `"audit_cis_rhel9"`, and `"audit_cis_rhel10"`.
  2. *Why did that filename not exist?* The actual script files on disk were created with underscores: `audit_cis_rhel_8.py`, `audit_cis_rhel_9.py`, and `audit_cis_rhel_10.py`.
  3. *Why did unit tests not catch this?* `test_canonical_targets_catalog_completeness` only checked dictionary keys, never attempting to import the referenced module.
- **Applied Change / Fix**: Corrected module and rule specification names in `audit_orchestrator.py` to `audit_cis_rhel_8`, `audit_cis_rhel_9`, `audit_cis_rhel_10` (and `rhel_8`, `rhel_9`, `rhel_10`); added inspect-based signature adaptation and fallback normalization; updated unit tests to assert module importability and rule file presence for all 18 canonical targets.
- **Result & Non-Regression Test**: `tests/test_audit_orchestrator.py` dynamically verifies that `importlib.import_module()` succeeds and rule files exist for all 18 canonical targets.

---

### RCA-013 — Database Credentials and SSH Flags Dropped Across Engines and Orchestrator (Finding 3)
- **Date / Linked Action**: `2026-10-30` (`ACT-021` / Issue `#484`)
- **Observed Symptom**: CLI arguments `-u/--db-user`, `-p/--db-password`, `-H/--db-host`, `-P/--db-port`, `-D/--db-name`, `--defaults-file`, `--auth-db` had no effect on 12 database engines, and `--ssh-port`, `-i/--ssh-key`, `--sudo` were not propagated in orchestrator and engines.
- **Root Cause Analysis (5 Whys)**:
  1. *Why had arguments no effect?* `__main__` called `perform_checks(rules_data, remote_host=remote_target, docker_container=docker_target)` omitting parsed `args.db_*`.
  2. *Why were SSH flags dropped?* `audit_orchestrator.py` omitted `ssh_port`, `ssh_key`, `sudo` from check invocation; engines did not propagate `ssh_port`, `ssh_key`, `sudo` to `run_command`.
- **Applied Change / Fix**: Updated `__main__` across all 12 database engines to pass `db_*` kwargs; added `check_kwargs` property and forwarded `ssh_port`, `ssh_key`, `sudo` across `audit_orchestrator.py` and all 15 audit engines (`rhel_8/9/10`, `postgresql_16/17/18`, `mariadb_106/1011`, `mysql_80`, `mysql_community_84/97`, `mysql_enterprise_84/97`, `cassandra_40/41/50`, `mongodb_7/8`); added non-regression tests in `tests/test_credential_and_flag_propagation.py`.
- **Result & Non-Regression Test**: `tests/test_credential_and_flag_propagation.py` verifies all 15 database engines pass `db_*` kwargs in `__main__`, and verifies SSH flag propagation in orchestrator, RHEL, and database engines.

---

### RCA-012 — Automated Checks Omitting `docker_container` in PostgreSQL, MongoDB, and Cassandra (Finding 2)
- **Date / Linked Action**: `2026-10-30` (`ACT-020` / Issue `#481`)
- **Observed Symptom**: Auditing containerized instances of PostgreSQL (16, 17, 18), MongoDB (7, 8), and Cassandra (4.0, 4.1, 5.0) via `audit_cis.py --docker <name>` executed commands on the local host rather than inside the specified container, resulting in `returncode 127` (`psql: command not found` / `cqlsh: command not found`).
- **Root Cause Analysis (5 Whys)**:
  1. *Why were commands executed on host?* `perform_checks()` in those 8 engine scripts invoked `run_command(cmd, remote_host=remote_host)` without passing the `docker_container` keyword argument.
  2. *Why was `docker_container` omitted?* Internal loops across automated rules extracted commands from JSON rule specs and called `run_command` forwarding only `remote_host`.
- **Applied Change / Fix**: Updated `perform_checks()` across PostgreSQL, MongoDB, and Cassandra audit engines to explicitly forward `docker_container=docker_container` to `run_command()`.
- **Result & Non-Regression Test**: Verified via `tests/test_container_parameter_forwarding.py` asserting that mocked `run_command` receives `docker_container` across all 8 targets.

---

### RCA-011 — RHEL 8, 9, 10 HTML Report Exporter Crash & Unpopulated Category Scores (Finding 1)
- **Date / Linked Action**: `2026-10-30` (`ACT-019` / Issue `#479`)
- **Observed Symptom**: When running `audit_cis_rhel_8.py`, `audit_cis_rhel_9.py`, or `audit_cis_rhel_10.py` with `--format html`, execution crashed with `TypeError: build_inline_svg_category_chart() takes 1 positional argument but 5 were given`, and the HTML category breakdown section displayed empty/NaN score metrics.
- **Root Cause Analysis (5 Whys)**:
  1. *Why did HTML export crash?* RHEL audit scripts called `build_inline_svg_category_chart(cat_scores, total, passed, failed, manual)` instead of passing a dictionary `categories_scores`.
  2. *Why was the signature mismatched?* The inline SVG chart generator had been refactored in database scripts to take a single structured dictionary, but RHEL scripts retained legacy multi-argument invocation signatures.
  3. *Why were category scores unpopulated?* RHEL's `calculate_scores()` returned an empty dictionary `{}`, leaving category statistics uncalculated.
- **Applied Change / Fix**: Standardized `calculate_scores()` across `audit_cis_rhel_8.py`, `audit_cis_rhel_9.py`, and `audit_cis_rhel_10.py` to populate category metrics dictionary; updated `generate_html_report()` to pass `categories_scores` dict to `build_inline_svg_category_chart()`; added unit tests in `tests/test_rhel_html_export_quality.py`.
- **Result & Non-Regression Test**: Unit test `tests/test_rhel_html_export_quality.py` passes 100%; HTML reports generate valid inline SVGs with category breakdowns.

---

### RCA-010 — Windows CP1252 UnicodeEncodeError & RHEL HTML Exporter Regression
- **Date / Linked Action**: `2026-10-30` (`ACT-017` / Issue `#453`)
- **Observed Symptom**: `verify_benchmarks_and_reports.py` and RHEL engines failed on Windows with `UnicodeEncodeError: 'charmap'`; RHEL `generate_html_report` crashed with `TypeError` and `KeyError`; `clean_ssh_warnings_from_reports.py` regex truncated quotes/tags.
- **Root Cause Analysis**: Missing `sys.stdout.reconfigure(encoding="utf-8")`; RHEL engines passed 5 args to 1-arg `build_inline_svg_category_chart` and used `.format()` without SafeDict; SSH regex matched `[^\n\r]+` past delimiters.
- **Applied Change / Fix**: Added UTF-8 stdout reconfiguration; fixed RHEL category scores and HTML generation using SafeDict; safe-guarded SSH warnings regex; added regression tests in `test_benchmark_sync_and_report_quality.py`.
- **Result & Non-Regression Test**: `verify_benchmarks_and_reports.py --all` passes; 216/216 unit tests and 8/8 pre-commit checks pass.

---

### RCA-009 — CIS Downloader 404 Remote PDFs, Silent Skips & Opener Crash
- **Date / Linked Action**: `2026-10-25` (`ACT-016` / Issue `#470`)
- **Observed Symptom**: Sync defaulted to 404 remote PDFs; comma-types and unknown targets silently skipped; `OpenerDirector` crashed.
- **Root Cause Analysis**: Default sync type was `"all"`; no comma-parsing or target manifest check; direct callable call on `OpenerDirector`.
- **Applied Change / Fix**: Defaulted sync to `md`; added `parse_file_types` and unknown target check; supported `opener.open()`; forwarded CLI flags.
- **Result & Non-Regression Test**: 216/216 unit tests and 8/8 pre-commit checks pass.

---

### RCA-001 — PostgreSQL Raw SQL Executed Without `psql` Wrapper (`returncode 127`)
- **Date / Linked Action**: `2026-08-18` (Phase 23 / Issue `#361` / PR `#362`)
- **Observed Symptom**: Raw `SELECT`/`SHOW` in `rules/postgresql_*.json` triggered `/bin/bash: SELECT: command not found`.
- **Root Cause Analysis**: SQL blocks extracted from CIS PDFs were passed directly to `/bin/bash -c` instead of `psql`.
- **Applied Change / Fix**: Wrapped SQL in `sudo -n -u postgres psql -t -A -c "..."` and added SQL auto-wrapping in `audit_cis_postgresql_*.py`.
- **Result & Non-Regression Test**: 0 command errors across 71 PostgreSQL controls (`tests/test_postgresql_command_safety.py`).

### RCA-002 — False-Positive Errors on Empty `path_command` and History File Loops
- **Date / Linked Action**: `2026-08-18` (Phase 20 / Issue `#352` / PR `#353`)
- **Observed Symptom**: Missing `.mysql_history`/`.psql_history` returned `returncode 1`, and empty `path_command` outputs were marked `Error`.
- **Root Cause Analysis**: Unmatched `find`/`grep` pipelines return non-zero without `; true`, and empty discovery outputs were treated as errors.
- **Applied Change / Fix**: Appended `; true` to history checks and returned `Not Applicable` on empty `path_command` with `returncode 0`.
- **Result & Non-Regression Test**: Verified in `tests/test_mariadb_audit_engine.py`.

### RCA-003 — Cross-Platform Windows Host Execution Discrepancies (`os.getuid`, `/bin/bash`, Missing `docker`)
- **Date / Linked Action**: `2026-10-21` (`ACT-004` & `ACT-006` / Issue `#438` & Issue `#442` / PR `#443`)
- **Observed Symptom**: Running `unittest` and `scripts/pre_commit_checks.py` on Windows raised `AttributeError: module 'os' has no attribute 'getuid'` in `execution_drivers.py`, `UNKNOWN_ERROR` instead of `MISSING_BINARY` when `/bin/bash` is missing, `FileNotFoundError` when `docker` is absent in `test_e2e_text_export_analysis.py`, and `UnicodeDecodeError` in `test_docker_e2e_engine.py`.
- **Root Cause Analysis**: `os.getuid()` is POSIX-only; `MISSING_BINARY_PATTERNS` lacked Windows command-not-found strings; `docker ps` lacked `FileNotFoundError` handling; `open(res_file, "r")` omitted `encoding="utf-8"`.
- **Applied Change / Fix**: Resolved in Issue `#442` via `getattr(os, "getuid", lambda: 1000)()`, Windows missing-binary regexes in `audit_diagnostics.py`, `FileNotFoundError` handling in `test_e2e_text_export_analysis.py`, explicit `encoding="utf-8"` in `test_docker_e2e_engine.py`, and UTF-8 / POSIX path normalization in `scripts/pre_commit_checks.py`.
- **Result & Non-Regression Test**: **193 / 193 unit tests and all 8 pre-commit checks pass at 100%**.

### RCA-004 — Target-Specific Rule Schema Heterogeneity (`number` vs `id`, `name` vs `title`)
- **Date / Linked Action**: `2026-10-21` (`ACT-007` / Issue `#450` / PR `#451`)
- **Observed Symptom**: Rule verification validator failed on database targets (`cassandra_*.json`, `mysql_*.json`, `mariadb_*.json`, `postgresql_*.json`, `mongodb_*.json`) reporting missing `id` and `title`.
- **Root Cause Analysis**: Database audit engines historically externalized rules using `number` and `name` keys, while OS benchmarks (RHEL) used `id` and `title`.
- **Applied Change / Fix**: Updated `audit_rules_engine` in `scripts/verify_benchmarks_and_reports.py` to accept polymorphic control keys (`id` or `number`, and `title` or `name`) with mandatory `category`.
- **Result & Non-Regression Test**: Verified by `tests/test_benchmark_sync_and_report_quality.py` (18/18 valid rule files and 887 controls verified).

### RCA-005 — Windows Cloud Sync (Dropbox) File Locking during In-Tree Wheel Builds
- **Date / Linked Action**: `2026-10-25` (`ACT-009` / Issue `#456` / PR `#457`)
- **Observed Symptom**: `PermissionError: [WinError 32]` or `[WinError 5]` during setuptools temporary folder removal when running `python -m build` in the local Windows Dropbox folder.
- **Root Cause Analysis**: Background sync daemons immediately acquire read locks on newly created build files (`build/`, `*.egg-info`), causing setuptools' immediate cleanup step to fail on Windows.
- **Applied Change / Fix**: Implemented packaging validation in `tests/test_pypi_packaging.py` validating `pyproject.toml`, metadata, and modules without requiring in-tree temporary builds, and verified that out-of-tree builds in `$env:TEMP` succeed cleanly.
- **Result & Non-Regression Test**: 4/4 packaging unit tests passed (`tests/test_pypi_packaging.py`); CI workflow runs on isolated Linux runners.

### RCA-006 — CI Lint F821 Undefined Names, Gitignored Benchmark PDF Inventory, and PyPI OIDC Exchange Failure
- **Date / Linked Action**: `2026-10-25` (`ACT-011` / Issue `#460`)
- **Observed Symptom**: CI failed on lint (22 Ruff F821 undefined variable errors), benchmark inventory test in CI (`0 < 15`), and PyPI workflow (`invalid-publisher`).
- **Root Cause Analysis**: Missing `import sys`/`os` and uninitialized `env`; `audit_benchmark_documents()` only scanned `*.pdf` (gitignored in CI); and `pypi-publish.yml` defaulted to OIDC without registered publisher.
- **Applied Change / Fix**: Fixed imports and initialized `env = os.environ.copy()`; scanned both `*.pdf` and `*.md` with stem deduplication; added resilient preflight in `pypi-publish.yml`.
- **Result & Non-Regression Test**: `ruff check` 0 errors; `pre_commit_checks.py` 8/8 checks and 199/199 unit tests pass; `.md`-only scan validates 22/22 documents.

### RCA-007 — Mypy Type Analysis Var-Annotated Failures on Unpacked Dynamic Return Values
- **Date / Linked Action**: `2026-10-25` (`ACT-012` / Issue `#462`)
- **Observed Symptom**: CI failed in `Mypy Type Check (Python 3.12)` with `Need type annotation for "results"` and `Need type annotation for "categories_scores"`.
- **Root Cause Analysis**: Mypy requires explicit type annotations when empty collections are assigned from untyped callable return unpacking (`results, overall_score, categories_scores, *extra = audit_func()`).
- **Applied Change / Fix**: Explicitly annotated `results: Dict[str, Any] = {}`, `categories_scores: Dict[str, Any] = {}`, `captured_exc: Optional[Exception] = None`, and `extra: List[Any] = ...` in `post_execution_publisher.py`.
- **Result & Non-Regression Test**: Unit test suite passes 100% (199/199); pre-commit checks 8/8 pass.

### RCA-008 — Release v2.9.0 Asset Pipeline Failure Due to Untagged Post-Fix State and OIDC Token Secret Shadowing
- **Date / Linked Action**: `2026-10-25` (`ACT-013` / Issue `#464`)
- **Observed Symptom**: GitHub Release `v2.9.0` workflow failed in CI during pre-commit checks (`test_audit_benchmark_documents_inventory`), leaving the release with 0 attached artifacts and formatted notes with ASCII bell characters (`\a`). Moreover, in `pypi-publish.yml`, passing empty `password:` to `pypa/gh-action-pypi-publish` in OIDC mode shadowed native OIDC minting.
- **Root Cause Analysis**: `v2.9.0` tag was cut at commit `e3ebf9c` prior to PR `#461` and PR `#463` fixes. Additionally, `pypa/gh-action-pypi-publish` treats the presence of `password:` as a signal to use token authentication rather than OIDC exchange.
- **Applied Change / Fix**: Bumped version to `v2.9.1`, removed conflicting `password:` argument in the OIDC publish step, expanded `tests/test_pypi_packaging.py` to verify wheel structure and entrypoints, and released `v2.9.1` with full distribution assets attached.
- **Result & Non-Regression Test**: 202/202 unit tests pass; 8/8 pre-commit checks pass; clean wheel and sdist builds verified.


---

## 2. Technical Dead-Ends & Abandoned Leads (`IMP`)

### IMP-001 — Third-Party Python Dependencies (`requests`, `jinja2`, `pyyaml`, `paramiko`)
- **Why It Is a Dead-End**: Air-gapped production database servers prohibit installing external `pip` packages on audited hosts.
- **Adopted Decision**: Enforce **100% Python Standard Library (`PSL ONLY`)**, verified by AST checks in `scripts/pre_commit_checks.py`.

### IMP-002 — External CDN JavaScript (`Chart.js`) for HTML Compliance Charts
- **Why It Is a Dead-End**: Offline security workstations block external CDNs, leaving blank charts.
- **Adopted Decision**: Generate **100% Pure Inline SVG Donut and Category Bar Charts** directly in Python PSL.
- **Linked Action / Harmonization**: Purged legacy Chart.js guidelines from `04_best_practices.md` and codified 100% offline inline SVG specifications across `documentation/specifications/` (`ACT-081` / Issue `#622`).


### IMP-003 — Destructive `2>/dev/null` Error Masking in CIS Rule Checks
- **Why It Is a Dead-End**: Masks root causes (`Permission denied`, `command not found`), conflating tooling errors with security outcomes.
- **Adopted Decision**: Preserve `stderr` diagnostics and classify failures via `CommandFailureClassifier` (`audit_diagnostics.py`).

### IMP-004 — Monolithic Pull Requests Exceeding 15,000 Diff Characters
- **Why It Is a Dead-End**: Automated review gates (Sourcery AI) and human reviewers reject oversized PRs (`> 15,000` diff chars).
- **Adopted Decision**: Enforce `< 15,000` diff characters per PR (`git diff main...HEAD | wc -c`) via atomic PR splitting.

### IMP-005 — Retention of One-Off Migration and Hotfix Scripts in Production Tooling (Finding 12)
- **Observed Finding / Debt**: Finding 12 of the Ponytail Audit identified 65 historical one-off migration and hotfix scripts (~289 KB) accumulated in `scripts/`.
- **Why It Is a Dead-End**:
  1. *CI Lint Bloat*: Compiling 65 dead files during pre-commit checks adds unnecessary overhead.
  2. *Maintenance Confusion*: Unclear distinction between 15 active production tools and historical artifacts.
  3. *Bitrot Hazard*: Outdated schemas in one-off scripts risk corrupting current rules if accidentally re-run.
  4. *Diff Limit Hazard*: Pure deletion (`git rm`) produces ~305,000 diff chars; single files like `build_full_roadmap_phases.py` (20,805 bytes) exceed the 15,000-char PR diff limit (`IMP-004`).
- **Adopted Decision & Archiving Standard**:
  1. **Decommissioning via Archiving**: Relocated all 65 obsolete scripts to `archive/scripts/` via `git mv`, leveraging Git rename detection to keep PR diffs under 15,000 chars.
  2. **Preservation of 15 Essential Tools**: Whitelisted active tooling in `scripts/`: `bundle_audit_cis.py`, `pre_commit_checks.py`, `pre-commit.sh`, `download_cis_benchmarks.py`, `verify_benchmarks_and_reports.py`, `clean_ssh_warnings_from_reports.py`, `run_e2e_tests.py`, `analyze_e2e_reports.py`, `mkdocs_hooks.py`, `build_versioned_docs.py`, and the 5 container entrypoints `start_*.sh`.
  3. **Automated Inventory Governance Test**: Enforced in `tests/test_script_inventory_and_governance.py` that only the 15 essential tools exist in `scripts/` and compile cleanly.

### IMP-006 — OpenSSH `ControlMaster` Connection Multiplexing for Remote Audits (Finding 14)
- **Observed Finding / Proposed Optimization**: Finding 14 of the Ponytail Audit highlighted the connection overhead of establishing separate SSH connections for each of the 70+ (or up to 180+) individual CIS control checks per audit target, proposing OpenSSH connection multiplexing (`ControlMaster auto`, `ControlPath /tmp/ssh_mux_%h_%p_%r`, `ControlPersist 10m`) to reuse a single persistent TCP connection.
- **Why It Is a Dead-End**:
  1. *Cross-Platform Windows Host Incompatibility*: The test harness and orchestrator run interchangeably on Linux and Windows. On Windows hosts, OpenSSH (`ssh.exe`) lacks stable Unix Domain Socket (`AF_UNIX`) emulation for `ControlPath`, named pipes cannot be bound as control sockets transparently, and user path lengths (`%TEMP%`, `AppData`) frequently exceed the 108-character POSIX `sockaddr_un.sun_path` buffer limit, causing immediate crashes (`unix_listener: path ... too long for Unix domain socket`). Furthermore, Windows NTFS permissions cannot satisfy OpenSSH's strict 0600 file ownership verification.
  2. *Orphaned Control Sockets and Unrecoverable Hangs*: If a remote target host, container, or network link bounces or freezes mid-audit, the local control socket file remains orphaned on disk. Subsequent child `ssh` commands connect to the stale socket and hang indefinitely waiting for an unresponsive master process, or crash with `mux_client_hello_exchange: write packet: Broken pipe`. Recovering requires external process reaping and socket unlinking (`ssh -O stop` / `rm -f`), which is brittle and prone to deadlock in automated headless CI/CD runs.
  3. *Concurrency & Head-of-Line Blocking*: When `audit_orchestrator.py` executes concurrent checks across multiple worker threads (`parallel_workers > 1`), multiplexing all concurrent streams over a single TCP connection and single-threaded SSH crypto process causes Head-of-Line (HOL) blocking whenever a heavy command (such as a recursive filesystem scan or database dump) executes. Additionally, simultaneous initial connections trigger socket binding race conditions (`bind(): Address already in use`).
  4. *PSL-Only Architectural Mandate*: Rule 1 and `IMP-001` strictly forbid external SSH libraries with native in-process multiplexing (such as `paramiko` or `asyncssh`). Implementing OpenSSH master daemon lifecycle management, signal trapping, cross-platform socket cleanup, and zombie process reaping in pure Python Standard Library introduces hundreds of lines of fragile scaffolding that violates the repository's KISS and YAGNI architectural standards.
- **Adopted Decision & Hardened Alternative**:
  1. **Deliberate Rejection of `ControlMaster`**: Maintain completely stateless, independent, decoupled SSH invocations per command to guarantee total cross-platform isolation and zero-hang guarantees.
  2. **Connection Resiliency Hardening**: Standardize connection parameters across `SSHExecutor` and `RemoteSSHContainerExecutor` in `execution_drivers.py` with:
     - `ConnectTimeout=10`: Allows reliable connection establishment on high-latency WAN/VPN/cloud links while failing fast (10s) when hosts are down.
     - `BatchMode=yes`: Strictly suppresses password/passphrase/hostkey prompts on `stdin`, preventing hanging interactive prompts.
     - `ServerAliveInterval=15` and `ServerAliveCountMax=3`: Sends encrypted keepalive packets every 15s, keeping stateful NAT/firewalls open during long checks and terminating dead sessions within 45s instead of standard 2-hour OS TCP timeouts.
     - `StrictHostKeyChecking=no` and `UserKnownHostsFile=/dev/null`: Eliminates host key collision errors across ephemeral containers and avoids polluting `~/.ssh/known_hosts`.
     - `TCPKeepAlive=yes`: Ensures OS-level TCP socket heartbeat.
  3. **Non-Regression Verification**: Assert in `tests/test_execution_drivers.py` that hardened timeout and keepalive flags are systematically constructed in SSH command arguments and that no `ControlMaster` options are present.

### IMP-007 — Modifying `.github/workflows/*.yml` Over HTTPS Without `workflow` OAuth Scope
- **Why It Is a Dead-End**: GitHub rejects pushes touching `.github/workflows/*.yml` when the HTTPS OAuth token lacks `workflow` scope.
- **Adopted Decision**: Enforce strict French MkDocs validation, dual `<ver>/` + `<ver>/fr/` site builds, and executable tutorial/how-to checks directly inside `scripts/build_versioned_docs.py` and `tests/` (which `docs-ci.yml`, `docs-publish.yml`, and `unit-tests.yml` already run).

---

## 3. Current Approximations & Simplifying Assumptions (`APP`)

### APP-001 — Simulated Docker Command Execution in Fast Unit Tests
- **Target Files**: `tests/test_zero_command_errors_and_automation.py`, `tests/test_e2e_docker_audits.py`, `live_e2e_verifier.py`, and `tests/test_live_multi_db_docker_e2e.py`
- **Nature & Justification**: Fast `unittest` runs simulate container command responses using deterministic mocks when live database containers are not running, keeping CI fast (`< 5s`).
- **Removal Condition**: Run `CIS_LIVE_DOCKER_E2E=1 python3 -m unittest tests/test_live_multi_db_docker_e2e.py` or `python3 live_e2e_verifier.py --target <target>` against live `jmrenouard/multi-db-docker-env` containers (`ACT-133`, Issue `#743`).

### APP-002 — Regex Heuristic Matching in `CommandFailureClassifier`
- **Target File**: `audit_diagnostics.py` (`CommandFailureClassifier.classify`)
- **Nature & Justification**: Classifies failures (`MISSING_BINARY`, `PERMISSION_DENIED`, `AUTH_FAILURE`, `CONNECTION_ERROR`, `TIMEOUT`, `SYNTAX_ERROR`) using priority-ordered regexes in `< 0.1 ms` with zero external dependencies.
- **Removal Condition**: Extend pattern catalogs when new localized OS/DB CLI messages appear.

### APP-003 — Local SHA-256 Benchmark Integrity Manifest Validation
- **Target Files**: `conf/cis_manifest.json` & `scripts/download_cis_benchmarks.py`
- **Nature & Justification**: Benchmark specifications mapped in `conf/cis_manifest.json` with SHA-256 digests. Verification runs in `< 0.1s` PSL-only.
- **Removal Condition**: Streaming remote sync and CLI integrated in Part 2 (Issue `#468`).

### APP-004 — Dynamic Rule Category Discovery & Safe Key Access in Database Audit Engines (Finding 10)
- **Target Files**: All 15 database audit engines (`audit_cis_mariadb_106.py`, `audit_cis_mariadb_1011.py`, `audit_cis_mysql_80.py`, `audit_cis_mysql_community_84.py`, `audit_cis_mysql_community_97.py`, `audit_cis_mysql_enterprise_84.py`, `audit_cis_mysql_enterprise_97.py`, `audit_cis_postgresql_16.py`, `audit_cis_postgresql_17.py`, `audit_cis_postgresql_18.py`, `audit_cis_mongodb_7.py`, `audit_cis_mongodb_8.py`, `audit_cis_cassandra_40.py`, `audit_cis_cassandra_41.py`, `audit_cis_cassandra_50.py`).
- **Nature & Justification**: All 15 database engines dynamically discover categories from `results` (supporting dict/list, arbitrary order, and filtered subsets) without hardcoded rule dependencies. In M3 Iter2, MariaDB 10.6/10.11 engines were hardened with defensive key access (`check.get()`), non-dict item guards, untyped fallback detection (`check.get("scored") is True` or automated status), and case-insensitive status evaluation.
- **Removal Condition**: Permanent architectural standard across all audit engines and report exporters.

### APP-005 — Historical Tag Asset Overlay and Apache `.htaccess` Version Routing
- **Target Files**: `scripts/build_versioned_docs.py` & `scripts/mkdocs_hooks.py`
- **Nature & Justification**: Pre-Diataxis tags (`v2.9.0`..`v2.10.0`) overlay current `mkdocs.yml`, hooks, CSS/JS, and fallback assets while `QUADRANT_HISTORICAL_FALLBACKS` remaps missing quadrant paths and `.htaccess` serves `versions.json` (`mike` UI) on IONOS Apache.
- **Removal Condition**: Retire historical tag fallbacks once active release tags include native Diataxis `docs/0*-*/` trees.

### APP-006 — Dual-Build French Sub-Site (`<ver>/fr/`) Overlay & `README_fr.md` Fallback
- **Target Files**: `mkdocs.fr.yml`, `scripts/build_versioned_docs.py` & `scripts/mkdocs_hooks.py`
- **Nature & Justification**: Builds each version into `<ver>/` (EN) and `<ver>/fr/` (FR) using `mkdocs.fr.yml` overlay and falls back to `README_fr.md` as virtual `index.md` on historical tags without `docs/fr/index.md`.
- **Removal Condition**: Drop `README_fr.md` virtual index fallback once active release tags include native `docs/fr/` Diataxis subtrees.

---

## 4. Unimplemented Ideas & Future Roadmap (`IDEA`)

### IDEA-001 — CIS GitHub Benchmark v1.2.0 Automated Audit Engine (`audit_cis_github.py`)
- **Priority / Target**: `High` · `audit_cis_github.py` & `rules/github_120.json`
- **Description**: Use `CIS_DATA/CIS_GitHub_Benchmark_v1.2.0_PDF.md` to build a 100% PSL audit engine auditing GitHub repository security settings via `gh api`.

### IDEA-002 — CIS Apache Cassandra 3.11 Legacy Archive Target Support
- **Priority / Target**: `Low` · `audit_cis_cassandra_311.py` & `rules/cassandra_311.json`
- **Description**: Optional legacy audit target based on `CIS_DATA/CIS_APACHE_CASSANDRA_3.11_Benchmark_v1.1.0_ARCHIVE.md`.

### IDEA-003 — SARIF v2.1.0 Exporter for GitHub Code Scanning (`--format sarif`)
- **Priority / Target**: `Completed ✅` · `sarif_exporter.py`, `cis_core_engine.py`, `audit_cis.py`, `audit_cis_*.py`, `.github/workflows/sarif-code-scanning.yml`
- **Description**: Native PSL `--format sarif` exporter, validator, all 18 engines, release tarball sync, and GitHub Code Scanning upload workflow (`ACT-122..128`, `#721/#723/#725/#727/#729/#731/#733`).

### IDEA-004 — PyPI Distribution Pipeline with Trusted Publishing or API Token
- **Priority / Target**: `Completed ✅` · `pyproject.toml`, `.github/workflows/pypi-publish.yml`, and `release.yml`
- **Description**: Standard `pyproject.toml` packaging with console entrypoints (`audit-cis`, `audit_cis`) and automated GitHub Actions PyPI publishing workflow triggered on stable release creation (implemented in v2.9.0, ACT-009, ACT-010).

### IDEA-005 — Automated GitHub Actions Issue Closure with PR Merge Summary Comment
- **Priority / Target**: `Medium` · `.github/workflows/ci.yml` & `.agents/rules/`
- **Description**: Enforcement of the rule requiring every task to be tracked by an issue closed with an explicit summary comment upon PR merge.

### IDEA-006 — Shared Core Engine Architecture & Phased Adoption Roadmap (Finding 9)
- **Priority / Target**: `Completed Baseline ✅` · `cis_core_engine.py` & All 18 Standalone Engines (`audit_cis_*.py`)
- **Description**: Pure PSL shared core engine `cis_core_engine.py` with `BaseAuditEngine`, `AuditScoresTuple` (dual-unpacking), dynamic scoring, inline SVG charting, condition evaluation, execution drivers, and 6-phase roadmap (implemented in ACT-079).

### IDEA-007 — Canonical Target Catalog & CLI Argument Forwarding Matrix Test Coverage (Finding 13)
- **Priority / Target**: `Completed ✅` · `tests/test_target_catalog_and_cli_matrix.py`, `audit_cis.py`, & `audit_orchestrator.py`
- **Description**: Exhaustive matrix test suite validating canonical target resolution across all 18 targets (`CANONICAL_TARGETS` vs `TARGET_MAP`), rule specification presence in `rules/`, interface contracts (`perform_checks`, `calculate_scores`, `build_inline_svg_category_chart`, `build_inline_svg_donut_chart`, `export_results`), CLI parsing, and argument forwarding without secret leakage (implemented in ACT-078).

### IDEA-008 — Milestone 6 Official Project Release Automation & Distribution Packaging
- **Priority / Target**: `Completed ✅` · Repository Root (`VERSION`, `ROADMAP.md`, `POTENTIAL_ISSUES.md`, `docs/RELEASE_NOTES_v2.10.0.md`) & GitHub Release
- **Description**: Milestone 6 final release packaging and automation for `v2.10.0`: bump repository version to `v2.10.0`, synchronize `ROADMAP.md` and `POTENTIAL_ISSUES.md`, formulate comprehensive English release notes covering all 12 Ponytail remediations, offline inline SVG engine consolidation, process credential isolation, and publish official GitHub Release via `gh release create`.

### IDEA-009 — Automated PyPI Distribution Packaging & Release Publication Pipeline
- **Priority / Target**: `Completed ✅` · `pyproject.toml`, `.github/workflows/pypi-publish.yml`, `audit_cis.py`, `docs/PUBLISHING.md`
- **Description**: Robust PyPA packaging and GitHub Actions workflow: packaging `rules/*.json` and `templates/*.html` as data packages in wheels, PSL version fallback via `importlib.metadata`, publication triggered on `release: types: [published]` and `workflow_dispatch` (with `pypi` / `testpypi` choice matching `MicroLLM`), preflight `twine check --strict`, and documentation in `docs/PUBLISHING.md` (ACT-117, ACT-119, Issues `#706`, `#714`).

### IDEA-010 — Automated Multi-Platform Docker Hub Container Packaging & Release Pipeline (`jmrenouard/cis-benchmarks-tools`)
- **Priority / Target**: `Completed ✅` · `Dockerfile`, `.dockerignore`, `.github/workflows/docker-publish.yml`, `docs/PUBLISHING.md`
- **Description**: Zero-dependency container packaging: official multi-platform container (`linux/amd64`, `linux/arm64`) on Docker Hub at `jmrenouard/cis-benchmarks-tools`, non-root execution (`cisuser:cisgroup`), secret fallbacks (`DOCKERHUB_USERNAME || DOCKER_USER_LOGIN`, `DOCKERHUB_TOKEN || DOCKER_USER_PASSWORD` matching `MySQLTuner-perl` & `MicroLLM`), OCI/release-notes labels, and publication on `release: types: [published]` and `workflow_dispatch` (ACT-118, ACT-119, Issues `#708`, `#714`).

### IDEA-011 — PSL Deterministic Dry-Run Remediation Generator (`remediation_generator.py`)
- **Priority / Target**: `Completed ✅` · `remediation_generator.py`, `audit_cis.py`, `audit_orchestrator.py`
- **Description**: Read-only dry-run diff/SQL/Shell/Ansible/JSON remediation generator covering all 6 target families (MariaDB, MySQL, PostgreSQL, MongoDB, Cassandra, RHEL) with unified CLI, orchestrator hook, and release/PyPI/Docker packaging (`ACT-129`, `ACT-130`, `ACT-132`, Issues `#735`, `#737`, `#741`).

### IDEA-012 — Read-Only CLI JSON/SARIF MCP Contract for `api_executor`
- **Priority / Target**: `Completed ✅` · `docs/MCP_API_EXECUTOR_CONTRACT.md`, `conf/mcp_api_executor_presets.json`, `tests/test_mcp_contract.py`
- **Description**: Formal `cis.mcp.contract.v1` contract and declarative read-only preset catalog (`cis_list_targets`, `cis_audit_json`, `cis_audit_sarif`, `cis_remediate_dry_run`) with automated CLI flag and 18-target parity validation (`ACT-131`, Issue `#739`).

### IDEA-013 — Bilingual Hands-On Tutorial & Operational Runbook Expansion
- **Priority / Target**: `Completed ✅` · `docs/01-tutorials/`, `docs/02-how-to-guides/`, `docs/fr/`, `mkdocs.yml`, `mkdocs.fr.yml`
- **Description**: Expand English and French sandbox tutorials and strict operational runbooks in atomic `< 15,000`-char PRs; landed all 6 core batches: EN tutorials (`#825`), FR tutorials (`#827`), EN deploy/ops (`#829`), EN incident/sec (`#831`), FR deploy/ops (`#833`), and FR incident/sec (`ACT-175`, `#835`).

### IDEA-014 — Native 100% PSL Read-Only JSON-RPC 2.0 MCP Stdio Server (`mcp_server.py`)
- **Priority / Target**: `Completed ✅` · `mcp_server.py`, `pyproject.toml`, `tests/test_mcp_server.py`, `docs/`
- **Description**: Native PSL read-only MCP stdio server (`cis-mcp-server`) split across atomic PRs (`IMP-004`): Part 1 core JSON-RPC 2.0 loop/resources/CLI (`#837`), Part 2 audit/SARIF/remediation tools and security boundary (`#839`), EN MCP docs (`#841`), and FR MCP docs (`ACT-179`, `#843`).

### IDEA-015 — Per-Technology Cross-Agent CIS Skills & Installer CLI (`.agents/skills/`)
- **Priority / Target**: `Completed ✅` · `.agents/skills/`, `scripts/install_agent_skills.py`, `tests/test_agent_skills.py`, `docs/`
- **Description**: Cross-agent CIS skills (Claude Code, Gemini CLI, Antigravity), PSL installer/verifier CLI, and bilingual docs delivered in 5 atomic `< 15,000`-char PRs (`IMP-004`): SQL (`#845`), NoSQL/OS (`#847`), PSL installer CLI (`#849`), EN docs (`#851`), and FR docs (`ACT-184`, `#853`).

### IDEA-016 — Bilingual Portal Homepage & Root README Exposure for MCP Server and Agent Skills
- **Priority / Target**: `Completed ✅` · `docs/index.md`, `docs/fr/index.md`, `README.md`, `README_fr.md`
- **Description**: Surface all 6 EN/FR tutorials, 10 EN/FR how-to guides, the native PSL MCP server, and the 6 cross-agent CIS skills directly on the English and French portal homepages and root READMEs (`ACT-185`, `#855`).

### IDEA-017 — Official `v2.11.0` Release Packaging & Portal Publication (MCP Server, 6 Agent Skills & EN/FR Docs)
- **Priority / Target**: `Completed ✅` · `VERSION`, `audit_cis.py`, `docs/RELEASE_NOTES_v2.11.0.md`, `.github/workflows/release.yml`, `ROADMAP.md`, `mkdocs.yml`, `docs/index.md`
- **Description**: Synchronize `v2.11.0` version metadata, release notes, release tarball packaging (including `mcp_server.py`, `conf/mcp_api_executor_presets.json`, `scripts/install_agent_skills.py`, and `.agents/skills/`), dynamic CLI version tests, and live portal publication (`ACT-188`, `#861`).




