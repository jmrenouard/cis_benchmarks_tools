# Auditer PostgreSQL, MongoDB, Cassandra et RHEL

Ce guide exécute un audit CIS en lecture seule sur PostgreSQL, MongoDB,
Cassandra et RHEL.

## Prérequis

- Installez Python `3.10` ou une version plus récente sur le poste contrôleur.
- Créez le répertoire `reports/` et vérifiez `psql`, `mongosh` ou `cqlsh`.
- Si vous auditez RHEL par SSH, vérifiez votre clé privée et le droit `sudo`.

## Consignes de sécurité

**ATTENTION :** Appliquez le mode `0600` sur `~/.pgpass` et `cqlshrc`. Des
droits ouverts exposent les secrets aux autres comptes locaux.

**ATTENTION :** Ne passez jamais un mot de passe avec `-p` en ligne de
commande. La table des processus locale affiche les arguments en clair.

## Procédure

1. Listez les 18 cibles disponibles et vérifiez les clés exactes.

```bash
python3 audit_cis.py --list-targets
```

2. Restreignez `~/.pgpass` au mode `0600` avant tout audit PostgreSQL.

```bash
chmod 600 ~/.pgpass
```

3. Exécutez l'audit PostgreSQL `16`, `17` ou `18` avec `--defaults-file`.

```bash
python3 audit_cis.py -t postgresql16 -H db-pg.internal -P 5432 -u cis_audit -D postgres --defaults-file ~/.pgpass -l fr -f json -o reports/pg16.json
python3 audit_cis.py -t postgresql17 -c pg17-prod -l fr -f html -o reports/pg17.html
python3 audit_cis.py -t postgresql18 -m ssh -r admin@pg18-host -i ~/.ssh/id_ed25519 --defaults-file /home/admin/.pgpass -l fr -f json -o reports/pg18.json
```

4. Définissez le mot de passe MongoDB dans `CIS_DB_PASSWORD`.

```bash
export CIS_DB_PASSWORD="votre_secret_temporaire"
```

5. Exécutez l'audit MongoDB `7` ou `8` avec l'option `--auth-db`.

```bash
python3 audit_cis.py -t mongodb7 -H db-mongo.internal -P 27017 -u cis_audit --auth-db admin -l fr -f json -o reports/mongo7.json
python3 audit_cis.py -t mongodb8 -c mongo8-prod --auth-db admin -l fr -f html -o reports/mongo8.html
```

6. Effacez la variable `CIS_DB_PASSWORD` juste après l'audit MongoDB.

```bash
unset CIS_DB_PASSWORD
```

7. Appliquez le mode `0600` sur `~/.cassandra/cqlshrc` avant tout audit
   Cassandra.

```bash
chmod 600 ~/.cassandra/cqlshrc
```

8. Exécutez l'audit Apache Cassandra `4.0`, `4.1` ou `5.0` avec `cqlshrc`.

```bash
python3 audit_cis.py -t cassandra40 -H cass1.internal -P 9042 --defaults-file ~/.cassandra/cqlshrc -l fr -f json -o reports/cass40.json
python3 audit_cis.py -t cassandra41 -c cass41-prod -l fr -f html -o reports/cass41.html
python3 audit_cis.py -t cassandra50 -m ssh -r admin@cass50-host -i ~/.ssh/id_ed25519 --defaults-file /home/admin/.cassandra/cqlshrc -l fr -f json -o reports/cass50.json
```

9. Exécutez l'audit système RHEL `8`, `9` ou `10` avec `--sudo`.

```bash
python3 audit_cis.py -t rhel8 --local --sudo -l fr -f json -o reports/rhel8.json
python3 audit_cis.py -t rhel9 -m ssh -r admin@rhel9-host --ssh-port 22 -i ~/.ssh/id_ed25519 --sudo -l fr -f html -o reports/rhel9.html
python3 audit_cis.py -t rhel10 -m ssh -r admin@rhel10-host -i ~/.ssh/id_ed25519 --sudo -l fr -f json -o reports/rhel10.json
```

**NOTE :** L'option `--sudo` exécute `sudo -n` sans invite interactive.

## Vérification

1. Confirmez que chaque commande `audit_cis.py` retourne le code `0`.
2. Vérifiez que chaque rapport JSON dans `reports/` affiche un score valide.

```bash
python3 -c "import glob, json; [print(p, json.load(open(p)).get('overall_score')) for p in sorted(glob.glob('reports/*.json'))]"
```

3. Vérifiez que `CIS_DB_PASSWORD` reste vide dans la session.

```bash
test -z "${CIS_DB_PASSWORD:-}" && echo "OK"
```

## Retour arrière

1. Si vous annulez la collecte, supprimez les rapports locaux.

```bash
rm -f reports/pg1*.json reports/pg1*.html reports/mongo*.json reports/mongo*.html reports/cass*.json reports/cass*.html reports/rhel*.json reports/rhel*.html
```

2. Si une variable temporaire reste active, exécutez `unset CIS_DB_PASSWORD`.
3. Si un fichier `.pgpass` ou `cqlshrc` temporaire existe, supprimez-le.

---

Références :

- [Guides pratiques](../index.md) · [Référence FR](../../03-reference/index.md)
- [Explications FR](../../04-explications/index.md)
- [Audits SSH et Docker distants](executer-audits-ssh-et-docker-distants.md)
