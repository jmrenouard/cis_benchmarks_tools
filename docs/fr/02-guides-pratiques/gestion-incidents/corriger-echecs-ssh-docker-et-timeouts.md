# Corriger les échecs SSH, Docker et délais d'attente

Ce guide résout les pannes SSH, les conteneurs Docker arrêtés, les clients
absents et les expirations de commande.

## Prérequis

- Gardez la sortie CLI ou le rapport JSON de l'audit en échec.
- Ouvrez la [Référence FR](../../03-reference/index.md) et les
  [Explications FR](../../04-explications/index.md).

## Procédure

1. Vérifiez la liaison SSH avec le port cible et la clé privée.

```bash
ssh -o BatchMode=yes -o ConnectTimeout=10 -p 2222 -i ~/.ssh/id_ed25519 admin@db-host "hostname"
```

2. Si SSH rejette la clé, appliquez `chmod 600 ~/.ssh/id_ed25519`.

3. Si le journal affiche `rc == 126` (`PERMISSION_DENIED`), testez `sudo -n`
   sur l'hôte distant.

```bash
ssh -o BatchMode=yes -p 2222 -i ~/.ssh/id_ed25519 admin@db-host "sudo -n true"
```

4. **ATTENTION :** Limitez `sudo -n` aux seules commandes de lecture requises.
   Un accès `sudo` complet expose l'hôte distant aux modifications non voulues.

5. Exécutez l'audit SSH avec `--ssh-port`, `-i` et `--sudo`.

```bash
python3 audit_cis.py -t rhel9 -m ssh -r admin@db-host --ssh-port 2222 -i ~/.ssh/id_ed25519 --sudo -l fr -f json -o reports/rhel9.json
```

6. Si un audit Docker (`-c`) échoue, vérifiez l'état du conteneur cible.

```bash
docker ps -a --filter "name=mariadb-prod"
docker inspect --format "{{.State.Running}}" mariadb-prod
```

7. Si le conteneur est arrêté, démarrez-le avec `docker start mariadb-prod` ou
   changez le nom passé à `-c`.

8. Si le socket Docker refuse l'accès, vérifiez le groupe `docker` avec
   `id -nG`.

9. Exécutez l'audit sur le conteneur actif en local ou par SSH.

```bash
python3 audit_cis.py -t mariadb106 -c mariadb-prod -l fr -f json -o reports/m106_dkr.json
python3 audit_cis.py -t postgresql16 -m ssh -r admin@db-host --ssh-port 2222 -i ~/.ssh/id_ed25519 -c pg-prod -l fr -f json -o reports/pg16_dkr.json
```

10. Si le classifieur affiche `MISSING_BINARY` (`rc == 127`), vérifiez les
    clients base dans `$PATH` ou dans le conteneur.

```bash
command -v mariadb mysql psql mongosh cqlsh
docker exec mariadb-prod which mariadb
```

11. Installez le client absent (`mariadb`, `psql`, `mongosh` ou `cqlsh`) ou
    ajoutez son répertoire à `$PATH`.

12. **ATTENTION :** Gardez le flux `stderr` visible pendant toute analyse.
    Le masquage cache les codes `127`, `126` et `-1` retournés par le pilote.

13. Si le classifieur affiche `TIMEOUT` (`rc == -1`), vérifiez la charge CPU de
    l'hôte distant.

```bash
ssh -o BatchMode=yes -o ConnectTimeout=10 -p 2222 -i ~/.ssh/id_ed25519 admin@db-host "uptime"
```

14. Ciblez un seul moteur avec `-t` au lieu de `-a` pendant un pic de charge.

**NOTE :** Le pilote SSH fixe `ConnectTimeout=10` et coupe les commandes
bloquées sans figer le contrôleur.

## Vérification

1. Confirmez que chaque commande `audit_cis.py` retourne le code `0`.
2. Confirmez l'absence de `TIMEOUT`, `MISSING_BINARY` et `PERMISSION_DENIED`
   dans le rapport JSON.
3. Confirmez que `docker inspect` affiche `true` pour chaque conteneur audité.

## Retour arrière

1. Supprimez les rapports de test locaux dans `reports/`.

```bash
rm -f reports/rhel9.json reports/m106_dkr.json reports/pg16_dkr.json
```

2. Si vous avez démarré un conteneur hors production, arrêtez-le avec
   `docker stop mariadb-prod`.
3. Restaurez le fichier `sudoers` ou le profil `$PATH` modifié pour le test.

---

Références :

- [Guides pratiques](../index.md) · [Référence FR](../../03-reference/index.md)
- [Explications FR](../../04-explications/index.md)
- [Triage des erreurs](trier-erreurs-audit-et-authentification.md)
- [Audits SSH et Docker](../deploiement/executer-audits-ssh-et-docker-distants.md)
