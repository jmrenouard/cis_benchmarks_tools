# Tutoriel 5 : Lab serveur MCP et agents IA

Ce tutoriel teste le serveur MCP natif (`mcp_server.py`) dans le bac à sable
`/tmp/cis-mcp-lab` sans dépendance externe.

```mermaid
flowchart LR
    A["Client MCP"] --> B["mcp_server.py (stdio)"]
    B --> C["5 outils lecture seule"]
    C --> D["JSON, SARIF et SHA-256"]
```

## Prérequis isolés

- Python `3.10` ou supérieur (`python3 --version`).
- Dépôt cloné avec `mcp_server.py`, `audit_cis.py` et
  `conf/mcp_api_executor_presets.json`.
- Aucune base distante ni paquet tiers nécessaire.

## Étape 1 — Vérifier le serveur et exporter la configuration

Créez `/tmp/cis-mcp-lab`, vérifiez le serveur et générez la configuration
client MCP :

```bash
mkdir -p /tmp/cis-mcp-lab
python3 mcp_server.py --version
python3 mcp_server.py --check
python3 mcp_server.py --print-client-config \
  > /tmp/cis-mcp-lab/mcp_client.json
```

Résultat attendu : `--version` affiche `cis-mcp-server v<VERSION>` et
`--check` valide les 18 cibles et les 5 outils (code `0`). Le fichier
`mcp_client.json` contient le bloc `mcpServers` (`cis-benchmarks`) avec
`CIS_DB_PASSWORD`.

## Étape 2 — Tester JSON-RPC 2.0 et lister outils et ressources

Envoyez le handshake JSON-RPC 2.0 sur `stdin` :

```bash
cat <<'EOF' | python3 mcp_server.py
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"mcp-lab","version":"1.0"}}}
{"jsonrpc":"2.0","method":"notifications/initialized","params":{}}
{"jsonrpc":"2.0","id":2,"method":"ping","params":{}}
{"jsonrpc":"2.0","id":3,"method":"tools/list","params":{}}
{"jsonrpc":"2.0","id":4,"method":"resources/list","params":{}}
EOF
```

Résultat attendu : 4 lignes JSON sur `stdout` (aucune réponse pour
`notifications/initialized`) :

- `id: 1` et `id: 2` : `protocolVersion` (`2024-11-05`), `capabilities` et `{}`.
- `id: 3` : les 5 outils en lecture seule (`cis_list_targets`,
  `cis_verify_specs`, `cis_audit_json`, `cis_audit_sarif`,
  `cis_remediate_dry_run`).
- `id: 4` : les 3 ressources (`cis://targets`, `cis://presets`,
  `cis://contract`).

## Étape 3 — Appeler `cis_list_targets` et `cis_verify_specs`

Exécutez les outils hors ligne et lisez `cis://targets` :

```bash
cat <<'EOF' | python3 mcp_server.py
{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"cis_list_targets","arguments":{}}}
{"jsonrpc":"2.0","id":6,"method":"tools/call","params":{"name":"cis_verify_specs","arguments":{}}}
{"jsonrpc":"2.0","id":7,"method":"resources/read","params":{"uri":"cis://targets"}}
EOF
```

Résultat attendu : `id: 5` renvoie les 18 cibles (`mariadb106` à `rhel10`,
887 règles). `id: 6` vérifie `rules/*.json` et `CIS_DATA/*.md` sans écriture.
`id: 7` retourne le JSON `cis://targets`.

## Étape 4 — Lancer `cis_remediate_dry_run` et vérifier SHA-256

Créez un rapport minimal puis générez un plan `diff` hors ligne :

```bash
cat <<'EOF' > /tmp/cis-mcp-lab/sample_report.json
{"target":"mariadb106","version":"1.1.0","host":"mcp-lab","controls":[{"id":"4.3","title":"Ensure allow-nonexistent-definer is OFF","status":"FAIL","severity":"HIGH","remediation":"SET GLOBAL local_infile = OFF;"}]}
EOF
cat <<'EOF' | python3 mcp_server.py
{"jsonrpc":"2.0","id":8,"method":"tools/call","params":{"name":"cis_remediate_dry_run","arguments":{"report_path":"/tmp/cis-mcp-lab/sample_report.json","remediation_format":"diff","output_path":"/tmp/cis-mcp-lab/plan.diff"}}}
EOF
```

Résultat attendu : l'outil écrit `/tmp/cis-mcp-lab/plan.diff` (`dry_run=True`)
sans modifier la base. La réponse inclut `exit_code`, `sanitized_args`
(`SecretSanitizer`) et `output_sha256`.

Le serveur bloque les options interdites (`-p`, `--password`, `--db-password`,
`--apply`, `--allow-ephemeral-apply`, `--force`, `--sync-cis`, `--all`,
`--auto-detect`).

## Nettoyage

```bash
rm -rf /tmp/cis-mcp-lab
```

## Aller plus loin

- Suivez [Déployer et connecter le serveur MCP](../02-guides-pratiques/exploitation/deployer-et-connecter-serveur-mcp.md)
  et [Protection des identifiants et presets MCP](../02-guides-pratiques/securite/proteger-identifiants-et-presets-mcp.md).
- Consultez la [Référence technique](../03-reference/index.md), les
  [Explications architecturales](../04-explications/index.md) et
  l'[Accueil FR](../index.md).
