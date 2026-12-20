# Skill Claude Code : guide de build Path of Exile 2

Skill pour [Claude Code](https://claude.com/claude-code). Il conçoit et rédige un guide de build PoE2 complet, en français, de l'acte 1 à l'endgame, **pour n'importe quelle classe, ascendance ou compétence** :

- **Une progression rapide et sûre**, en paliers vérifiés dans Path of Building. Les arbres s'emboîtent pendant le leveling, et les paliers suivent le niveau, pas l'acte. Si la mécanique visée n'est pas encore tenable au début, une compétence de transition est proposée, avec le seuil où basculer.
- **Une refonte possible à haut niveau**, si un arbre repensé à partir de zéro est nettement meilleur : la page montre les nœuds à rendre et à prendre.
- **L'équipement à chercher à chaque palier** : bases illustrées, lignes d'affixes à privilégier avec leurs valeurs, uniques utiles.
- **Trois budgets** (petit, moyen, haut), avec DPS tenu sur 60 s, survie, PV des boss calculés depuis les données du jeu, et comparaison avec d'autres builds 1.0 importés dans PoB.
- **Les codes PoB**, un par palier, plus un code complet qui contient tous les paliers sous forme de sets nommés.
- **Un README** avec un glossaire français ↔ anglais (PoB n'existe qu'en anglais).
- **Une page web** :
  - icônes des gemmes ;
  - arbre de passifs interactif (zoom, passifs pris et nouveaux en surbrillance, attribut à choisir sur chaque nœud « +5 », infobulles en français, ascendance) ;
  - équipement à porter à chaque palier ;
  - code PoB à copier.

Un exemple complet est fourni, pour montrer le niveau de détail attendu : une Infernaliste en Forme démoniaque avec Explosion calamiteuse (Hexblast). Le skill ne s'en sert pas comme modèle de build.

## Installation

Dans Claude Code, en une commande (Claude Code 2.1.275 ou plus récent) :

```
/plugin install poe2-build-guide --marketplace Jgrasp/poe2-build-guide-skill
```

Ou en deux étapes :

```
/plugin marketplace add Jgrasp/poe2-build-guide-skill
/plugin install poe2-build-guide@jgrasp-poe2
```

Le skill se déclenche ensuite tout seul quand on demande un build PoE2. On peut aussi l'appeler directement avec `/poe2-build-guide:poe2-build-guide`. Pour récupérer les mises à jour : `/plugin marketplace update jgrasp-poe2`.

**Sans plugin :** copier le dossier `plugins/poe2-build-guide/skills/poe2-build-guide/` dans `~/.claude/skills/` (tous les projets) ou dans `.claude/skills/` d'un projet.

## Prérequis

- **Path of Building Community (PoE2)**, installé à l'emplacement par défaut (`%APPDATA%\Path of Building Community (PoE2)`). Sinon, définir la variable `POB_DIR`. Testé avec la v0.26.
- **Le serveur MCP [`poe2-pob-mcp`](https://github.com/zediir/poe2-pob-mcp)**, enregistré sous le nom `pob`. PoB doit être lancé par le raccourci qu'il crée.
- **Python 3 avec Pillow** (`pip install pillow`).
- **[Zen Browser](https://zen-browser.app/)**, pour les captures de vérification. Avec un autre navigateur, adapter `scripts/screenshot.py`.
- **Un accès aux artifacts claude.ai**, pour publier la page web. Les fichiers HTML locaux fonctionnent aussi.

## Contenu

Les chemins `scripts/`, `assets/` et `examples/` se trouvent dans `plugins/poe2-build-guide/skills/poe2-build-guide/`.

| Fichier | Rôle |
|---|---|
| `.claude-plugin/marketplace.json` | Marketplace `jgrasp-poe2` |
| `plugins/poe2-build-guide/.claude-plugin/plugin.json` | Manifeste du plugin |
| `…/skills/poe2-build-guide/SKILL.md` | Consignes : déroulé, attentes, pièges connus, checklist de la page |
| `scripts/make_build.py` | Config JSON → codes PoB par palier et code complet |
| `scripts/fetch_fr.py` | Noms français et icônes (poe2db.tw/fr) |
| `scripts/tree_data.py` | Données de l'arbre interactif |
| `scripts/gear_data.py` | Équipement par palier (bases PoB + affixes FR de poe2db) |
| `scripts/assemble_page.py` | Assemblage de la page finale |
| `scripts/screenshot.py` | Capture headless avec Zen |
| `scripts/boss_life.py` | PV des boss depuis les données du jeu |
| `scripts/cycle_dps.py` | Exemple de DPS réel d'une rotation, à adapter au build |
| `assets/` | Page de référence, visionneuses de l'arbre et de l'équipement, traductions des petits nœuds |
| `examples/demon-form-hexblast.json` | Config complète d'exemple |

## Limites

- **Préférences intégrées.** Le skill suit les préférences de son auteur : jeu en français, Zen, aucune sauvegarde dans PoB sans accord. Les adapter dans `SKILL.md` au besoin.
- **Données externes.** Les données du jeu viennent de PoB et de poe2db. Si l'un des deux change de format, les scripts peuvent demander une retouche.
- **Projet non officiel**, sans lien avec Grinding Gear Games.
