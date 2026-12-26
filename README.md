# Skills Claude Code : builds et guides Path of Exile 2

Plugin pour [Claude Code](https://claude.com/claude-code). Il conçoit et rédige un guide de build PoE2 complet, en français, de l'acte 1 à l'endgame, **pour n'importe quelle classe, ascendance ou compétence**. Il contient deux skills qui s'enchaînent :

| Skill | Rôle |
|---|---|
| **`poe2-build-calc`** (calcul) | Conçoit et vérifie le build dans Path of Building : paliers, gemmes et soutiens, passifs, ascendance, objets, budgets, boss, comparaison. Produit la config et les codes PoB. |
| **`poe2-build-guide`** (rendu) | Transforme le build calculé en tutoriel et en page web : ce qui change à chaque palier, arbre interactif, équipement illustré. |

Ensemble, ils livrent :

- **Une progression rapide et sûre**, en paliers vérifiés dans Path of Building. Les arbres s'emboîtent pendant le leveling, et les paliers suivent le niveau, pas l'acte. Si la mécanique visée n'est pas encore tenable au début, une compétence de transition est proposée, avec le seuil où basculer.
- **Une refonte possible à haut niveau**, si un arbre repensé à partir de zéro est nettement meilleur : la page montre les nœuds à rendre et à prendre.
- **L'équipement à chercher à chaque palier** : bases illustrées (la prioritaire, les équivalentes), un **minimum** de 1 à 3 lignes avec la valeur d'un objet ordinaire, puis les lignes « si tu as les moyens », uniques utiles.
- **Trois budgets** (petit, moyen, haut), avec DPS tenu sur 60 s, survie, PV des boss calculés depuis les données du jeu, et comparaison avec d'autres builds 1.0 importés dans PoB.
- **Les codes PoB**, un par palier, plus un code complet qui contient tous les paliers sous forme de sets nommés.
- **Un README** avec un glossaire français ↔ anglais (PoB n'existe qu'en anglais).
- **Une page web** :
  - icônes des gemmes ;
  - à chaque palier, **ce qui change dans les gemmes** : une liste d'actions (retraits, Orbe de joaillier à utiliser pour débloquer une Châsse de Gemme de soutien, niveau à atteindre), puis les seuls groupes qui changent, chaque gemme étiquetée (nouvelle, vient de…, remplace…) ;
  - arbre de passifs interactif (zoom, passifs pris et nouveaux en surbrillance, attribut à choisir sur chaque nœud « +5 », infobulles en français, ascendance) ;
  - équipement à porter à chaque palier ;
  - code PoB à copier.

Les scripts et les composants de la page marchent pour n'importe quelle classe, ascendance ou compétence : tout passe par la config du build. La page part d'un gabarit neutre, et l'arbre interactif affiche le texte français officiel de tous les nœuds, quelle que soit la classe.

Un exemple complet est fourni, pour montrer le niveau de détail attendu : une Infernaliste en Forme démoniaque avec Explosion calamiteuse (Hexblast). Les skills ne s'en servent pas comme modèle de build. Le modèle de DPS réel fourni (`cycle_dps.py`) couvre les rotations « malédiction puis détonation » : pour une autre mécanique, Claude en écrit un adapté.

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

Les skills se déclenchent ensuite tout seuls : le calcul quand on demande un build ou si un build est viable, le rendu quand on demande le guide ou la page. On peut aussi les appeler directement avec `/poe2-build-guide:poe2-build-calc` et `/poe2-build-guide:poe2-build-guide`. Pour récupérer les mises à jour : `/plugin marketplace update jgrasp-poe2`.

**Sans plugin :** copier les deux dossiers de `plugins/poe2-build-guide/skills/` (ils doivent rester côte à côte) dans `~/.claude/skills/` (tous les projets) ou dans `.claude/skills/` d'un projet.

## Prérequis

- **Path of Building Community (PoE2)**, installé à l'emplacement par défaut (`%APPDATA%\Path of Building Community (PoE2)`). Sinon, définir la variable `POB_DIR`. Testé avec la v0.26.
- **Le serveur MCP [`poe2-pob-mcp`](https://github.com/zediir/poe2-pob-mcp)**, enregistré sous le nom `pob`. PoB doit être lancé par le raccourci qu'il crée.
- **Python 3 avec Pillow** (`pip install pillow`).
- **[Zen Browser](https://zen-browser.app/)**, pour les captures de vérification. Avec un autre navigateur, adapter `poe2-build-guide/scripts/screenshot.py`.
- **Un accès aux artifacts claude.ai**, pour publier la page web. Les fichiers HTML locaux fonctionnent aussi.

## Contenu

Les chemins ci-dessous partent de `plugins/poe2-build-guide/skills/`.

| Fichier | Rôle |
|---|---|
| `.claude-plugin/marketplace.json` (racine) | Marketplace `jgrasp-poe2` |
| `plugins/poe2-build-guide/.claude-plugin/plugin.json` | Manifeste du plugin |
| `poe2-build-calc/SKILL.md` | Consignes du calcul : déroulé, attentes, pièges connus |
| `poe2-build-calc/scripts/pob_data.py` | Lecture des données de PoB (gemmes, arbre, chemins), partagée par les deux skills |
| `poe2-build-calc/scripts/make_build.py` | Config JSON → codes PoB par palier et code complet, contrôle des règles du jeu |
| `poe2-build-calc/scripts/boss_life.py` | PV des boss depuis les données du jeu |
| `poe2-build-calc/scripts/cycle_dps.py` | Exemple de DPS réel d'une rotation, à adapter au build |
| `poe2-build-calc/examples/demon-form-hexblast.json` | Config complète d'exemple |
| `poe2-build-guide/SKILL.md` | Consignes du rendu : attentes, déroulé, checklist de la page |
| `poe2-build-guide/scripts/fetch_fr.py` | Noms français et icônes (poe2db.tw/fr) |
| `poe2-build-guide/scripts/gem_changes.py` | Changements de gemmes et châsses de soutien par palier |
| `poe2-build-guide/scripts/tree_data.py` | Données de l'arbre interactif |
| `poe2-build-guide/scripts/gear_data.py` | Équipement par palier (bases PoB + affixes FR de poe2db) |
| `poe2-build-guide/scripts/assemble_page.py` | Assemblage de la page finale |
| `poe2-build-guide/scripts/screenshot.py` | Capture headless avec Zen |
| `poe2-build-guide/scripts/update_fr_tree.py` | Texte français officiel de tout l'arbre (poe2db), à relancer à chaque nouvel arbre |
| `poe2-build-guide/assets/guide-template.html` | Gabarit neutre de la page |
| `poe2-build-guide/assets/` (autres fichiers) | Blocs gemmes, arbre et équipement, traductions de l'arbre |
| `poe2-build-guide/examples/guide-demon-form-hexblast.html` | Page source d'exemple complète |

## Limites

- **Préférences intégrées.** Le skill suit les préférences de son auteur : jeu en français, Zen, aucune sauvegarde dans PoB sans accord. Les adapter dans les deux `SKILL.md` au besoin.
- **Données externes.** Les données du jeu viennent de PoB et de poe2db. Si l'un des deux change de format, les scripts peuvent demander une retouche.
- **Projet non officiel**, sans lien avec Grinding Gear Games.
