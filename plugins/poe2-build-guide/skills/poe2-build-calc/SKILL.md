---
name: poe2-build-calc
description: Calcule et optimise un build Path of Exile 2 dans Path of Building via le MCP pob, pour n'importe quelle classe, ascendance ou compétence. Produit une progression rapide par paliers emboîtés (gemmes, soutiens, passifs, ascendance, objets par palier), une compétence de transition si besoin, une refonte éventuelle à haut niveau, trois budgets (petit, moyen, haut) jugés contre les boss et comparés à d'autres builds 1.0, puis la config et les codes PoB. À utiliser pour concevoir un nouveau build, vérifier qu'un build est viable, l'optimiser, ou analyser un personnage importé. Le rendu en guide et en page web se fait ensuite avec le skill poe2-build-guide.
---

# Calcul d'un build PoE2

Ce skill fait la **partie calcul** : concevoir le build, le vérifier dans PoB et produire la config qui pilote tout le reste. Le guide écrit et la page web sont faits ensuite par le skill **poe2-build-guide** (installé à côté, dans `${CLAUDE_SKILL_DIR}/../poe2-build-guide`).

Tous les fichiers du skill sont dans `${CLAUDE_SKILL_DIR}`. Lancer les scripts avec leur chemin complet, toujours avec `python -I`, et `PYTHONIOENCODING=utf-8` pour l'affichage.

Un exemple complet est fourni, une Infernaliste en Forme démoniaque avec Explosion calamiteuse (Hexblast) : `${CLAUDE_SKILL_DIR}/examples/demon-form-hexblast.json`. Il montre le niveau de détail attendu. Ce n'est pas un modèle de build. Les exemples cités plus bas illustrent des pièges réels, à transposer à la mécanique du build en cours.

## Ce que l'utilisateur attend (à respecter pour tout build)

1. **Une progression rapide, stable et fiable**, palier par palier, jusqu'à l'objectif du build, puis une amélioration continue. Les paliers se règlent sur le **niveau**, pas sur l'acte : un joueur peut avoir 5 à 10 niveaux d'avance.
2. **Des noms officiels français** dans tout ce qui est rédigé (poe2db.tw/fr), l'anglais seulement pour PoB.
3. **Un impact chiffré pour chaque proposition** (règle du CLAUDE.md) : DPS, PV et BE, résistances (cap 75 %), et ce qu'on perd.
4. **Ne jamais sauvegarder** (`build_save`) sans son accord explicite. Faire `snapshot_create` avant toute modification.
5. **Chercher le meilleur résultat soi-même**, sans copier les builds existants, et **n'omettre aucune possibilité** : emplacements de joyau (rares, uniques), toutes les gemmes de soutien compatibles, branches de notables, alternatives d'ascendance, sets d'arme, onction. Chaque option est chiffrée contre ce qu'elle coûte (points, emplacement de soutien, attributs).
6. **Juger sur le vrai rythme de jeu, pas sur le chiffre de PoB.** Quand une compétence consomme quelque chose ou dépend d'une condition, reconstruire le cycle réel (étape 4). L'utilisateur a repéré lui-même un « DPS réel » faux, multiplié par 3 sans tenir compte du cycle : ne pas reproduire ça.
7. **Ne rien annoncer de permanent ou de viable sans le vérifier.** L'utilisateur veut savoir tôt si le build tiendra en fin de jeu, pas le découvrir devant le boss final.
8. **Trois budgets** : petit (ce qu'on trouve ou achète pour presque rien, jusqu'aux cartes), moyen et haut, avec des affixes réels et un verdict contre les boss finaux.
9. **Des changements de gemmes justifiés.** Le guide montrera à chaque palier les gemmes ajoutées, retirées, déplacées ou passées au rang supérieur, et les châsses de soutien à débloquer. Chaque changement doit donc avoir une raison chiffrée, et on évite de remanier les groupes sans gain.

## Déroulé

0. **Cadrer** avec AskUserQuestion, en ne posant que les questions dont la réponse change le build :
   - la compétence ou mécanique visée, la classe et l'ascendance (proposer les ascendances compatibles si l'utilisateur ne sait pas) ;
   - le mode : trade ou SSF, softcore ou hardcore ;
   - la priorité : boss, vitesse en cartes, solidité ;
   - le budget visé.
   Si un personnage existe déjà sur le compte, l'importer (`characters_list` puis `character_import`) pour partir de son niveau, de son arbre et de son équipement réels.
