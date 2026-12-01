# Catalogue des skills agents IA

Spécification des 6 skills (`.agents/skills/<skill>/SKILL.md`) et de
`scripts/install_agent_skills.py` (100 % Python Standard Library).

## 6 skills (18 cibles, 887 contrôles)

| Skill | Cibles (`-t`) | Contrôles |
|---|---|---|
| `cis-mariadb` | `mariadb106`, `mariadb1011` | 149 |
| `cis-mysql` | `mysql80`, `mysql-community84`, `mysql-enterprise84`, `mysql-community97`, `mysql-enterprise97` | 359 |
| `cis-postgresql` | `postgresql16`, `postgresql17`, `postgresql18` | 213 |
| `cis-mongodb` | `mongodb7`, `mongodb8` | 46 |
| `cis-cassandra` | `cassandra40`, `cassandra41`, `cassandra50` | 60 |
| `cis-rhel` | `rhel8`, `rhel9`, `rhel10` | 60 |

## Destinations (Claude Code, Gemini CLI, Antigravity)

| `--target` | `project` | `user` |
|---|---|---|
| `claude` | `.claude/skills/` | `~/.claude/skills/` |
| `gemini` | `.gemini/skills/` | `~/.gemini/skills/` |
| `antigravity` | `.agents/skills/` (source) | `~/.gemini/config/skills/` |

## Options CLI et codes de sortie

| Option | Valeurs (défaut) | Rôle |
|---|---|---|
| `--list` | flag | Liste les 6 skills. |
| `--verify` | flag | Valide YAML, 18 cibles, sécurité. |
| `--target` | `claude\|gemini\|antigravity\|all` (`all`) | Client IA. |
| `--scope` | `project\|user` (`project`) | Portée. |
| `--skills` | `<csv\|all>` (`all`) | Sous-ensemble. |
| `--mode` | `copy\|symlink` (`copy`) | Méthode. |
| `--dest` | `<dir>` | Destination. |
| `--root` | `<dir>` | Racine source. |
| `--dry-run` | flag | Simulation. |
| `--force` | flag | Écrase l'existant. |
| `--uninstall` | flag | Retire `cis-*`. |
| `--json` | flag | Sortie JSON. |

Codes : `0` succès, `1` validation/exécution, `2` arguments ou skill invalides.

## Invariants de sécurité

- 100 % PSL sans dépendance tierce.
- `--uninstall` protège `.agents/skills/` et `--skills` rejette tout inconnu
  (code `2`).
- Interdits : `-p`, `--password`, `--db-password`, `-o`+`-j`, `2>/dev/null`.
- Secrets : `CIS_DB_PASSWORD`, `--defaults-file` (`chmod 600`), `mcp_server.py`.

- [Référence](index.md) · [Explications](../04-explications/index.md)
- [Guide skills](../02-guides-pratiques/exploitation/installer-et-utiliser-skills-agents.md)
- [Tutoriel 6](../01-tutoriels/06-lab-skills-agents-claude-et-gemini.md)
