---
name: poe2-build-guide
description: Crée un guide de build Path of Exile 2 complet, de l'acte 1 à l'endgame, en français. Il comprend des paliers vérifiés dans PoB via le MCP pob (arbres emboîtés, sans respec), les codes PoB par palier et le code complet, un README, et une page web publiée en artifact avec icônes de gemmes, arbre de passifs interactif et équipement par palier (bases illustrées, lignes à privilégier). À utiliser quand l'utilisateur veut un nouveau build PoE2, une progression de leveling, ou un guide « comme celui du Demon Form ».
---

# Guide de build PoE2 (modèle : `builds/demon-form-hexblast/`)

Tous les fichiers du skill sont dans `${CLAUDE_SKILL_DIR}` (scripts, assets, exemple). Lancer les scripts avec leur chemin complet.

Le résultat attendu ressemble au guide Demon Form Hexblast. Avant de commencer, ouvre ces fichiers :
- `${CLAUDE_SKILL_DIR}/assets/guide-reference.html` : la page de référence, avec ses marqueurs (si le projet contient `builds/demon-form-hexblast/`, lire aussi son README et son `guide.src.html`) ;
- `${CLAUDE_SKILL_DIR}/examples/demon-form-hexblast.json` : la config qui pilote tous les scripts.

## Ce que l'utilisateur veut (ses remarques, à respecter)

1. **Le jeu est en français.** Partout, utiliser les noms officiels français : gemmes, passifs, ascendance, uniques, bases, affixes, zones, épreuves. Le nom anglais figure en petit, seulement pour chercher dans PoB, qui n'existe qu'en anglais. Source des noms : poe2db.tw/fr, jamais une traduction inventée. Le README contient un glossaire FR ↔ EN.
2. **Une progression acte par acte**, stable et fiable, qui mène à l'objectif du build, puis une amélioration continue. Pour chaque palier, donner :
   - les passifs dans l'ordre ;
   - les gemmes et leurs liens ;
   - l'ascendance ;
   - les objets à chercher ;
   - les décisions à prendre ;
   - les chiffres PoB.
