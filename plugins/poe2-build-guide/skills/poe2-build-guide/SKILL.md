---
name: poe2-build-guide
description: Transforme un build Path of Exile 2 calculé (config et codes PoB produits par le skill poe2-build-calc) en tutoriel complet en français et en page web publiée en artifact. Pour chaque palier, la page met en avant les gemmes qui changent (actives et soutiens : ajoutées, retirées, déplacées, rang supérieur, niveau), les Châsses de Gemme de soutien à débloquer avec les Orbes de joaillier, l'équipement à porter (bases illustrées, lignes à privilégier), l'arbre de passifs interactif et l'ascendance. À utiliser pour rédiger ou mettre à jour le guide d'un build PoE2, ou quand l'utilisateur veut « une page comme celle du Demon Form ». Si le build n'est pas encore calculé, commencer par poe2-build-calc.
---

# Guide de build PoE2 : tutoriel et page web

Ce skill fait la **partie rendu**. Il part d'un build déjà calculé par le skill **poe2-build-calc** (installé à côté, dans `${CLAUDE_SKILL_DIR}/../poe2-build-calc`) :
- `builds/<nom>/config.json` : la config qui pilote tous les scripts ;
- `builds/<nom>/build-complet.code`, `paliers/palier-N.code`, `stages.json` : produits par `make_build.py` ;
- `builds/<nom>/README.md` : les chiffres du calcul (paliers, budgets, boss, limites).
S'il manque l'un d'eux, ou si la config ne passe pas `make_build.py`, faire d'abord le calcul. Si une valeur manque pendant la rédaction, la mesurer dans PoB plutôt que l'inventer.

Tous les fichiers du skill sont dans `${CLAUDE_SKILL_DIR}`. Lancer les scripts avec leur chemin complet, toujours avec `python -I`, et `PYTHONIOENCODING=utf-8` pour l'affichage.

Point de départ de la page : `${CLAUDE_SKILL_DIR}/assets/guide-template.html`, un gabarit neutre (aucun contenu de build, emplacements ⟨…⟩ et blocs « À REMPLIR », marqueurs en place).

