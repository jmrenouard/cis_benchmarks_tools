# Tutoriels (FR)

Ces parcours pas à pas vous guident dans un environnement isolé pour
découvrir les audits CIS Benchmarks sans modifier votre système hôte.

- **[Premier audit local et Docker](01-premier-audit-local-et-docker.md)** —
  Valider la CLI PSL, exécuter un premier audit Docker MariaDB 10.6 et
  inspecter les rapports HTML/JSON.
- **[Lab SARIF et remédiation dry-run](02-lab-sarif-et-remediation.md)** —
  Générer des exports SARIF v2.1.0 et des plans `--remediate-dry-run`
  (`diff`, `sql`, `ansible`, `json`).
- **[Lab multi-moteurs et auto-détection](03-lab-multi-moteurs-et-auto-detection.md)** —
  Tester `--auto-detect`, auditer cinq cibles (`postgresql16`,
  `mysql-community84`, `mongodb8`, `cassandra50`, `rhel9`) en `fr`/`en` et cinq
  formats.
- **[Lab sync CIS et vérification de conformité](04-lab-sync-cis-et-verification-conformite.md)** —
  Vérifier `--verify-cis` et `--sync-cis --dry-run`, lire les cinq états et
  générer des plans `ansible` et `shell`.
- **[Lab serveur MCP et agents IA](05-lab-serveur-mcp-et-agents-ia.md)** —
  Valider le serveur JSON-RPC 2.0 `mcp_server.py`, ses 5 outils en lecture
  seule et l'empreinte SHA-256 dans `/tmp/cis-mcp-lab`.
- **[Lab skills agents](06-lab-skills-agents-claude-et-gemini.md)** —
  Tester les 6 skills Claude Code et Gemini CLI dans `/tmp/cis-skills-lab`.

---

Retour : [Accueil FR](../index.md)
Prochaine étape : [Guides pratiques](../02-guides-pratiques/index.md) ·
[Référence](../03-reference/index.md)
