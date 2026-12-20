---
name: poe2-build-guide
description: Conçoit et rédige un guide de build Path of Exile 2 complet en français, pour n'importe quelle classe, ascendance ou compétence, de l'acte 1 à l'endgame. Livre une progression rapide et sûre par paliers vérifiés dans PoB via le MCP pob (arbres emboîtés, compétence de transition si besoin, refonte éventuelle à haut niveau), l'équipement à chercher à chaque palier, trois budgets (petit, moyen, haut) jugés contre les boss, les codes PoB, un README et une page web (icônes de gemmes, arbre interactif, bases illustrées). À utiliser dès que l'utilisateur veut un nouveau build PoE2, un plan de leveling, savoir si un build est viable, ou un guide « comme celui du Demon Form ».
---

# Guide de build PoE2

Tous les fichiers du skill sont dans `${CLAUDE_SKILL_DIR}` (scripts, assets, exemple). Lancer les scripts avec leur chemin complet.

Le skill sert à **n'importe quel build** : la compétence, la classe et l'ascendance viennent de l'utilisateur. Un exemple complet est fourni, une Infernaliste en Forme démoniaque avec Explosion calamiteuse (Hexblast). Il montre le niveau de détail attendu. Ce n'est pas un modèle de build à recopier :
- `${CLAUDE_SKILL_DIR}/assets/guide-reference.html` : la page de référence, avec ses marqueurs. Si le projet contient `builds/demon-form-hexblast/`, lire aussi son README et son `guide.src.html` ;
- `${CLAUDE_SKILL_DIR}/examples/demon-form-hexblast.json` : la config qui pilote tous les scripts.

Les exemples cités plus bas (Hexblast, Forme démoniaque, Sorcière) illustrent des pièges réels. Ils sont à transposer à la mécanique du build en cours.

## Ce que l'utilisateur attend (à respecter pour tout build)

1. **Le jeu est en français.** Partout, utiliser les noms officiels français : gemmes, passifs, ascendance, uniques, bases, affixes, zones, épreuves. Le nom anglais figure en petit, seulement pour chercher dans PoB, qui n'existe qu'en anglais. Source des noms : poe2db.tw/fr, jamais une traduction inventée. Le README contient un glossaire FR ↔ EN.
2. **Une progression rapide, stable et fiable**, acte par acte, jusqu'à l'objectif du build, puis une amélioration continue. Pour chaque palier, donner :
   - les passifs dans l'ordre ;
   - les gemmes et leurs liens ;
   - l'ascendance ;
   - les objets à chercher ;
   - les décisions à prendre ;
   - les chiffres PoB.
   Les paliers se règlent sur le **niveau**, pas sur l'acte : un joueur peut avoir 5 à 10 niveaux d'avance. Le dire dans le guide (« passe au palier suivant dès que tu as les points »).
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
   - une phrase « à privilégier » par palier ;
   - les uniques abordables qui changent vraiment le leveling.
6. **Trois budgets** : petit (ce qu'on trouve ou achète pour presque rien, jusqu'aux cartes), moyen et haut. Chacun avec des affixes réels, son DPS et sa survie, et un verdict contre les boss finaux.
7. **Un impact chiffré pour chaque proposition** (règle du CLAUDE.md) : DPS, PV et BE, résistances (cap 75 %), et ce qu'on perd.
8. **Ne jamais sauvegarder** (`build_save`) sans son accord explicite. Faire `snapshot_create` avant toute modification.
9. Pour les captures headless, utiliser **Zen**, jamais Brave (`${CLAUDE_SKILL_DIR}/scripts/screenshot.py`).
10. **Chercher le meilleur résultat soi-même**, sans copier les builds existants, et **n'omettre aucune possibilité** : emplacements de joyau (rares, uniques), toutes les gemmes de soutien compatibles, branches de notables, alternatives d'ascendance, sets d'arme, onction. Chaque option est chiffrée contre ce qu'elle coûte (points, emplacement de soutien, attributs).
11. **Juger sur le vrai rythme de jeu, pas sur le chiffre de PoB.** Quand une compétence consomme quelque chose ou dépend d'une condition, reconstruire le cycle réel (étape 4). L'utilisateur a repéré lui-même un « DPS réel » faux, multiplié par 3 sans tenir compte du cycle : ne pas reproduire ça.
12. **Ne rien annoncer de permanent ou de viable sans le vérifier.** L'utilisateur veut savoir tôt si le build tiendra en fin de jeu, pas le découvrir devant le boss final.