Exemple complet, pour le niveau de détail attendu (ce n'est pas un modèle de build) :
- `${CLAUDE_SKILL_DIR}/examples/guide-demon-form-hexblast.html` : la page source d'une Infernaliste en Forme démoniaque. Si le projet contient `builds/demon-form-hexblast/`, lire aussi son README et son `guide.src.html` ;
- `${CLAUDE_SKILL_DIR}/../poe2-build-calc/examples/demon-form-hexblast.json` : sa config.

## Ce que l'utilisateur attend (à respecter pour tout build)

1. **Le jeu est en français.** Partout, utiliser les noms officiels français : gemmes, passifs, ascendance, uniques, bases, affixes, zones, épreuves, monnaies. Le nom anglais figure en petit, seulement pour chercher dans PoB, qui n'existe qu'en anglais. Source des noms : poe2db.tw/fr, jamais une traduction inventée. Le README contient un glossaire FR ↔ EN.
2. **Une progression palier par palier**, facile à suivre en jouant. Pour chaque palier :
   - les passifs dans l'ordre ;
   - **ce qui change dans les gemmes** (point 3) ;
   - l'ascendance ;
   - les objets à chercher ;
   - les décisions à prendre (dont la compétence de transition et le seuil de bascule) ;
   - **les choix de quête du palier** (PNJ, zone, option retenue et chiffre qui la justifie, ce que valent les autres), et les récompenses optionnelles à ne pas rater ;
   - les chiffres PoB.
   Dire que les paliers suivent le **niveau**, pas l'acte : « passe au palier suivant dès que tu as les points ».
3. **Les changements de gemmes en avant**, pour savoir d'un coup d'œil ce qu'il faut mettre à jour en arrivant à un palier :
   - gemmes actives à ajouter et à retirer ;
   - soutiens à ajouter, à retirer, à **déplacer** d'un groupe à l'autre (chaque soutien n'existe qu'en un exemplaire), et à passer au **rang supérieur** (I → II) ;
   - niveau des Gemmes d'aptitude à atteindre, avec des Gemmes d'aptitude brutes ;
   - **Châsses de Gemme de soutien à débloquer** : une Gemme d'aptitude en a 2 au départ, l'**Orbe de joaillier mineur** passe à 3, le **majeur** à 4, le **parfait** à 5. Les châsses restent sur la gemme, une nouvelle gemme active repart de 2. Dire sur quel groupe utiliser l'orbe en priorité, et quoi faire si on ne l'a pas encore (quel soutien laisser de côté).
   Au premier palier, présenter tous les groupes à monter. Dans le texte du palier, reprendre en une phrase le changement le plus important.
4. **Les icônes des gemmes** sur la page : chaque groupe est une chaîne « gemme active + soutiens », chaque gemme avec son icône.
5. **Un arbre de passifs interactif**, comme sur les sites de builds :
   - les passifs pris au palier en surbrillance, les nouveaux d'une autre couleur ;
   - zoom et déplacement ;
   - infobulles en français ;
   - **l'attribut à choisir sur chaque nœud « +5 à n'importe quel Attribut »** (étiquette pour ceux qui ne vont pas dans l'attribut par défaut, décompte par palier ; l'attribut est lu dans le code de chaque palier, car un nœud peut changer d'attribut à une refonte) : l'utilisateur l'a demandé, ne jamais le laisser implicite ;
   - l'ascendance à côté ;
   - pour une refonte, les nœuds à rendre.
6. **L'équipement à porter par palier**, pour chaque emplacement :
   - plusieurs propositions de bases, **avec images**, et laquelle prendre (`pick` dans la config : la 1re prioritaire, au choix, ou à porter ensemble ; à égalité de Bouclier d'énergie, « équivalente ») ;
   - les **lignes à privilégier dans l'ordre**, avec leur valeur atteignable au niveau du palier, préfixe ou suffixe et nom français de l'affixe ;
   - une phrase « budget serré » par palier, et pour chaque pièce un bloc **Minimum** (1 à 3 lignes, `min` dans la config, valeur d'objet ordinaire) puis **Si tu as les moyens**, replié : l'utilisateur trouvait les prérequis des actes 3-4 « méga chers » quand toutes les lignes étaient affichées à leur valeur max ;
   - les uniques abordables qui changent vraiment le leveling. Un unique conseillé sur un emplacement (`slots[].unique`, format dans l'en-tête de `gear_data.py`) remplace les bases rares sur ses paliers : nom, lignes et image en français lus sur poe2db, raison ligne par ligne, prix, et la rune ou le noyau d'âme à mettre en châsse.
7. **Les trois budgets** (petit, moyen, haut) et le verdict contre les boss finaux, repris du calcul avec leurs chiffres, sans les embellir.
8. **Un impact chiffré pour chaque proposition** (règle du CLAUDE.md) : DPS, PV et BE, résistances (cap 75 %), et ce qu'on perd.
9. **Ne jamais sauvegarder** (`build_save`) sans son accord explicite.
10. Pour les captures headless, utiliser **Zen**, jamais Brave (`${CLAUDE_SKILL_DIR}/scripts/screenshot.py`).

## Déroulé

1. **Lire** la config, `stages.json` et le README du calcul. Repérer ce que le texte devra citer (gemmes, nœuds, uniques) et l'ajouter à `extraGems` / `extraNodes` de la config si besoin.
2. **Noms français et icônes des gemmes** : `${CLAUDE_SKILL_DIR}/scripts/fetch_fr.py config.json builds/<nom> <scratchpad>/dl_fr` produit `fr.json` et `icones/<gemme>.webp`. Chercher à la main les slugs introuvables.
3. **Changements de gemmes** : `${CLAUDE_SKILL_DIR}/scripts/gem_changes.py config.json builds/<nom> <scratchpad>/dl_orbs` produit `gemmes.json` (après `fetch_fr.py`) et les images des Orbes de joaillier. Relire sa sortie palier par palier :
   - un remaniement sans raison dans la config (soutien qui fait des allers-retours, groupe démonté puis remonté) se corrige côté calcul ;
   - un palier qui demande plusieurs orbes d'un coup, ou un Orbe de joaillier parfait tôt, doit avoir un plan B dans le texte.
4. **Arbre interactif** : `${CLAUDE_SKILL_DIR}/scripts/tree_data.py config.json builds/<nom>` produit `arbre.json`. Les noms et lignes de tous les nœuds (petits nœuds, notables, keystones, ascendances, variantes de classe) sont déjà en français officiel dans `${CLAUDE_SKILL_DIR}/assets/fr_stats.json`. Les lignes listées « À TRADUIRE » sont des nœuds récents que poe2db n'a pas encore traduits : relancer `${CLAUDE_SKILL_DIR}/scripts/update_fr_tree.py <scratchpad>/dl_tree` (il retélécharge l'arbre FR de poe2db), sinon les traduire à la main avec les tournures du client français. À relancer aussi à chaque nouvelle version de l'arbre.
5. **Équipement** : `${CLAUDE_SKILL_DIR}/scripts/gear_data.py config.json builds/<nom> <scratchpad>/dl_gear` produit `gear.json` et `icones/objets/*.webp`. Relire la sortie : bases cohérentes avec le niveau et l'attribut de la classe, lignes pertinentes, aucun texte anglais resté (poe2db laisse parfois « more » ou « of Affliction »).
6. **README du build** : le guide écrit, palier par palier, avec pour chacun une rubrique « Gemmes : ce qui change » (même contenu que la page) ; un tableau de **toutes les récompenses de quête** (acte, zone et PNJ, récompense, choix retenu), repris de `cfg["quests"]` ; le glossaire FR ↔ EN, et la section **Historique** datée.
7. **Page web** :
   - copier `${CLAUDE_SKILL_DIR}/assets/guide-template.html` vers `builds/<nom>/guide.src.html`, puis remplir **tout** ce qui est entre ⟨ ⟩ et chaque bloc « À REMPLIR » : hero, `METRIC` (graphique de la métrique clé), tableau `S` des paliers (avec les gemmes au format `"clé"` ou `"clé:II"`, ou une clé de `GROUPS`), `G` (clé d'icône → [FR, EN]), `P` (passif EN → FR), `GROUPS` et `ENDGAME`, ascendance, mécaniques, rotation, objets, budgets et boss, pièges, amélioration, sources. Ajouter les sections propres au build (comparaison avec un autre build, unique central…) ; `bars()` et `bars2()` dessinent des graphiques simples ou comparatifs. Avant d'assembler, `grep -c "⟨\|À REMPLIR"` doit donner 0 ;
   - garder les marqueurs `%%…%%` et les appels `gemChangesRender(i)`, `gearRender(i)` et `treeUpdate(i)` dans `show(i)` ;
   - lancer `${CLAUDE_SKILL_DIR}/scripts/assemble_page.py builds/<nom>/guide.src.html builds/<nom>`, qui produit `guide.html`. Le code PoB est injecté depuis le fichier, jamais recopié à la main ;
   - vérifier avec `${CLAUDE_SKILL_DIR}/scripts/screenshot.py guide.html shot.png palier-N y0 y1 largeur hauteur` sur au moins le premier palier, un palier avec orbe et une refonte. Lire l'image, puis supprimer la capture ;
   - suivre le guide `mcp__claude-artifacts__guide`, topics pages et design, avant la 1re publication de la session.
8. **Publier** avec `publish_files` : `index.html` plus **toutes** les images en chemins relatifs (`icones/...`, `icones/objets/...`).
   - La CSP de l'artifact bloque les images distantes : il faut publier les fichiers.
   - Pour republier : `base_version` et `shared_live` doivent correspondre à la valeur actuelle. L'utilisateur a pu partager la page avec son organisation entre-temps : l'erreur 422 indique la bonne valeur.
9. **Clôture** : mettre à jour la mémoire du build, et proposer de sauvegarder dans PoB sans le faire sans accord.

## Ce que doit contenir la page (checklist)

- **Hero** : titre, identité du build, tags, et un graphique de la métrique clé par palier. Choisir celle qui décide si le build tient : régénération nette pour un état coûteux en Vie, Mana par seconde, DPS contre les PV des boss, EHP…
- **Navigation collante** : Progression, Gemmes, Équipement, Arbre, Ascendance, Mécaniques, Rotation, Budgets et boss, Objets, Pièges, Améliorer, Code PoB.
- **Frise des paliers** en onglets (hash `#palier-N`). Pour chaque palier :
  - KPIs PoB ;
  - passifs FR + EN ;
  - note de décision ;
  - « À retenir » ;
  - gemmes avec icônes ;
  - puis, synchronisés avec le palier, dans cet ordre : **Arbre de passifs** ; **Gemmes : ce qui change** (une liste d'actions numérotée pour ce qui ne se voit pas dans les groupes : retraits, orbes, niveau ; puis les groupes qui changent, avec une étiquette nouveau / vient de X / remplace X sur chaque gemme et leurs châsses ; les groupes inchangés sur une ligne) ; **Équipement à porter**.
  - Les choix de quête dans « À retenir » : juste quoi prendre (« Servi : Breuvage du Voile »). Le détail chiffré va dans le README, pas sur la page.
- **Ascendance** : 4 cartes dans l'ordre, et l'alternative chiffrée.
- **Mécaniques 1.0** : tableau mécanique / valeur PoB / conséquence.
- **Rotation**, gemmes endgame, priorités d'objets, pièges, amélioration continue.
- **Budgets et boss** : les trois budgets, leurs DPS tenus, leur survie, la durée des combats contre les boss finaux, et la comparaison avec d'autres builds.
- **Code PoB complet**, avec bouton Copier.
- **Pied de page** : limites (ce que PoB ne modélise pas, ce qui est estimé) et sources (poe2db fr, PoB, guides 1.0).
- **Style** : thème sombre « braise » (Cinzel + Alegreya Sans), thème clair via `prefers-color-scheme`, tableaux empilés sur mobile, cibles tactiles d'au moins 44 px. Le thème peut s'adapter à la classe.

## Pièges rencontrés (et parades)

- **Node absent** : la page se vérifie par capture Zen, pas avec `node -e`.
- **Brave** : ne plus l'utiliser. Zen en headless prend un profil jetable avec `-no-remote`, pour ne pas toucher à la session ouverte de l'utilisateur.
- **Accents illisibles dans la console** : c'est un problème d'affichage seulement, les fichiers sont bien en UTF-8. Exporter `PYTHONIOENCODING=utf-8`.
- **Hook** : Read et Write peuvent être limités aux dossiers du projet. Le scratchpad n'est alors accessible que par Bash : y garder les téléchargements, et copier dans le projet ce qu'il faut lire.
- **Données téléchargées** : un dossier neuf pour chaque lot, et jamais d'exécution de code depuis ces dossiers.
- **Nœuds propres à la classe** : `tree_data.py` applique la variante de la classe (`className`), c'est elle qu'on voit en jeu. Afficher son nom FR et ses stats, jamais ceux du nœud générique.
- **Menu et hash** : le menu ne doit pas ramener au palier 1, et `#palier-N` doit ouvrir le bon palier au chargement (`fromHash(true)` dans la page de référence).
- **poe2db** :
  - nom FR = `og:title`, stats FR = `og:description` ;
  - icône de gemme = 1er lien `.../skillicons/....webp` ;
  - image de base ou de monnaie = `og:image` ;
  - affixes = JSON `{"Name","Level","ModGenerationTypeID"(1 préfixe, 2 suffixe),"ModFamilyList","str"}` dans les pages de catégorie (Helmets_int, Body_Armours_str, Gloves_dex, Boots_int, Foci, Wands, Bows, Belts, Amulets, Rings…) ;
  - certains noms n'existent pas (quête « Goddess of Justice ») : décrire la récompense plutôt qu'inventer un nom.
- **Texte français** : le jeu écrit « X de Vie Régénérée par seconde », et pas « Régénération de Vie par seconde ». Les orbes s'appellent « Orbe de joaillier mineur / majeur / parfait », les gemmes « Gemme d'aptitude » et « Gemme de soutien », les emplacements « Châsses de Gemme de soutien ». Toujours reprendre le texte de poe2db.

## Fichiers du skill

- `scripts/fetch_fr.py` : noms FR (gemmes, passifs) et icônes des gemmes.
- `scripts/gem_changes.py` : changements de gemmes et châsses de soutien par palier → `gemmes.json`, images des Orbes de joaillier.
- `scripts/tree_data.py` : `arbre.json` pour la visionneuse (utilise `pob_data.py` du skill de calcul).
- `scripts/gear_data.py` : `gear.json` et images des bases (utilise `pob_data.py` du skill de calcul).
- `scripts/assemble_page.py` : source à marqueurs → `guide.html`.
- `scripts/screenshot.py` : capture headless avec Zen.
- `scripts/update_fr_tree.py` : texte français officiel de tout l'arbre (données poe2db FR et US, appariées par nœud) → `assets/fr_stats.json`, avec la couverture par classe.
- `assets/guide-template.html` : gabarit neutre de la page, à remplir.
- `examples/guide-demon-form-hexblast.html` : exemple complet de page source (niveau de détail attendu).
- `assets/gem-changes.*`, `assets/tree-viewer.*` et `assets/gear-viewer.*` : composants réutilisés tels quels, indépendants de la classe.
- `assets/fr_stats.json` : noms et lignes de tous les nœuds de l'arbre en français officiel (≈2 250 noms, ≈3 050 lignes).
