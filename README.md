# Skill Claude Code : guide de build Path of Exile 2

Skill pour [Claude Code](https://claude.com/claude-code). Il produit un guide de build PoE2 complet, en français, de l'acte 1 à l'endgame :

- **7 paliers vérifiés dans Path of Building.** Les arbres s'emboîtent d'un palier à l'autre, donc aucune respec n'est nécessaire.
- **Les codes PoB**, un par palier, plus un code complet qui contient tous les paliers sous forme de sets nommés.
- **Un README** avec un glossaire français ↔ anglais (PoB n'existe qu'en anglais).
- **Une page web** :
  - icônes des gemmes ;
  - arbre de passifs interactif (zoom, passifs pris et nouveaux en surbrillance, infobulles en français, ascendance) ;
  - équipement à porter à chaque palier : bases illustrées et lignes d'affixes à privilégier, avec leurs valeurs ;
  - code PoB à copier.

L'exemple fourni est une Infernaliste en Forme démoniaque avec Explosion calamiteuse (Hexblast), en Vie basse.

## Installation

Copier le dossier `poe2-build-guide/` dans l'un de ces dossiers :
- `.claude/skills/` d'un projet, pour ce projet seulement ;
- `~/.claude/skills/`, pour tous les projets.

Puis demander à Claude Code un nouveau build PoE2. Le skill se déclenche tout seul.

## Prérequis

- **Path of Building Community (PoE2)**, installé à l'emplacement par défaut (`%APPDATA%\Path of Building Community (PoE2)`). Sinon, définir la variable `POB_DIR`. Testé avec la v0.26.
- **Le serveur MCP [`poe2-pob-mcp`](https://github.com/zediir/poe2-pob-mcp)**, enregistré sous le nom `pob`. PoB doit être lancé par le raccourci qu'il crée.
- **Python 3 avec Pillow** (`pip install pillow`).
- **[Zen Browser](https://zen-browser.app/)**, pour les captures de vérification. Avec un autre navigateur, adapter `scripts/screenshot.py`.
- **Un accès aux artifacts claude.ai**, pour publier la page web. Les fichiers HTML locaux fonctionnent aussi.

## Contenu

| Fichier | Rôle |
|---|---|
| `SKILL.md` | Consignes : déroulé, attentes, pièges connus, checklist de la page |
| `scripts/make_build.py` | Config JSON → codes PoB par palier et code complet |
| `scripts/fetch_fr.py` | Noms français et icônes (poe2db.tw/fr) |
| `scripts/tree_data.py` | Données de l'arbre interactif |
| `scripts/gear_data.py` | Équipement par palier (bases PoB + affixes FR de poe2db) |
| `scripts/assemble_page.py` | Assemblage de la page finale |
| `scripts/screenshot.py` | Capture headless avec Zen |
| `assets/` | Page de référence, visionneuses de l'arbre et de l'équipement, traductions des petits nœuds |
| `examples/demon-form-hexblast.json` | Config complète d'exemple |

## Limites

- **Préférences intégrées.** Le skill suit les préférences de son auteur : jeu en français, Zen, aucune sauvegarde dans PoB sans accord. Les adapter dans `SKILL.md` au besoin.
- **Données externes.** Les données du jeu viennent de PoB et de poe2db. Si l'un des deux change de format, les scripts peuvent demander une retouche.
- **Projet non officiel**, sans lien avec Grinding Gear Games.
