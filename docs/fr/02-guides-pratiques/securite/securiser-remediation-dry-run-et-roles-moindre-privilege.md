# Sécuriser la remédiation dry-run et les rôles à moindre privilège

Ce guide crée des comptes d'audit en lecture seule, verrouille les fichiers
d'options et vérifie les plans dry-run.

## Prérequis

- Disposez d'un compte administrateur de base pour créer un compte en lecture
  seule.
- Ouvrez la [Référence FR](../../03-reference/index.md) et les
  [Explications FR](../../04-explications/index.md).

## Procédure

1. Créez un compte en lecture seule sur MariaDB ou MySQL pour l'audit.

```sql
CREATE USER 'cis_audit'@'127.0.0.1' IDENTIFIED BY 'secret_temporaire';
GRANT PROCESS, SHOW DATABASES, SELECT ON mysql.* TO 'cis_audit'@'127.0.0.1';
FLUSH PRIVILEGES;
```

2. Créez un rôle en lecture seule sur PostgreSQL avec accès aux catalogues
   système.

```sql
CREATE ROLE cis_audit LOGIN PASSWORD 'secret_temporaire';
GRANT pg_read_all_settings, pg_read_all_stats TO cis_audit;
```

3. Pour MongoDB ou Cassandra, attribuez un rôle de lecture (`clusterMonitor` ou
   `SELECT` sur les tables système).

4. **ATTENTION :** N'ajoutez aucun droit d'écriture (`INSERT`, `UPDATE`,
   `ALTER`, `SUPER`) au compte d'audit. Un compte sur-privilégié augmente
   l'impact en cas de fuite d'identifiant.

5. Écrivez les paramètres de connexion dans `.my.cnf`, `.pgpass` ou `cqlshrc`.

```ini
[client]
user=cis_audit
password=secret_temporaire
host=127.0.0.1
port=3306
```

6. Restreignez les permissions de chaque fichier d'options au propriétaire
   (`600`).

```bash
chmod 600 ~/.my.cnf
chmod 600 ~/.pgpass
chmod 600 ~/.cassandra/cqlshrc
```

7. Exécutez l'audit avec `--defaults-file` sans passer `-p` sur la ligne de
   commande.

```bash
python3 audit_cis.py -t mariadb106 --defaults-file ~/.my.cnf -l fr -f json -o reports/m106.json
python3 audit_cis.py -t postgresql16 --defaults-file ~/.pgpass -u cis_audit -l fr -f json -o reports/pg16.json
python3 audit_cis.py -t cassandra50 --defaults-file ~/.cassandra/cqlshrc -l fr -f json -o reports/cass50.json
```

8. **ATTENTION :** Examinez chaque plan `--remediate-dry-run` avant toute
   approbation de changement. Les corrections avec `requires_restart` exigent
   un redémarrage du moteur et coupent les sessions.

9. Générez les quatre sorties dry-run (`diff`, `sql`, `shell` et `ansible`)
   depuis le rapport JSON.

```bash
python3 audit_cis.py --remediate-dry-run --from-report reports/m106.json --remediation-format diff --remediation-output reports/m106.diff
python3 audit_cis.py --remediate-dry-run --from-report reports/m106.json --remediation-format sql --remediation-output reports/m106.sql
python3 audit_cis.py --remediate-dry-run --from-report reports/m106.json --remediation-format shell --remediation-output reports/m106.sh
python3 audit_cis.py --remediate-dry-run --from-report reports/m106.json --remediation-format ansible --remediation-output reports/m106.yml
```

10. Lisez `reports/m106.diff` et `reports/m106.sql` pour vérifier les fichiers
    visés et les paramètres modifiés.

11. Vérifiez la syntaxe du script `shell` et la présence de `check_mode: true`
    dans le playbook `ansible`.

```bash
bash -n reports/m106.sh
grep -n "check_mode" reports/m106.yml
```

12. Joignez les quatre artefacts et la liste `requires_restart` au dossier de
    changement avant validation.

**NOTE :** Le mode `--remediate-dry-run` écrit uniquement des fichiers locaux
sans modifier le serveur cible.

## Vérification

1. Vérifiez que les permissions des fichiers d'options affichent `600`.

```bash
stat -c "%a %n" ~/.my.cnf ~/.pgpass ~/.cassandra/cqlshrc
```

2. Confirmez qu'une requête `CREATE TABLE` échoue avec le compte `cis_audit`.
3. Confirmez que `m106.diff`, `m106.sql`, `m106.sh` et `m106.yml` sont présents
   et non vides.

## Retour arrière

1. Supprimez les plans dry-run locaux si le changement est refusé.

```bash
rm -f reports/m106.diff reports/m106.sql reports/m106.sh reports/m106.yml
```

2. Supprimez le compte `cis_audit` lorsque la campagne d'évaluation est
   terminée.

```sql
DROP USER IF EXISTS 'cis_audit'@'127.0.0.1';
```

3. Effacez les fichiers `.my.cnf`, `.pgpass` ou `cqlshrc` temporaires puis
   révoquez les secrets utilisés.

---

Références :

- [Guides pratiques](../index.md) · [Référence FR](../../03-reference/index.md)
- [Explications FR](../../04-explications/index.md)
- [Identifiants et presets MCP](proteger-identifiants-et-presets-mcp.md)
- [SARIF et CI/CD](../exploitation/integrer-sarif-et-remediation-ci.md)