## Déroulé

0. **Cadrer** avec AskUserQuestion, en ne posant que les questions dont la réponse change le build :
   - la compétence ou mécanique visée, la classe et l'ascendance (proposer les ascendances compatibles si l'utilisateur ne sait pas) ;
   - le mode : trade ou SSF, softcore ou hardcore ;
   - la priorité : boss, vitesse en cartes, solidité ;
   - le budget visé ;
   - le format de sortie. Sur ce projet, la page web est attendue en plus du README.
   Si un personnage existe déjà sur le compte, l'importer (`characters_list` puis `character_import`) pour partir de son niveau, de son arbre et de son équipement réels.
1. **État de PoB** : `pob_state`. PoB doit être lancé via le raccourci « Path of Building (PoE2) + Claude ». Voir aussi « Pièges rencontrés » plus bas.
2. **Mécaniques 1.0 à vérifier dans les données de PoB**, pas dans les vieux guides : `%APPDATA%\Path of Building Community (PoE2)\Data` (Gems.lua, Skills/*.lua, ModItem.lua, TreeData/1_0/tree.lua, QuestRewards.lua). Noter ce que PoB ne modélise pas, et le dire dans le guide.
   - **Méthode** : pour chaque stat d'une gemme active ou de soutien (`Skills/act_*.lua`, `Skills/sup_*.lua`), chercher son nom dans `Data/SkillStatMap.lua` et dans le `statMap` de la gemme. Si on ne la trouve nulle part, PoB l'ignore. Exemples : `hexblast_damage_+%_final_while_curse_is_50%_expired` (bonus de mi-durée d'Hexblast) et `support_impending_doom_curse_duration_+%_final` (−60 % de durée d'Imminent Doom).
   - Vérifier aussi les conditions réglables dans `Modules/ConfigOptions.lua` (par exemple `multiplierCurseExpiredOnEnemy`) et les mettre dans le `config` des paliers concernés.
   - Lister ce que la mécanique cible exige pour fonctionner : coût en Esprit, coût ou perte de Vie, de Mana ou de charges, conditions, gemmes disponibles seulement à partir d'un niveau.
3. **Arbre final** : le concevoir dans PoB (`tree_search`, `tree_path_to`, `tree_allocate`), puis lire la liste des nœuds (`tree_get`). Elle devient `endgameNodes` dans la config. Choisir les 4 notables d'ascendance (8 points) et chiffrer l'alternative.
4. **Optimiser sur la vraie métrique.**
   - Définir comment le build joue réellement : contre un boss et contre des packs. Si le « TotalDPS » de PoB ne correspond pas à ce rythme (compétence qui consomme une malédiction ou des charges, temps d'attente, sort de remplissage, compétence déclenchée, totems ou créatures), reconstruire le cycle à partir des valeurs de PoB. Lire chaque valeur avec `main_skill_set` (groupe, `activeSkill`, `statSet`) puis `stats_get` : AverageHit, Speed, Duration, TotalDotDPS… `${CLAUDE_SKILL_DIR}/scripts/cycle_dps.py` est un exemple de modèle (malédiction, attente, détonation) : en écrire un adapté au build quand il le faut.
   - Passer en revue **toutes** les gemmes de soutien compatibles (`requireSkillTypes` dans `sup_*.lua`). Chercher en particulier celles qui changent le rythme (durée, délai, déclenchement), pas seulement les « more damage ».
   - Mesurer chaque branche de l'arbre : retirer le notable (`build_simulate removeNodes`) et passer le résultat dans la métrique réelle. Ajouter les **emplacements de joyau** proches (coût en points, puis gain avec des joyaux rares plausibles, mesuré dans une variante importée).
   - Présenter les options avec ce qu'on gagne et ce qu'on perd, et dire ce qui reste estimé.
5. **Progression rapide et compétence de transition.**
   - Viser la mécanique cible dès qu'elle est jouable, mais vérifier à chaque palier qu'elle l'est vraiment avec un équipement moyen : dégâts suffisants pour l'acte, Mana ou Esprit tenables, état « permanent » réellement permanent.
   - Si elle ne l'est pas encore, proposer une **compétence ou une configuration de transition** plus sûre (souvent la gemme de départ de l'arme ou un sort qui monte bien), chiffrée contre la cible, avec le **seuil précis** où basculer (niveau, nœud ou objet). Décrire le jeu de repli quand la mécanique cible s'arrête (sortir de la forme, recharger, etc.).
   - Placer tôt ce qui accélère le leveling : vitesse de déplacement sur les bottes, résistances qui suivent les pénalités d'acte, récompenses de quête à choix, gemmes de soutien qui élargissent la zone pour le nettoyage.
   - Donner le DPS et l'EHP de chaque palier contre les **PV des boss de l'acte** (`${CLAUDE_SKILL_DIR}/scripts/boss_life.py`), et la durée de combat qui en découle.
6. **Refonte possible (« reroll » partiel) au niveau final.**
   - L'arbre de leveling emboîté n'est pas forcément le meilleur à haut niveau. Chercher aussi un arbre **à partir de zéro** au niveau final, puis le comparer.
   - S'il gagne nettement, l'ajouter comme étape de refonte : `nodes` (liste complète des nœuds hors ascendance) et `attrNodes` (`{"id": "str"}`) dans le palier. `make_build.py` vérifie qu'il est relié et dans le budget, et la page montre les nœuds à rendre. Exclure les nœuds `unlockConstraint` (réservés à une autre ascendance) et « Mastery ».
   - Dire combien de points sont rendus, ce que la refonte coûte en jeu, et ce qu'elle rapporte.
7. **Budgets, Mana et boss.**
   - Donner le DPS **sur 60 s, ressources comprises** (réserve, fiole, régénération de Mana ou de Vie), pas seulement en pointe.
   - Construire les **trois budgets** avec des affixes réels de `ModItem.lua`, et revérifier que l'arbre reste le meilleur avec chaque équipement.
   - Répondre à « est-ce viable contre les boss finaux ? » : durée du combat, réserve (Vie + BE libres) contre les plus gros coups mesurés. Les PV des boss se calculent avec `boss_life.py` (niveau × multiplicateur × 29 pour un unique), jamais avec les chiffres ronds des guides. Les `BossSkills.lua` de PoB viennent de PoE 1 : ne pas s'en servir. Régler la cible avec `config_set {"enemyIsBoss":"Pinnacle"}` et dire ce qui n'est pas confirmé pour la version actuelle.
   - **Comparer à d'autres builds 1.0 réels** pour situer le résultat. Importer des codes récents (`build_import` avec un lien pobb.in, poe.ninja ou Maxroll, sources listées sur poebuilds.cc), vérifier `treeVersion="1_0"`, écarter les builds aux objets « legacy », les passer au même boss et lire DPS, Vie, BE et coups max. Préciser que leur équipement est réel et que le FullDPS de PoB additionne plusieurs compétences.
   - Si le build ne tient pas en fin de jeu même en budget haut, le dire franchement et proposer la variante ou l'ascendance qui le sauve.
8. **Contrôle d'exhaustivité, avant d'annoncer un résultat « au maximum ».** Lancer des sous-agents indépendants, un par domaine (objets et onctions ; gemmes, soutiens et Esprit ; arbre, joyaux, ascendance et sets d'arme ; survie, quêtes et boss), puis un relecteur hostile sur le résultat. Vérifier chaque trouvaille dans les données avant de la retenir. Oublis déjà commis, à contrôler à chaque build :
   - récompenses de quête à choix (`Data/QuestRewards.lua`, « Nothing » par défaut dans PoB) ; Esprit libre ; onction ; 5e soutien ;
   - types exigés par les soutiens (`make_build.py` les contrôle, PoB non) et attributs cumulés des soutiens (+5 chacun, PoB renvoie 0) ;
   - bonus « d'un objet équipé » : PoB les additionne aux autres %, il ne les multiplie pas, et ils valent 0 avec un panier en lignes globales ;
   - nœuds exclus d'office de la recherche d'arbre, et stats que les regex ne reconnaissent pas ;
   - chaque ligne du panier existe-t-elle encore sur la pièce, et deux lignes de la même pièce ont-elles des familles différentes ? Lire la famille sur poe2db (`gear_data.poe2db_mods`), pas le `group` de PoB. Exemple : « +sorts de chaos » et « +tous les sorts » sont exclusifs sur une baguette, PoB ne le dit pas ;
   - un état annoncé « permanent » (forme, aura, régénération, charges) l'est-il dès le début du palier, avec un équipement moyen ? Donner le seuil par niveau, la durée en dessous, et le jeu de repli ;
   - nombre de préfixes et suffixes réellement disponibles, et nombre d'emplacements de joyau ;
   - dégâts qui contournent le Bouclier d'énergie : ils fixent un plafond de coup encaissable ;
   - recaler le modèle sur au moins deux builds mesurés dans PoB (écart visé : 5 %).
9. **Écrire la config** `builds/<nom>/config.json`, sur le modèle de `${CLAUDE_SKILL_DIR}/examples/demon-form-hexblast.json` :
   - classe (`className`, qui fixe aussi la variante des nœuds propres à la classe), ascendance (`ascendClassName`), `classStart` (nom tree.lua en majuscules), et leurs noms français (`classFr`, `ascendFr`) pour la page ;
   - `notablePriority` : ordre de leveling, nom du nœud pour la classe ou nom générique ;
   - `attributes` : attribut par défaut des nœuds « +5 », et nombre de nœuds dans les autres attributs si une gemme le demande ;
   - les paliers : `title`, `level`, `gemLevel`, `budget` de points, `asc`, `skills` avec un seul `"main": true`, `gear` en mods PoB anglais, `config` en Inputs PoB ;
   - `extraGems` et `extraNodes` : les éléments cités dans le texte, pour leur nom français ;
   - la section `gear` : emplacements, pages poe2db, bases, lignes ordonnées, `implicit_fr`, `focus` par palier.
10. **Générer et vérifier les paliers.** Les scripts se lancent toujours avec `python -I`, et `PYTHONIOENCODING=utf-8` pour l'affichage.
    - `${CLAUDE_SKILL_DIR}/scripts/make_build.py config.json builds/<nom>` produit les fichiers suivants :
      - `build-complet.code` (un set nommé par palier pour l'arbre, les compétences et la config) ;
      - `paliers/palier-N.code` ;
      - `stages.json`.
    - Importer chaque code (`build_import`) puis lire `build_summary`, `stats_get` et `build_issues` avec `act` : Vie, BE, DPS, résistances, régénération nette, Esprit, Mana. Corriger la config puis régénérer.
    - Comparer les variantes avec `build_simulate`, et chiffrer ce qu'on gagne et ce qu'on perd.
11. **Noms français et icônes des gemmes** : `${CLAUDE_SKILL_DIR}/scripts/fetch_fr.py config.json builds/<nom> <scratchpad>/dl_fr` produit `fr.json` et `icones/<gemme>.webp`. Chercher à la main les slugs introuvables.
12. **Arbre interactif** : `${CLAUDE_SKILL_DIR}/scripts/tree_data.py config.json builds/<nom>` produit `arbre.json`. Traduire les lignes listées « À TRADUIRE » dans `${CLAUDE_SKILL_DIR}/assets/fr_stats.json`, avec les tournures du client français, puis relancer. Ce dictionnaire est partagé : il s'enrichit à chaque build.
13. **Équipement** : `${CLAUDE_SKILL_DIR}/scripts/gear_data.py config.json builds/<nom> <scratchpad>/dl_gear` produit `gear.json` et `icones/objets/*.webp`. Relire la sortie : bases cohérentes avec le niveau et l'attribut de la classe, lignes pertinentes, aucun texte anglais resté (poe2db laisse parfois « more » ou « of Affliction »).
14. **Page web** :
    - copier `${CLAUDE_SKILL_DIR}/assets/guide-reference.html` vers `builds/<nom>/guide.src.html`, puis réécrire **tout** le contenu propre au build : hero, graphique de la métrique clé, tableau `S` des paliers (avec les gemmes au format `"clé"` ou `"clé:II"`), `G` (clé d'icône → [FR, EN]), `P` (passif EN → FR), `END`, ascendance, mécaniques, rotation, objets, budgets et boss, pièges, amélioration, sources. Il ne doit rester aucune mention de l'exemple ;
    - garder les marqueurs `%%…%%` et l'appel `gearRender(i)` / `treeUpdate(i)` dans `show(i)` ;
    - lancer `${CLAUDE_SKILL_DIR}/scripts/assemble_page.py builds/<nom>/guide.src.html builds/<nom>`, qui produit `guide.html`. Le code PoB est injecté depuis le fichier, jamais recopié à la main ;
    - vérifier avec `${CLAUDE_SKILL_DIR}/scripts/screenshot.py guide.html shot.png palier-N y0 y1`, lire l'image, puis supprimer la capture ;
    - suivre le guide `mcp__claude-artifacts__guide`, topics pages et design, avant la 1re publication de la session.
15. **Publier** avec `publish_files` : `index.html` plus **toutes** les images en chemins relatifs (`icones/...`, `icones/objets/...`).
    - La CSP de l'artifact bloque les images distantes : il faut publier les fichiers.
    - Pour republier : `base_version` et `shared_live` doivent correspondre à la valeur actuelle. L'utilisateur a pu partager la page avec son organisation entre-temps : l'erreur 422 indique la bonne valeur.
16. **Clôture** :
    - mettre à jour le README du build : le guide, le glossaire, et la section **Historique** datée ;
    - mettre à jour la mémoire du build ;
    - proposer de sauvegarder dans PoB, sans le faire sans accord.

## Pièges rencontrés (et parades)

- **Conseils de vieux guides** (« le moins de PV possible », etc.) : la mécanique a pu changer depuis. Vérifier la stat actuelle dans `Data/Skills/*.lua` de PoB et l'historique des versions (poe2wiki), et le dire dans le guide quand un mythe circule. Exemple : la perte de Vie de la Forme démoniaque valait 0,5 % de la Vie max par cumul en 0.1, elle est fixe depuis la 0.2.0.
- **Outils d'objets du MCP cassés avec PoB 0.26** (`item_parse` et `item_add` plantent avec « Extra argument passed to new() »). L'équipement cible est modélisé par un `<CustomModifierBlock title="Equipement cible" enabled="true">` dans chaque ConfigSet. L'ancien `<Input name="customMods">` n'est pas appliqué à l'import.
- **Aucun outil de set dans le MCP** : on génère un XML multi-sets et on l'importe par code (`build_import`). Format du code : base64url(zlib(xml)).
- **`mainSocketGroup`** = index du groupe principal dans la liste des compétences. Marquer `"main": true`.
- **Nœuds d'attribut** : par défaut, PoB les met en Force. `AttributeOverride` règle le reste dans l'attribut par défaut de la config, avec N nœuds dans les autres si une gemme le demande (`attributes`). Vérifier avec `build_issues` (« Str requirement not met »).
- **Nœuds propres à la classe** (`isSwitchable` + `options` dans tree.lua) : 23 nœuds changent de nom et de stats selon la classe. Exemple pour la Sorcière : Raw Power devient **Raw Destruction**, Principal Infusion devient **Entropy**. `pob_data.set_class()` applique la variante : c'est elle qu'on voit en jeu, il faut donc afficher son nom FR et ses stats. Ne jamais juger un nœud sur sa version générique.
- **Gemmes de soutien : une seule copie de chacune sur tout le personnage**, et chaque rang n'apparaît qu'à partir d'un niveau (rang 2 ≈ 16, 3 ≈ 33, 4 ≈ 45, 5 ≈ 55 : `pob_data.SUPPORT_TIER_LEVEL`). PoB ne vérifie ni l'un ni l'autre. `make_build.py` refuse une config qui enfreint ces règles.
- **Le DPS de PoB n'est pas le DPS en jeu** pour une compétence qui consomme ou attend quelque chose : il suppose qu'on la lance en boucle. Voir l'étape 4.
- **FullDPS des builds importés** : il additionne plusieurs compétences et leurs compteurs (ex. 6 paratonnerres). C'est un plafond, pas un DPS tenu.
- **`build_simulate`** : `equip` échoue (« no items could be parsed ») et `config: {customMods}` est ignoré. Pour tester des joyaux ou objets, générer une variante XML et l'importer. `config_set` fonctionne, mais `build_import` remet la config du code : refaire `config_set` après chaque import.
- **Import de personnage** : les quêtes ne sont pas cochées, l'Esprit peut donc paraître négatif. Passer `act` à `build_issues` pour appliquer pénalités et récompenses.
- **Niveau de gemme** : il est plafonné par le niveau du perso (`pob_data.GEM_LEVEL_REQ`, par exemple gemme 11 au niveau 41, 12 au niveau 46). `make_build.py` avertit en cas de dépassement.
- **Budget de points** : un palier peut rester sous son budget si le notable suivant est trop loin. L'algorithme glouton prend le premier notable abordable, dans l'ordre de priorité.
- **Pénalités de résistances** : −50 % en fin d'acte 6, à vérifier avec `build_issues act=6`.
- **Sites refusés** : PoB Archives, Mobalytics, poe.ninja (listes), Reddit et le forum officiel renvoient 403 aux lectures automatiques. Ne pas contourner, passer par poebuilds.cc et les liens pobb.in / poe.ninja / Maxroll. Les codes PoB de Maxroll sont souvent périmés (arbre 0_x).
- **Hook** : Read et Write peuvent être limités aux dossiers du projet. Le scratchpad n'est alors accessible que par Bash : y garder les téléchargements, et copier dans le projet ce qu'il faut lire.
- **Données téléchargées** : un dossier neuf pour chaque lot, et jamais d'exécution de code depuis ces dossiers.
- **Bash** : ne jamais laisser un `cat > fichier` sans heredoc, il attend l'entrée et bloque la commande.
- **Node absent** : la page se vérifie par capture Zen, pas avec `node -e`.
- **Accents illisibles dans la console** : c'est un problème d'affichage seulement, les fichiers sont bien en UTF-8. Exporter `PYTHONIOENCODING=utf-8`.
- **Brave** : ne plus l'utiliser. Zen en headless prend un profil jetable avec `-no-remote`, pour ne pas toucher à la session ouverte de l'utilisateur.
- **poe2db** :
  - nom FR = `og:title`, stats FR = `og:description` ;
  - icône de gemme = 1er lien `.../skillicons/....webp` ;
  - image de base = `og:image` ;
  - affixes = JSON `{"Name","Level","ModGenerationTypeID"(1 préfixe, 2 suffixe),"ModFamilyList","str"}` dans les pages de catégorie (Helmets_int, Body_Armours_str, Gloves_dex, Boots_int, Foci, Wands, Bows, Belts, Amulets, Rings…) ;
  - certains noms n'existent pas (quête « Goddess of Justice ») : décrire la récompense plutôt qu'inventer un nom.
- **Texte français des affixes** : le jeu écrit « X de Vie Régénérée par seconde », et pas « Régénération de Vie par seconde ». Toujours reprendre le texte de poe2db.

## Ce que doit contenir la page (checklist)

- **Hero** : titre, identité du build, tags, et un graphique de la métrique clé par palier. Choisir celle qui décide si le build tient : régénération nette pour un état coûteux en Vie, Mana par seconde, DPS contre les PV des boss, EHP…
- **Navigation collante** : Progression, Équipement, Arbre, Ascendance, Mécaniques, Rotation et gemmes, Budgets et boss, Objets, Pièges, Améliorer, Code PoB.
- **Frise des paliers** en onglets (hash `#palier-N`). Pour chaque palier :
  - KPIs PoB ;
  - passifs FR + EN ;
  - note de décision (dont la compétence de transition et le seuil de bascule) ;
  - « À retenir » ;
  - gemmes avec icônes ;
  - puis **Équipement à porter** et **Arbre de passifs**, synchronisés avec le palier.
- **Ascendance** : 4 cartes dans l'ordre, et l'alternative chiffrée.
- **Mécaniques 1.0** : tableau mécanique / valeur PoB / conséquence.
- **Rotation**, gemmes endgame, priorités d'objets, pièges, amélioration continue.
- **Budgets et boss** : les trois budgets, leurs DPS tenus, leur survie, la durée des combats contre les boss finaux, et la comparaison avec d'autres builds.
- **Code PoB complet**, avec bouton Copier.
- **Pied de page** : limites (ce que PoB ne modélise pas, ce qui est estimé) et sources (poe2db fr, PoB, guides 1.0).
- **Style** : thème sombre « braise » (Cinzel + Alegreya Sans), thème clair via `prefers-color-scheme`, tableaux empilés sur mobile, cibles tactiles d'au moins 44 px. Le thème peut s'adapter à la classe.

## Fichiers du skill

- `scripts/pob_data.py` : bibliothèque qui lit Gems.lua et tree.lua (positions comme PassiveTree.lua) et calcule les chemins (Steiner glouton).
- `scripts/make_build.py` : config → codes PoB par palier, code complet, `stages.json`.
- `scripts/fetch_fr.py` : noms FR (gemmes, passifs) et icônes des gemmes.
- `scripts/tree_data.py` : `arbre.json` pour la visionneuse.
- `scripts/gear_data.py` : `gear.json` et images des bases.
- `scripts/assemble_page.py` : source à marqueurs → `guide.html`.
- `scripts/screenshot.py` : capture headless avec Zen.
- `scripts/boss_life.py` : PV des boss depuis les données du jeu.
- `scripts/cycle_dps.py` : exemple de DPS réel d'une rotation malédiction → détonation, à adapter à la mécanique du build.
- `assets/guide-reference.html` : page de référence (le contenu de l'exemple est à remplacer).
- `assets/tree-viewer.*` et `assets/gear-viewer.*` : composants réutilisés tels quels, indépendants de la classe.
- `assets/fr_stats.json` : traductions FR partagées des petits nœuds.
- `examples/demon-form-hexblast.json` : config complète d'exemple.

Le pipeline a été validé sur l'exemple : `make_build.py` et `assemble_page.py` régénèrent le build et la page publiés.