3. **Les icônes des gemmes** sur la page : chaque groupe est une chaîne « gemme active + supports », chaque gemme avec son icône.
4. **Un arbre de passifs interactif**, comme sur les sites de builds :
   - les passifs pris au palier en surbrillance, les nouveaux d'une autre couleur ;
   - zoom et déplacement ;
   - infobulles en français ;
   - **l'attribut à choisir sur chaque nœud « +5 à n'importe quel Attribut »** (étiquette pour ceux qui ne vont pas dans l'attribut par défaut, décompte par palier) : l'utilisateur l'a demandé, ne jamais le laisser implicite ;
   - l'ascendance à côté.
5. **L'équipement à porter par palier**, pour chaque emplacement :
   - plusieurs propositions de bases, **avec images** ;
   - les **lignes à privilégier dans l'ordre**, avec leur valeur atteignable au niveau du palier, préfixe ou suffixe et nom français de l'affixe ;
   - une phrase « à privilégier » par palier.
6. **Un impact chiffré pour chaque proposition** (règle du CLAUDE.md) : DPS, PV et BE, résistances (cap 75 %), et ce qu'on perd.
7. **Ne jamais sauvegarder** (`build_save`) sans son accord explicite. Faire `snapshot_create` avant toute modification.
8. Pour les captures headless, utiliser **Zen**, jamais Brave (`${CLAUDE_SKILL_DIR}/scripts/screenshot.py`).
9. **Chercher le meilleur résultat soi-même**, sans copier les builds existants, et **n'omettre aucune possibilité** : emplacements de joyau (rares, uniques), toutes les gemmes de soutien compatibles, branches de notables, alternatives d'ascendance. Chaque option est chiffrée contre ce qu'elle coûte (points, emplacement de soutien, attributs).
10. **Juger sur le vrai rythme de jeu, pas sur le chiffre de PoB.** Quand une compétence consomme quelque chose ou dépend d'une condition, reconstruire le cycle réel (étape 3 bis). L'utilisateur a repéré lui-même un « DPS réel » faux, multiplié par 3 sans tenir compte du cycle : ne pas reproduire ça.

## Déroulé

0. **Cadrer** avec AskUserQuestion : variante du build, mode (trade ou SSF, softcore ou hardcore), format de sortie. Sur ce projet, la page web est attendue en plus du README.
1. **État de PoB** : `pob_state`. PoB doit être lancé via le raccourci « Path of Building (PoE2) + Claude ». Voir aussi « Pièges rencontrés » plus bas.
2. **Mécaniques 1.0 à vérifier dans les données de PoB**, pas dans les vieux guides : `%APPDATA%\Path of Building Community (PoE2)\Data` (Gems.lua, Skills/*.lua, ModItem.lua, TreeData/1_0/tree.lua). Noter ce que PoB ne modélise pas, et le dire dans le guide. **Méthode** : pour chaque stat d'une gemme active ou de soutien (`Skills/act_*.lua`, `Skills/sup_*.lua`), chercher son nom dans `Data/SkillStatMap.lua` et dans le `statMap` de la gemme. Si on ne la trouve nulle part, PoB l'ignore. Exemples : `hexblast_damage_+%_final_while_curse_is_50%_expired` (bonus de mi-durée d'Hexblast) et `support_impending_doom_curse_duration_+%_final` (−60 % de durée d'Imminent Doom).
   - Vérifier aussi les conditions réglables dans `Modules/ConfigOptions.lua`. Par exemple `multiplierCurseExpiredOnEnemy` = 50 active les nœuds « si 50 % de la durée de la malédiction est écoulée ». Les mettre dans le `config` des paliers concernés.
3. **Arbre final** : le concevoir dans PoB (`tree_search`, `tree_path_to`, `tree_allocate`), puis lire la liste des nœuds (`tree_get`). Elle devient `endgameNodes` dans la config. Choisir les 4 notables d'ascendance (8 points).
3 bis. **Optimiser sur la vraie métrique.**
   - Définir comment le build joue réellement : contre un boss et contre des packs. Si le « TotalDPS » de PoB ne correspond pas à ce rythme (compétence qui consomme une malédiction ou des charges, temps d'attente, sort de remplissage), reconstruire le cycle à partir des valeurs de PoB. Exemple : `${CLAUDE_SKILL_DIR}/scripts/cycle_dps.py` (Hexblast : malédiction → attente de la mi-durée en lançant Essence Drain → détonation). Lire chaque valeur avec `main_skill_set` (groupe, `activeSkill`, `statSet`) puis `stats_get` : AverageHit, Speed, CurseDelay, Duration, TotalDotDPS.
   - Passer en revue **toutes** les gemmes de soutien compatibles (`requireSkillTypes` dans `sup_*.lua`). Chercher en particulier celles qui changent le rythme (durée, délai, déclenchement), pas seulement les « more damage ».
   - Mesurer chaque branche de l'arbre : retirer le notable (`build_simulate removeNodes`) et passer le résultat dans la métrique réelle. Ajouter les **emplacements de joyau** proches (coût en points, puis gain avec des joyaux rares plausibles, mesuré dans une variante importée).
   - Présenter les options avec ce qu'on gagne et ce qu'on perd, et dire ce qui reste estimé.
3 ter. **Refonte, Mana, budgets et boss.**
   - L'arbre de leveling emboîté n'est pas forcément le meilleur à haut niveau. Chercher aussi un arbre **à partir de zéro** au niveau final, puis le comparer. S'il gagne nettement, l'ajouter comme étape de refonte : `nodes` (liste complète des nœuds hors ascendance) et `attrNodes` (`{"id": "str"}`) dans le palier. `make_build.py` vérifie qu'il est relié et dans le budget, et la page montre les nœuds à rendre. Exclure les nœuds `unlockConstraint` (réservés à une autre ascendance) et « Mastery ».
   - Donner le DPS **sur 60 s, Mana compris** (réserve + fiole + régénération), pas seulement en pointe.
   - Proposer **trois budgets** (petit jusqu'aux cartes, moyen, haut) avec des affixes réels de `ModItem.lua`, et revérifier que l'arbre reste le meilleur avec chaque équipement.
   - Répondre à « est-ce viable contre les boss ? » : durée du combat, et réserve (BE + Vie libre) contre les plus gros coups mesurés. PV des boss : `scripts/boss_life.py` (niveau × multiplicateur × 29 pour un unique), jamais les chiffres ronds des guides. Les `BossSkills.lua` de PoB viennent de PoE 1 : ne pas s'en servir. Dire ce qui n'est pas confirmé pour la version actuelle.
3 quater. **Contrôle d'exhaustivité, avant d'annoncer un résultat « au maximum ».** Lancer des sous-agents indépendants, un par domaine (objets et onctions ; gemmes, soutiens et Esprit ; arbre, joyaux, ascendance et sets d'arme ; survie, quêtes et boss), puis un relecteur hostile sur le résultat. Vérifier chaque trouvaille dans les données avant de la retenir. Oublis déjà commis, à contrôler à chaque build :
   - récompenses de quête à choix (`Data/QuestRewards.lua`, « Nothing » par défaut dans PoB) ; Esprit libre ; onction ; 5e soutien ;
   - types exigés par les soutiens (`make_build.py` les contrôle, PoB non) et attributs cumulés des soutiens (+5 chacun, PoB renvoie 0) ;
   - bonus « d'un objet équipé » : PoB les additionne aux autres %, il ne les multiplie pas, et ils valent 0 avec un panier en lignes globales ;
   - nœuds exclus d'office de la recherche d'arbre, et stats que les regex ne reconnaissent pas ;
   - chaque ligne du panier existe-t-elle encore sur la pièce, et deux lignes de la même pièce ont-elles des familles différentes ? Lire la famille sur poe2db (`gear_data.poe2db_mods`), pas le `group` de PoB : « +sorts de chaos » et « +tous les sorts » sont exclusifs sur une baguette, PoB ne le dit pas ;
   - un état annoncé « permanent » (forme, aura, régénération) l'est-il dès le début du palier, avec un équipement moyen ? Donner le seuil par niveau, la durée en dessous, et le jeu de repli ;
   - nombre de préfixes et suffixes réellement disponibles, et nombre d'emplacements de joyau ;
   - dégâts qui contournent le Bouclier d'énergie : ils fixent un plafond de coup encaissable ;
   - recaler le modèle sur au moins deux builds mesurés dans PoB (écart visé : 5 %).
4. **Écrire la config** `builds/<nom>/config.json`, sur le modèle de `${CLAUDE_SKILL_DIR}/examples/demon-form-hexblast.json` :
   - classe (`className`, qui fixe aussi la variante des nœuds propres à la classe), ascendance, `classStart` (nom tree.lua en majuscules) ;
   - `notablePriority` : ordre de leveling, nom du nœud pour la classe (ex. « Raw Destruction ») ou nom générique (« Raw Power ») ;
   - `attributes` : nœuds d'attribut en Dextérité ou en Force si un soutien le demande (Toucher flétrissant 10 Dex, Durée écourtée II 10 For…) ;
   - les paliers : `title`, `level`, `gemLevel`, `budget` de points, `asc`, `skills` avec un seul `"main": true`, `gear` en mods PoB anglais, `config` en Inputs PoB ;
   - `extraGems` et `extraNodes` : les éléments cités dans le texte, pour leur nom français ;
   - la section `gear` : emplacements, pages poe2db, bases, lignes ordonnées, `implicit_fr`, `focus` par palier.
5. **Générer et vérifier les paliers.** Les scripts se lancent toujours avec `python -I`, et `PYTHONIOENCODING=utf-8` pour l'affichage.
   - `${CLAUDE_SKILL_DIR}/scripts/make_build.py config.json builds/<nom>` produit les fichiers suivants :
     - `build-complet.code` (un set nommé par palier pour l'arbre, les compétences et la config) ;
     - `paliers/palier-N.code` ;
     - `stages.json`.
   - Importer chaque code (`build_import`) puis lire `build_summary`, `stats_get` et `build_issues` avec `act` : Vie, BE, DPS, résistances, régénération nette, Esprit, Mana. Corriger la config puis régénérer.
   - Comparer les variantes avec `build_simulate`, et chiffrer ce qu'on gagne et ce qu'on perd.
6. **Noms français et icônes des gemmes** : `${CLAUDE_SKILL_DIR}/scripts/fetch_fr.py config.json builds/<nom> <scratchpad>/dl_fr` produit `fr.json` et `icones/<gemme>.webp`. Chercher à la main les slugs introuvables.
7. **Arbre interactif** : `${CLAUDE_SKILL_DIR}/scripts/tree_data.py config.json builds/<nom>` produit `arbre.json`. Traduire les lignes listées « À TRADUIRE » dans `${CLAUDE_SKILL_DIR}/assets/fr_stats.json`, avec les tournures du client français, puis relancer. Ce dictionnaire est partagé : il s'enrichit à chaque build.
8. **Équipement** : `${CLAUDE_SKILL_DIR}/scripts/gear_data.py config.json builds/<nom> <scratchpad>/dl_gear` produit `gear.json` et `icones/objets/*.webp`. Relire la sortie : bases cohérentes avec le niveau, lignes pertinentes, aucun texte anglais resté (poe2db laisse parfois « more » ou « of Affliction »).
9. **Page web** :
   - copier `${CLAUDE_SKILL_DIR}/assets/guide-reference.html` vers `builds/<nom>/guide.src.html`, puis réécrire tout le contenu propre au build : hero, tableau `S` des paliers (avec les gemmes au format `"clé"` ou `"clé:II"`), `G` (clé d'icône → [FR, EN]), `P` (passif EN → FR), `END`, ascendance, mécaniques, rotation, objets, pièges, amélioration, sources ;
   - garder les marqueurs `%%…%%` et l'appel `gearRender(i)` / `treeUpdate(i)` dans `show(i)` ;
   - lancer `${CLAUDE_SKILL_DIR}/scripts/assemble_page.py builds/<nom>/guide.src.html builds/<nom>`, qui produit `guide.html`. Le code PoB est injecté depuis le fichier, jamais recopié à la main ;
   - vérifier avec `${CLAUDE_SKILL_DIR}/scripts/screenshot.py guide.html shot.png palier-N y0 y1`, lire l'image, puis supprimer la capture ;
   - suivre le guide `mcp__claude-artifacts__guide`, topics pages et design, avant la 1re publication de la session.
10. **Publier** avec `publish_files` : `index.html` plus **toutes** les images en chemins relatifs (`icones/...`, `icones/objets/...`).
    - La CSP de l'artifact bloque les images distantes : il faut publier les fichiers.
    - Pour republier : `base_version` et `shared_live` doivent correspondre à la valeur actuelle. L'utilisateur a pu partager la page avec son organisation entre-temps : l'erreur 422 indique la bonne valeur.
11. **Clôture** :
    - mettre à jour le README du build : le guide, le glossaire, et la section **Historique** datée ;
    - mettre à jour la mémoire du build ;
    - proposer de sauvegarder dans PoB, sans le faire sans accord.

## Pièges rencontrés (et parades)

- **Conseils de vieux guides** (« le moins de PV possible », etc.) : la mécanique a pu changer depuis. Vérifier la stat actuelle dans `Data/Skills/*.lua` de PoB et l'historique des versions (poe2wiki), et le dire dans le guide quand un mythe circule. Exemple : la perte de Vie de la Forme démoniaque valait 0,5 % de la Vie max par cumul en 0.1, elle est fixe depuis la 0.2.0.

- **Outils d'objets du MCP cassés avec PoB 0.26** (`item_parse` et `item_add` plantent avec « Extra argument passed to new() »). L'équipement cible est modélisé par un `<CustomModifierBlock title="Equipement cible" enabled="true">` dans chaque ConfigSet. L'ancien `<Input name="customMods">` n'est pas appliqué à l'import.
- **Aucun outil de set dans le MCP** : on génère un XML multi-sets et on l'importe par code (`build_import`). Format du code : base64url(zlib(xml)).
- **`mainSocketGroup`** = index du groupe principal dans la liste des compétences. Marquer `"main": true`.
- **Nœuds d'attribut** : par défaut, PoB les met en Force. `AttributeOverride` règle le reste en Intelligence, avec N nœuds en Dextérité ou en Force si une gemme le demande (`attributes` dans la config). Vérifier avec `build_issues` (« Str requirement not met »).
- **Nœuds propres à la classe** (`isSwitchable` + `options` dans tree.lua) : pour la Sorcière, Raw Power devient **Raw Destruction** et Principal Infusion devient **Entropy** (20 % de dégâts de chaos, 18 % de durée, au lieu de stats d'infusion élémentaire). Il y en a 23. `pob_data.set_class()` applique la variante : c'est elle qu'on voit en jeu, il faut donc afficher son nom FR et ses stats. Ne jamais juger un nœud sur sa version générique.
- **Gemmes de soutien : une seule copie de chacune sur tout le personnage**, et chaque rang n'apparaît qu'à partir d'un niveau (rang 2 ≈ 16, 3 ≈ 33, 4 ≈ 45, 5 ≈ 55 : `pob_data.SUPPORT_TIER_LEVEL`). PoB ne vérifie ni l'un ni l'autre. `make_build.py` refuse une config qui enfreint ces règles.
- **Le DPS de PoB n'est pas le DPS en jeu** pour une détonation : il suppose qu'on la spamme. Voir l'étape 3 bis.
- **`build_simulate`** : `equip` échoue (« no items could be parsed ») et `config: {customMods}` est ignoré. Pour tester des joyaux ou objets, générer une variante XML et l'importer. `config_set` fonctionne, mais `build_import` remet la config du code : refaire `config_set` après chaque import.
- **Niveau de gemme** : il est plafonné par le niveau du perso (`pob_data.GEM_LEVEL_REQ`, par exemple gemme 11 au niveau 41, 12 au niveau 46). `make_build.py` avertit en cas de dépassement.
- **Budget de points** : un palier peut rester sous son budget si le notable suivant est trop loin. L'algorithme glouton prend le premier notable abordable, dans l'ordre de priorité.
- **Pénalités de résistances** : −50 % en fin d'acte 6, à vérifier avec `build_issues act=6`.
- **Hook** : Read et Write sont limités aux dossiers du projet. Le scratchpad n'est accessible que par Bash : y garder les téléchargements, et copier dans le projet ce qu'il faut lire.
- **Données téléchargées** : un dossier neuf pour chaque lot, et jamais d'exécution de code depuis ces dossiers.
- **Bash** : ne jamais laisser un `cat > fichier` sans heredoc, il attend l'entrée et bloque la commande.
- **Node absent** : la page se vérifie par capture Zen, pas avec `node -e`.
- **Accents illisibles dans la console** : c'est un problème d'affichage seulement, les fichiers sont bien en UTF-8. Exporter `PYTHONIOENCODING=utf-8`.
- **Brave** : ne plus l'utiliser. Zen en headless prend un profil jetable avec `-no-remote`, pour ne pas toucher à la session ouverte de l'utilisateur.
- **poe2db** :
  - nom FR = `og:title`, stats FR = `og:description` ;
  - icône de gemme = 1er lien `.../skillicons/....webp` ;
  - image de base = `og:image` ;
  - affixes = JSON `{"Name","Level","ModGenerationTypeID"(1 préfixe, 2 suffixe),"ModFamilyList","str"}` dans les pages de catégorie (Helmets_int, Body_Armours_int, Gloves_int, Boots_int, Foci, Wands, Belts, Amulets, Rings…) ;
  - certains noms n'existent pas (quête « Goddess of Justice ») : décrire la récompense plutôt qu'inventer un nom.
- **Texte français des affixes** : le jeu écrit « X de Vie Régénérée par seconde », et pas « Régénération de Vie par seconde ». Toujours reprendre le texte de poe2db.

## Ce que doit contenir la page (checklist)

- **Hero** : titre, identité du build, tags, et un graphique de la métrique clé par palier (ici la régénération nette en forme).
- **Navigation collante** : Progression, Équipement, Arbre, Ascendance, Mécaniques, Rotation et gemmes, Budgets et boss, Objets, Pièges, Améliorer, Code PoB.
- **Frise des paliers** en onglets (hash `#palier-N`). Pour chaque palier :
  - KPIs PoB ;
  - passifs FR + EN ;
  - note de décision ;
  - « À retenir » ;
  - gemmes avec icônes ;
  - puis **Équipement à porter** et **Arbre de passifs**, synchronisés avec le palier.
- **Ascendance** : 4 cartes dans l'ordre, et l'alternative chiffrée.
- **Mécaniques 1.0** : tableau mécanique / valeur PoB / conséquence.
- **Rotation**, gemmes endgame, priorités d'objets, pièges, amélioration continue.
- **Code PoB complet**, avec bouton Copier.
- **Pied de page** : limites (ce que PoB ne modélise pas, ce qui est estimé) et sources (poe2db fr, PoB, guides 1.0).
- **Style** : thème sombre « braise » (Cinzel + Alegreya Sans), thème clair via `prefers-color-scheme`, tableaux empilés sur mobile, cibles tactiles d'au moins 44 px.

## Fichiers du skill

- `${CLAUDE_SKILL_DIR}/scripts/pob_data.py` : bibliothèque qui lit Gems.lua et tree.lua (positions comme PassiveTree.lua) et calcule les chemins (Steiner glouton).
- `${CLAUDE_SKILL_DIR}/scripts/make_build.py` : config → codes PoB par palier, code complet, `stages.json`.
- `${CLAUDE_SKILL_DIR}/scripts/fetch_fr.py` : noms FR (gemmes, passifs) et icônes des gemmes.
- `${CLAUDE_SKILL_DIR}/scripts/tree_data.py` : `arbre.json` pour la visionneuse.
- `${CLAUDE_SKILL_DIR}/scripts/gear_data.py` : `gear.json` et images des bases.
- `${CLAUDE_SKILL_DIR}/scripts/assemble_page.py` : source à marqueurs → `guide.html`.
- `${CLAUDE_SKILL_DIR}/scripts/screenshot.py` : capture headless avec Zen.
- `${CLAUDE_SKILL_DIR}/scripts/cycle_dps.py` : DPS réel d'une rotation malédiction → détonation, à partir des valeurs de PoB (modèle à adapter au build).
- `${CLAUDE_SKILL_DIR}/assets/guide-reference.html` : page de référence (le contenu Demon Form est à remplacer).
- `${CLAUDE_SKILL_DIR}/assets/tree-viewer.*` et `${CLAUDE_SKILL_DIR}/assets/gear-viewer.*` : composants réutilisés tels quels.
- `${CLAUDE_SKILL_DIR}/assets/fr_stats.json` : traductions FR partagées des petits nœuds.
- `${CLAUDE_SKILL_DIR}/examples/demon-form-hexblast.json` : config complète d'exemple.

Le pipeline a été validé sur l'exemple : `make_build.py` et `assemble_page.py` régénèrent le build et la page publiés.
