# Tutoriel 3 : Lab multi-moteurs et auto-détection

Ce tutoriel teste `--auto-detect` puis audite cinq cibles dans
`/tmp/cis-multi-fr`. Vous comparez les rapports en français, en anglais et dans
les cinq formats hors ligne.

```mermaid
flowchart LR
    A["--auto-detect"] --> B["4 conteneurs BDD"]
    B --> C["Audit local rhel9"]
    C --> D["fr/en en 5 formats"]
```

## Prérequis isolés

- Python `3.10` ou supérieur (`python3 audit_cis.py --version`).
- Docker Engine actif sur un poste de laboratoire isolé.
- Dépôt `cis_benchmarks_tools` cloné localement.

## Étape 1 — Préparer le bac à sable multi-moteurs

Créez `/tmp/cis-multi-fr` et démarrez quatre conteneurs éphémères :

```bash
rm -rf /tmp/cis-multi-fr && mkdir -p /tmp/cis-multi-fr
docker run -d --name cis-lab-postgresql16 \
  -e POSTGRES_HOST_AUTH_METHOD=trust postgres:16
docker run -d --name cis-lab-mysql-community84 \
  -e MYSQL_ALLOW_EMPTY_PASSWORD=yes mysql:8.4
docker run -d --name cis-lab-mongodb8 mongo:8.0
docker run -d --name cis-lab-cassandra50 cassandra:5.0
sleep 15
```

Résultat attendu : `docker ps` affiche les quatre conteneurs actifs.

## Étape 2 — Lancer la détection automatique (`--auto-detect`)

Déclenchez l'inspection automatique des conteneurs de bases de données :

```bash
python3 audit_cis.py --auto-detect
```

Résultat attendu : `audit_cis.py` lit `docker ps`, affiche
`Auto-detected targets:` puis audite les moteurs trouvés. Sans conteneur actif,
la CLI affiche la liste des 18 cibles.

## Étape 3 — Auditer cinq moteurs en `fr`/`en` et en cinq formats

Exécutez cinq audits sur PostgreSQL 16, MySQL Community 8.4, MongoDB 8.0,
Cassandra 5.0 et RHEL 9 :

```bash
python3 audit_cis.py -t postgresql16 -c cis-lab-postgresql16 -l fr \
  -f html -o /tmp/cis-multi-fr/pg16-fr.html
python3 audit_cis.py -t mysql-community84 -c cis-lab-mysql-community84 -l en \
  -f json -o /tmp/cis-multi-fr/mysql84-en.json
python3 audit_cis.py -t mongodb8 -c cis-lab-mongodb8 -l fr \
  -f xml -o /tmp/cis-multi-fr/mongo8-fr.xml
python3 audit_cis.py -t cassandra50 -c cis-lab-cassandra50 -l en \
  -f txt -o /tmp/cis-multi-fr/cass50-en.txt
python3 audit_cis.py -t rhel9 --local -l fr \
  -f sarif -o /tmp/cis-multi-fr/rhel9-fr.sarif
```

| Format (`-f`) | Usage principal |
| :--- | :--- |
| `html` | Rapport autonome avec graphiques SVG hors ligne |
| `json` | Résumé structuré pour l'automatisation CI |
| `xml` | Export hiérarchique pour outils tiers |
| `txt` | Lecture terminal et archivage texte |
| `sarif` | Intégration GitHub Code Scanning (v2.1.0) |

Résultat attendu : chaque commande écrit son fichier dans `/tmp/cis-multi-fr`
avec la langue choisie (`-l fr` ou `-l en`).

## Étape 4 — Vérifier les artefacts générés

Listez les cinq rapports créés :

```bash
ls -lh /tmp/cis-multi-fr
```

Résultat attendu : `pg16-fr.html`, `mysql84-en.json`, `mongo8-fr.xml`,
`cass50-en.txt` et `rhel9-fr.sarif` ont une taille non nulle.

## Nettoyage

Supprimez uniquement les ressources de ce laboratoire :

```bash
if command -v docker >/dev/null 2>&1; then
  docker rm -f cis-lab-postgresql16 cis-lab-mysql-community84 \
    cis-lab-mongodb8 cis-lab-cassandra50
fi
rm -rf /tmp/cis-multi-fr
```

## Aller plus loin

- Poursuivez avec le
  [Tutoriel 4 — Sync CIS et vérification](04-lab-sync-cis-et-verification-conformite.md).
- Consultez les
  [Audits SSH et Docker distants](../02-guides-pratiques/deploiement/executer-audits-ssh-et-docker-distants.md)
  et les [Guides pratiques](../02-guides-pratiques/index.md).
- Ouvrez la [Référence](../03-reference/index.md), les
  [Explications](../04-explications/index.md) et l'[Accueil FR](../index.md).