1. **État de PoB** : `pob_state`. PoB doit être lancé via le raccourci « Path of Building (PoE2) + Claude ».
2. **Mécaniques 1.0 à vérifier dans les données de PoB**, pas dans les vieux guides : `%APPDATA%\Path of Building Community (PoE2)\Data` (Gems.lua, Skills/*.lua, ModItem.lua, TreeData/1_0/tree.lua, QuestRewards.lua). Noter ce que PoB ne modélise pas, pour le dire dans le guide.
   - **Méthode** : pour chaque stat d'une gemme active ou de soutien (`Skills/act_*.lua`, `Skills/sup_*.lua`), chercher son nom dans `Data/SkillStatMap.lua` et dans le `statMap` de la gemme. Si on ne la trouve nulle part, PoB l'ignore. Exemples : `hexblast_damage_+%_final_while_curse_is_50%_expired` (bonus de mi-durée d'Hexblast) et `support_impending_doom_curse_duration_+%_final` (−60 % de durée d'Imminent Doom).
   - Vérifier aussi les conditions réglables dans `Modules/ConfigOptions.lua` (par exemple `multiplierCurseExpiredOnEnemy`) et les mettre dans le `config` des paliers concernés.
   - Lister ce que la mécanique cible exige pour fonctionner : coût en Esprit, coût ou perte de Vie, de Mana ou de charges, conditions, gemmes disponibles seulement à partir d'un niveau.
3. **Arbre final** : le concevoir dans PoB (`tree_search`, `tree_path_to`, `tree_allocate`), puis lire la liste des nœuds (`tree_get`). Elle devient `endgameNodes` dans la config. Choisir les 4 notables d'ascendance (8 points) et chiffrer l'alternative.
4. **Optimiser sur la vraie métrique.**
   - Définir comment le build joue réellement : contre un boss et contre des packs. Si le « TotalDPS » de PoB ne correspond pas à ce rythme (compétence qui consomme une malédiction ou des charges, temps d'attente, sort de remplissage, compétence déclenchée, totems ou créatures), reconstruire le cycle à partir des valeurs de PoB. Lire chaque valeur avec `main_skill_set` (groupe, `activeSkill`, `statSet`) puis `stats_get` : AverageHit, Speed, Duration, TotalDotDPS… `${CLAUDE_SKILL_DIR}/scripts/cycle_dps.py` est un exemple de modèle (malédiction, attente, détonation) : en écrire un adapté au build quand il le faut.
   - Passer en revue **toutes** les gemmes de soutien compatibles (`requireSkillTypes` dans `sup_*.lua`). Une même gemme peut servir dans plusieurs groupes : chiffrer chaque soutien dans chaque groupe, pas seulement dans le premier. Chercher en particulier celles qui changent le rythme (durée, délai, déclenchement), pas seulement les « more damage ».
   - Mesurer chaque branche de l'arbre : retirer le notable (`build_simulate removeNodes`) et passer le résultat dans la métrique réelle. Ajouter les **emplacements de joyau** proches (coût en points, puis gain avec des joyaux rares plausibles, mesuré dans une variante importée).
   - Présenter les options avec ce qu'on gagne et ce qu'on perd, et dire ce qui reste estimé.
5. **Progression rapide, gemmes et compétence de transition.**
   - Viser la mécanique cible dès qu'elle est jouable, mais vérifier à chaque palier qu'elle l'est vraiment avec un équipement moyen : dégâts suffisants pour l'acte, Mana ou Esprit tenables, état « permanent » réellement permanent.
   - Si elle ne l'est pas encore, proposer une **compétence ou une configuration de transition** plus sûre (souvent la gemme de départ de l'arme ou un sort qui monte bien), chiffrée contre la cible, avec le **seuil précis** où basculer (niveau, nœud ou objet). Décrire le jeu de repli quand la mécanique cible s'arrête.
   - **Gemmes palier par palier** : à quel niveau chaque gemme active devient disponible, quels soutiens se libèrent quand une gemme change, quels rangs supérieurs (II, III) apparaissent. Une Gemme d'aptitude a **2 Châsses de Gemme de soutien** au départ ; il faut un **Orbe de joaillier mineur** pour la 3e, **majeur** pour la 4e, **parfait** pour la 5e (maximum). Les châsses restent sur la gemme : une nouvelle gemme active repart de 2. Ne mettre dans un palier que les châsses qu'on peut raisonnablement avoir à ce niveau, et dire quel groupe reçoit l'orbe en priorité.
   - Placer tôt ce qui accélère le leveling : vitesse de déplacement sur les bottes, résistances qui suivent les pénalités d'acte, récompenses de quête à choix, soutiens qui élargissent la zone pour le nettoyage.
   - Donner le DPS et l'EHP de chaque palier contre les **PV des boss de l'acte** (`${CLAUDE_SKILL_DIR}/scripts/boss_life.py`), et la durée de combat qui en découle.
   - Définir l'**équipement de chaque palier** : bases adaptées au niveau et à l'attribut de la classe, lignes à privilégier dans l'ordre (affixes réels de `ModItem.lua`), uniques abordables qui changent vraiment le leveling.
6. **Refonte possible (« reroll » partiel) au niveau final.**
   - L'arbre de leveling emboîté n'est pas forcément le meilleur à haut niveau. Chercher aussi un arbre **à partir de zéro** au niveau final, puis le comparer.
   - S'il gagne nettement, l'ajouter comme étape de refonte : `nodes` (liste complète des nœuds hors ascendance) et `attrNodes` (`{"id": "str"}`) dans le palier. `make_build.py` vérifie qu'il est relié et dans le budget. Exclure les nœuds `unlockConstraint` (réservés à une autre ascendance) et « Mastery ».
   - Dire combien de points sont rendus, ce que la refonte coûte en jeu, et ce qu'elle rapporte.
7. **Budgets, ressources et boss.**
   - Donner le DPS **sur 60 s, ressources comprises** (réserve, fiole, régénération de Mana ou de Vie), pas seulement en pointe.
   - Construire les **trois budgets** avec des affixes réels de `ModItem.lua`, et revérifier que l'arbre reste le meilleur avec chaque équipement.
   - Répondre à « est-ce viable contre les boss finaux ? » : durée du combat, réserve (Vie + BE libres) contre les plus gros coups mesurés. Les PV des boss se calculent avec `boss_life.py` (niveau × multiplicateur × 29 pour un unique), jamais avec les chiffres ronds des guides. Les `BossSkills.lua` de PoB viennent de PoE 1 : ne pas s'en servir. Régler la cible avec `config_set {"enemyIsBoss":"Pinnacle"}` et dire ce qui n'est pas confirmé pour la version actuelle.
   - **Comparer à d'autres builds 1.0 réels** pour situer le résultat. Importer des codes récents (`build_import` avec un lien pobb.in, poe.ninja ou Maxroll, sources listées sur poebuilds.cc), vérifier `treeVersion="1_0"`, écarter les builds aux objets « legacy », les passer au même boss et lire DPS, Vie, BE et coups max. Préciser que leur équipement est réel et que le FullDPS de PoB additionne plusieurs compétences.
   - Si le build ne tient pas en fin de jeu même en budget haut, le dire franchement et proposer la variante ou l'ascendance qui le sauve.
8. **Contrôle d'exhaustivité, avant d'annoncer un résultat « au maximum ».** Lancer des sous-agents indépendants, un par domaine (objets et onctions ; gemmes, soutiens et Esprit ; arbre, joyaux, ascendance et sets d'arme ; survie, quêtes et boss), puis un relecteur hostile sur le résultat. Vérifier chaque trouvaille dans les données avant de la retenir. Oublis déjà commis, à contrôler à chaque build :
   - **récompenses de quête** : depuis PoB 0.27, ce sont des nœuds gratuits de l'arbre (`isQuestReward` dans tree.lua), plus l'onglet Config. Les déclarer **toutes** dans `cfg["quests"]` avec le palier où elles sont acquises et l'option retenue pour celles à choix ; `make_build.py` refuse une config qui en oublie une. Chaque choix est chiffré dans PoB **sur le build final** (DPS sur 60 s, survie), pas sur le palier où on le rencontre : le bonus est permanent, et l'utilisateur veut le meilleur choix pour la fin de jeu. Dire ensuite ce que ça coûte pendant le leveling. Le guide le donne au palier où le joueur le rencontre (l'utilisateur a buté sur le choix de Servi, absent du guide). Esprit libre ; onction ; 5e soutien ;
   - types exigés par les soutiens (`make_build.py` les contrôle, PoB non) et attributs cumulés des soutiens (+5 chacun, PoB renvoie 0) ;
   - bonus « d'un objet équipé » : PoB les additionne aux autres %, il ne les multiplie pas, et ils valent 0 avec un panier en lignes globales ;
   - nœuds exclus d'office de la recherche d'arbre, et stats que les regex ne reconnaissent pas ;
   - chaque ligne du panier existe-t-elle encore sur la pièce, et deux lignes de la même pièce ont-elles des familles différentes ? Lire la famille sur poe2db, pas le `group` de PoB. Exemple : « +sorts de chaos » et « +tous les sorts » sont exclusifs sur une baguette, PoB ne le dit pas ;
   - un état annoncé « permanent » (forme, aura, régénération, charges) l'est-il dès le début du palier, avec un équipement moyen ? Donner le seuil par niveau, la durée en dessous, et le jeu de repli ;
   - nombre de préfixes et suffixes réellement disponibles, nombre d'emplacements de joyau, nombre de châsses de soutien par gemme ;
   - dégâts qui contournent le Bouclier d'énergie : ils fixent un plafond de coup encaissable ;
   - recaler le modèle sur au moins deux builds mesurés dans PoB (écart visé : 5 %).
9. **Écrire la config** `builds/<nom>/config.json`, sur le modèle de l'exemple :
   - classe (`className`, qui fixe aussi la variante des nœuds propres à la classe), ascendance (`ascendClassName`), `classStart` (nom tree.lua en majuscules), et leurs noms français (`classFr`, `ascendFr`) pour la page ;
   - `notablePriority` : ordre de leveling, nom du nœud pour la classe ou nom générique ;
   - `attributes` : attribut par défaut des nœuds « +5 », et nombre de nœuds dans les autres attributs si une gemme le demande ;
   - les paliers : `title`, `level`, `gemLevel`, `budget` de points, `asc`, `skills` (groupes « gemme active + soutiens », un seul `"main": true`, au plus 5 soutiens), `gear` en mods PoB anglais, `config` en Inputs PoB ;
   - `quests` : `{"<nom EN du nœud de quête>": {"from": <palier>, "choice": "<option EN ou une de ses lignes>", "act": "<où, en français>"}}`, toutes les récompenses de l'arbre (`from: null` pour en ignorer une, avec la raison) ;
   - `extraGems` et `extraNodes` : les éléments cités dans le texte, pour leur nom français ;
   - la section `gear` : emplacements, pages poe2db, bases, lignes ordonnées, `implicit_fr`, `focus` par palier.
10. **Générer et vérifier les paliers.**
    - `${CLAUDE_SKILL_DIR}/scripts/make_build.py config.json builds/<nom>` produit `build-complet.code` (un set nommé par palier pour l'arbre, les compétences et la config), `paliers/palier-N.code` et `stages.json`. Il refuse une config qui enfreint les règles du jeu que PoB ne vérifie pas (deux soutiens de la même famille sur une compétence, soutien de lignée en double, rang trop tôt, soutien incompatible, plus de 5 soutiens).
    - Importer chaque code (`build_import`) puis lire `build_summary`, `stats_get` et `build_issues` avec `act` : Vie, BE, DPS, résistances, régénération nette, Esprit, Mana. Corriger la config puis régénérer.
    - Comparer les variantes avec `build_simulate`, et chiffrer ce qu'on gagne et ce qu'on perd.
11. **Passer la main.** Écrire dans `builds/<nom>/README.md` les résultats du calcul (chiffres par palier, budgets, boss, comparaison, limites de PoB), mettre à jour la mémoire du build, proposer de sauvegarder dans PoB sans le faire sans accord. Puis enchaîner avec le skill **poe2-build-guide** pour le tutoriel et la page.

## Pièges rencontrés (et parades)

- **Conseils de vieux guides** (« le moins de PV possible », etc.) : la mécanique a pu changer depuis. Vérifier la stat actuelle dans `Data/Skills/*.lua` de PoB et l'historique des versions (poe2wiki). Exemple : la perte de Vie de la Forme démoniaque valait 0,5 % de la Vie max par cumul en 0.1, elle est fixe depuis la 0.2.0.
- **Outils d'objets du MCP cassés avec PoB 0.26** (`item_parse` et `item_add` plantent avec « Extra argument passed to new() »). L'équipement cible est modélisé par un `<CustomModifierBlock title="Equipement cible" enabled="true">` dans chaque ConfigSet. L'ancien `<Input name="customMods">` n'est pas appliqué à l'import.
- **Aucun outil de set dans le MCP** : on génère un XML multi-sets et on l'importe par code (`build_import`). Format du code : base64url(zlib(xml)).
- **`mainSocketGroup`** = index du groupe principal dans la liste des compétences. Marquer `"main": true`.
- **Nœuds d'attribut** : par défaut, PoB les met en Force. `AttributeOverride` règle le reste dans l'attribut par défaut de la config, avec N nœuds dans les autres si une gemme le demande (`attributes`). Vérifier avec `build_issues` (« Str requirement not met »).
- **Nœuds propres à la classe** (`isSwitchable` + `options` dans tree.lua) : 23 nœuds changent de nom et de stats selon la classe. Exemple pour la Sorcière : Raw Power devient **Raw Destruction**, Principal Infusion devient **Entropy**. `pob_data.set_class()` applique la variante. Ne jamais juger un nœud sur sa version générique.
- **Gemmes de soutien (règle de la 0.3.0)** : une même gemme de soutien peut servir dans plusieurs groupes, à condition d'en tailler une copie par groupe. Restent interdits : deux soutiens de la même famille sur une compétence (`gemFamily` dans Gems.lua : les rangs I, II et III d'un même soutien, par exemple), et deux exemplaires d'un soutien de lignée (`lineage`) sur le personnage. Ne pas croire les guides d'avant la 0.3.0, qui imposent « une seule copie ». Chaque rang n'apparaît qu'à partir d'un niveau (rang 2 ≈ 16, 3 ≈ 33, 4 ≈ 45, 5 ≈ 55 : `pob_data.SUPPORT_TIER_LEVEL`). PoB ne vérifie ni l'un ni l'autre, ni le nombre de châsses.
- **Nœuds « image seule »** (`isOnlyImage`, les « Mastery » décoratives de tree.lua) : PoB ignore leurs liens (PassiveTree.lua). Un chemin qui passe par l'un d'eux est refusé à l'import, et la mesure d'un ajout ressort alors à 0 %. `pob_data.adjacency` les exclut depuis le 26/12/2026.
- **Retirer un notable peut déconnecter un socle de joyau** placé derrière lui : l'équipement compte toujours le joyau. Compter les socles avant et après chaque variante d'arbre.
- **Le DPS de PoB n'est pas le DPS en jeu** pour une compétence qui consomme ou attend quelque chose : il suppose qu'on la lance en boucle. Voir l'étape 4.
- **FullDPS des builds importés** : il additionne plusieurs compétences et leurs compteurs (ex. 6 paratonnerres). C'est un plafond, pas un DPS tenu.
- **`build_simulate`** : `equip` échoue (« no items could be parsed ») et `config: {customMods}` est ignoré. Pour tester des joyaux ou objets, générer une variante XML et l'importer. `config_set` fonctionne, mais `build_import` remet la config du code : refaire `config_set` après chaque import.
- **Import de personnage** : les quêtes ne sont pas cochées, l'Esprit peut donc paraître négatif. Passer `act` à `build_issues` pour appliquer pénalités et récompenses.
- **Niveau de gemme** : il est plafonné par le niveau du perso (`pob_data.GEM_LEVEL_REQ`, par exemple gemme 11 au niveau 41, 12 au niveau 46). `make_build.py` avertit en cas de dépassement.
- **Budget de points** : un palier peut rester sous son budget si le notable suivant est trop loin. L'algorithme glouton prend le premier notable abordable, dans l'ordre de priorité.
- **Pénalités de résistances (1.0)** : −10 % par acte à partir de l'acte 2, −50 % à l'acte 6, **−60 % en endgame** (défaut de PoB 0.27). Vérifier avec `build_issues act=N`.
- **Mise à jour de PoB** : relire le changelog (`changelog.txt`), réimporter les paliers et comparer aux chiffres du guide. PoB 0.27 a déplacé les quêtes dans l'arbre et modélise Imminent Doom (ne plus appliquer son −60 % de durée à la main). Le pont MCP se coupe pendant la mise à jour : relancer PoB par le raccourci « + Claude ».
- **Sites refusés** : PoB Archives, Mobalytics, poe.ninja (listes), Reddit et le forum officiel renvoient 403 aux lectures automatiques. Ne pas contourner, passer par poebuilds.cc et les liens pobb.in / poe.ninja / Maxroll. Les codes PoB de Maxroll sont souvent périmés (arbre 0_x).
- **Hook** : Read et Write peuvent être limités aux dossiers du projet. Le scratchpad n'est alors accessible que par Bash : y garder les téléchargements, et copier dans le projet ce qu'il faut lire.
- **Données téléchargées** : un dossier neuf pour chaque lot, et jamais d'exécution de code depuis ces dossiers.
- **Bash** : ne jamais laisser un `cat > fichier` sans heredoc, il attend l'entrée et bloque la commande.

## Fichiers du skill

- `scripts/pob_data.py` : bibliothèque qui lit Gems.lua et tree.lua (positions comme PassiveTree.lua) et calcule les chemins (Steiner glouton). Le skill poe2-build-guide l'utilise aussi.
- `scripts/make_build.py` : config → codes PoB par palier, code complet, `stages.json`, avec les contrôles des règles du jeu.
- `scripts/boss_life.py` : PV des boss depuis les données du jeu.
- `scripts/cycle_dps.py` : exemple de DPS réel d'une rotation malédiction → détonation, à adapter à la mécanique du build.
- `examples/demon-form-hexblast.json` : config complète d'exemple (avec la section `quests`).
