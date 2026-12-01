# Guides pratiques (FR)

Guides orientés objectif avec structure opérationnelle constante : prérequis,
procédure, vérification et retour arrière.

- **[Audits SSH et Docker distants](deploiement/executer-audits-ssh-et-docker-distants.md)** — Exécuter `audit_cis.py`
  par SSH et conteneurs Docker.
- **[Audits PostgreSQL, MongoDB, Cassandra et RHEL](deploiement/auditer-postgresql-mongodb-cassandra-et-rhel.md)** — Auditer
  PostgreSQL, MongoDB, Cassandra et RHEL.
- **[Intégration SARIF et CI/CD](exploitation/integrer-sarif-et-remediation-ci.md)** — Produire des exports SARIF
  v2.1.0 et plans `--remediate-dry-run`.
- **[Audits de parc et synchronisation CIS](exploitation/automatiser-audits-parc-et-sync-cis.md)** — Automatiser
  `--auto-detect`, `--all`, `--verify-cis` et `--sync-cis`.
- **[Déploiement et connexion du serveur MCP](exploitation/deployer-et-connecter-serveur-mcp.md)** —
  Connecter `mcp_server.py` en lecture seule avec `CIS_DB_PASSWORD`.
- **[Installation des skills agents](exploitation/installer-et-utiliser-skills-agents.md)** —
  Installer, vérifier et retirer les 6 skills IA.
- **[Triage des erreurs et authentification](gestion-incidents/trier-erreurs-audit-et-authentification.md)** — Examiner
  `TIMEOUT`, `AUTH_FAILURE` et `PERMISSION_DENIED`.
- **[Échecs SSH, Docker et délais d'attente](gestion-incidents/corriger-echecs-ssh-docker-et-timeouts.md)** — Corriger
  `--ssh-port`, `-i`, `--sudo`, `-c` et clients absents.
- **[Protection des identifiants et presets MCP](securite/proteger-identifiants-et-presets-mcp.md)** — Protéger
  `CIS_DB_PASSWORD` et appliquer `SecretSanitizer`.
- **[Remédiation dry-run et moindre privilège](securite/securiser-remediation-dry-run-et-roles-moindre-privilege.md)** —
  Créer un rôle en lecture seule et valider les plans dry-run.

Navigation :

- [Accueil FR](../index.md) · [Tutoriels](../01-tutoriels/index.md)
- [Référence](../03-reference/index.md) ·
  [Explications](../04-explications/index.md)
