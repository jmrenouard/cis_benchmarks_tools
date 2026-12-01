# Tutoriel 6 : Lab skills agents Claude et Gemini

Ce lab teste les 6 skills IA dans `/tmp/cis-skills-lab` sans toucher votre
profil.

## Prérequis

- Python `3.10+`, `.agents/skills/`, `scripts/install_agent_skills.py`,
  `mcp_server.py`.

## Étape 1 — Lister, vérifier et simuler

```bash
mkdir -p /tmp/cis-skills-lab
python3 scripts/install_agent_skills.py --list
python3 scripts/install_agent_skills.py --verify --json
python3 scripts/install_agent_skills.py --skills cis-postgresql,cis-rhel \
  --dest /tmp/cis-skills-lab/.claude/skills --dry-run
```

Attendu : 6 skills (18 cibles, 887 contrôles), code `0`, plan sans écriture.

## Étape 2 — Installer et inspecter

```bash
for d in /tmp/cis-skills-lab/.claude/skills /tmp/cis-skills-lab/.gemini/skills; do
  python3 scripts/install_agent_skills.py --skills cis-postgresql,cis-rhel --dest "$d"
done
head -n 5 /tmp/cis-skills-lab/.claude/skills/cis-postgresql/SKILL.md
```

Attendu : `cis-postgresql/SKILL.md` et `cis-rhel/SKILL.md` avec `name` et
`description`.

## Étape 3 — MCP et nettoyage

```bash
python3 mcp_server.py --check
for d in /tmp/cis-skills-lab/.claude/skills /tmp/cis-skills-lab/.gemini/skills; do
  python3 scripts/install_agent_skills.py --skills cis-postgresql,cis-rhel --dest "$d" --uninstall
done
rm -rf /tmp/cis-skills-lab
```

Attendu : `mcp_server.py --check` renvoie `0` (18 cibles, 5 outils) et
`.agents/skills/` reste intact.

## Aller plus loin

- [Guide skills](../02-guides-pratiques/exploitation/installer-et-utiliser-skills-agents.md)
- [Catalogue des skills](../03-reference/catalogue-skills-agents.md)
- [Explications](../04-explications/index.md) · [Accueil FR](../index.md)
