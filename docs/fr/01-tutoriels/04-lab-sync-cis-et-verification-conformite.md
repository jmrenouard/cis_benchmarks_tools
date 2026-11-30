# Tutoriel 4 : Lab sync CIS et vérification de conformité

Ce tutoriel vérifie les spécifications CIS, simule une synchronisation à blanc
et présente les cinq états de conformité. Vous générez ensuite des plans
`ansible` et `shell` hors ligne dans `/tmp/cis-sync-fr`.

```mermaid
flowchart LR
    A["--verify-cis"] --> B["--sync-cis --dry-run"]
    B --> C["5 états CIS"]
    C --> D["Plans ansible et shell"]
```

## Prérequis isolés

- Python `3.10` ou supérieur (`python3 audit_cis.py --version`).
- Dépôt `cis_benchmarks_tools` avec `conf/cis_manifest.json` et `CIS_DATA/`.
- Avoir suivi le
  [Tutoriel 3 — Lab multi-moteurs](03-lab-multi-moteurs-et-auto-detection.md)
  ou disposer du dépôt local.

## Étape 1 — Vérifier les spécifications (`--verify-cis`)

Créez `/tmp/cis-sync-fr` puis vérifiez les empreintes SHA-256 des fichiers
Markdown locaux :

```bash
rm -rf /tmp/cis-sync-fr && mkdir -p /tmp/cis-sync-fr
python3 audit_cis.py --verify-cis --cis-types md
python3 audit_cis.py --verify-cis -t postgresql16 --cis-types md
```

Résultat attendu : la première commande affiche
`Total: 22 | Verified: 22 | Missing: 0 | Corrupted: 0`. La seconde confirme
`[postgresql16] CIS_PostgreSQL_16_Benchmark_v1.1.0.md -> VERIFIED`.

## Étape 2 — Simuler la synchronisation (`--sync-cis --dry-run`)

Prévisualisez la synchronisation sans téléchargement ni écriture disque :

```bash
python3 audit_cis.py --sync-cis --dry-run --cis-types md
python3 audit_cis.py --sync-cis --dry-run -t postgresql16 --cis-types all
```

Résultat attendu : `--cis-types md` affiche `UP_TO_DATE`. `--cis-types all`
affiche `UP_TO_DATE` pour le Markdown et `DRY_RUN` pour le PDF, avec
`Downloaded: 0 | Failed: 0`.

## Étape 3 — Comprendre les cinq états de conformité

Chaque vérification CIS reçoit exactement un des cinq états normalisés :

| État | Signification | Inclus en dry-run |
| :--- | :--- | :--- |
| `Pass` | Exigence conforme au référentiel CIS | Non |
| `Fail` | Écart détecté sur un test automatisé | Oui (modèle) |
| `Error` | Échec d'exécution ou d'accès à corriger | Non |
| `Manual` | Examen humain requis | Oui (guide) |
| `Not Applicable` | Hors périmètre pour cette cible | Non |

Créez un rapport JSON isolé qui inclut ces cinq états pour `postgresql16` :

```bash
cat <<'EOF' > /tmp/cis-sync-fr/pg16_states.json
{
  "target": "postgresql16",
  "overall_score": 50.0,
  "results": [
    {"id": "3.1.2", "name": "Ensure log_destination is set", "status": "FAIL", "type": "Automated"},
    {"id": "3.1.20", "name": "Ensure log_connections is enabled", "status": "PASS", "type": "Automated"},
    {"id": "3.1.21", "name": "Ensure log_disconnections is enabled", "status": "ERROR", "type": "Automated", "output": "AUTH_FAILURE"},
    {"id": "1.1", "name": "Ensure authorized repositories", "status": "MANUAL", "type": "Manual", "remediation": "Verify package repositories."},
    {"id": "5.1", "name": "Ensure replication privileges", "status": "NOT APPLICABLE", "type": "Automated"}
  ]
}
EOF
```

## Étape 4 — Générer les plans `ansible` et `shell` hors ligne

Produisez un playbook Ansible en mode vérification et un script shell depuis le
rapport sauvegardé :

```bash
python3 audit_cis.py --remediate-dry-run \
  --from-report /tmp/cis-sync-fr/pg16_states.json \
  --remediation-format ansible \
  --remediation-output /tmp/cis-sync-fr/remediation.yml
python3 audit_cis.py --remediate-dry-run \
  --from-report /tmp/cis-sync-fr/pg16_states.json \
  --remediation-format shell \
  --remediation-output /tmp/cis-sync-fr/remediation.sh
```

Résultat attendu : `remediation.yml` fixe `check_mode: true` et
`changed_when: false`, et `remediation.sh` écrit un script `bash` strict. Seuls
`Fail` (`3.1.2`) et `Manual` (`1.1`) figurent dans les deux plans sans modifier
le système.

## Nettoyage

Supprimez le répertoire temporaire de ce laboratoire :

```bash
rm -rf /tmp/cis-sync-fr
```

## Aller plus loin

- Consultez
  [Intégration SARIF et CI/CD](../02-guides-pratiques/exploitation/integrer-sarif-et-remediation-ci.md)
  et les [Guides pratiques](../02-guides-pratiques/index.md).
- Ouvrez la [Référence](../03-reference/index.md), les
  [Explications](../04-explications/index.md) et l'[Accueil FR](../index.md).
