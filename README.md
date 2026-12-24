# Flipper VR : Stellar Forge

Flipper de bar original (thème « Stellar Forge »), réalisé avec Godot 4.7 et Blender.
Cibles : Meta Quest 3 (.apk), PC VR (.exe OpenXR) et PC classique (.exe bureau).

## Structure

- `blender/generer_flipper.py` : construit tout le flipper par script (caisse, pieds, fronton, écran, plateau, rampe, bumpers, battes, inserts, textures) et exporte `assets/modeles/flipper.glb`.
- `blender/rendu_captures.py` : rendu photo (Cycles) dans `captures/`.
- `blender/police_dmd.py` : police 5x7 de l'écran à points.
- `outils/generer_sons.py` : synthétise tous les bruitages et la musique dans `assets/sons/` (python3 + numpy).
- `scripts/sons.gd` : sons 3D positionnés sur le plateau, roulement des billes, musique.
- `scenes/principal.tscn` + `scripts/principal.gd` : scène, salle de bar, éclairage, caméra PC ou VR.
- `scripts/jeu.gd` : physique (Jolt, 240 Hz), battes, lanceur, bumpers, slings, cibles, rampe, score.
- `scripts/ecran_dmd.gd` + `shaders/dmd.gdshader` : écran dot-matrix 128x32 couleur.
- `.github/workflows/builds.yml` : compile les exe Windows, l'apk Quest et des captures Godot.

## Régénérer le modèle sur PC

```
blender --background --python blender/generer_flipper.py
```

```
blender --background --python blender/rendu_captures.py -- 64
```

## Règles

- 2 rampes (verte à droite, ambrée à gauche) : 25 000, une extra ball toutes les 4 rampes.
- 2 trous LOCK : une bille bloquée dans chaque trou lance le MULTIBILLE (3 billes, ball save de 10 s).
- En multibille : chaque rampe = JACKPOT 250 000, chaque trou = SUPER JACKPOT 100 000.
- 3 cibles = 50 000, 3 couloirs du haut = multiplicateur de bonus (jusqu'à X5), spinner = 100 par tour.
- Ball save de 10 s au début de chaque bille.

## Commandes

PC : Shift gauche / Shift droit (ou flèches) pour les battes, Espace pour le lanceur (maintenir puis relâcher), Entrée pour démarrer, C pour changer de vue, G pour enlever ou remettre la vitre, Échap pour quitter.

VR : gâchette ou grip gauche/droit pour les battes, A (main droite) pour le lanceur, X/B/Y pour démarrer.

`flipper_vr.exe` démarre en VR si un casque OpenXR est branché, sinon en mode bureau. `flipper_vr_bureau.exe` ne lance jamais la VR.

## Logo, icône, menu et installateur (v0.5)
- `blender/rendu_logo.py` : rendu Cycles du logo et de l'icône (dans `captures/logo_brut/`).
- `outils/preparer_images.py captures/2_joueur.png` : produit `assets/interface/` (logo, icônes, .ico, écran de démarrage) et les images de l'installateur dans `installateur/`.
- `scripts/menu.gd` : menu principal (JOUER, OPTIONS, QUITTER) et menu pause (Échap ou bouton menu de la manette VR). Options enregistrées dans `user://options.cfg`.
- `installateur/stellar_forge.iss` : installateur Inno Setup, construit par la CI (artefact `stellar_forge_installateur`).

## Tables (v0.6)
Le menu principal propose 10 emplacements de tables (flèches < et >). Le catalogue est dans `scripts/tables.gd`.

| Table | Modèle | Règles | Écran | Sons |
|---|---|---|---|---|
| Stellar Forge | `blender/generer_flipper.py` -> `assets/modeles/flipper.glb` | `scripts/jeu.gd` | `scripts/ecran_dmd.gd` | `assets/sons/` |
| L'Or du Kraken | `blender/generer_pirate.py` -> `assets/modeles/pirate.glb` | `scripts/tables/pirate/regles_pirate.gd` | `scripts/tables/pirate/ecran_pirate.gd` | `assets/sons/pirate/` (`outils/generer_sons_pirate.py`) |
| Neon Circuit | `blender/generer_cyber.py` -> `assets/modeles/cyber.glb` | `scripts/tables/cyber/regles_cyber.gd` | `scripts/tables/cyber/ecran_cyber.gd` | `assets/sons/cyber/` (`outils/generer_sons_cyber.py`) |
| Sakura Strike | `blender/generer_manga.py` -> `assets/modeles/manga.glb` | `scripts/tables/manga/regles_manga.gd` | `scripts/tables/manga/ecran_manga.gd` | `assets/sons/manga/` (`outils/generer_sons_manga.py`) |

Ajouter une table : un script Blender qui réutilise les outils de `generer_flipper.py`, un script de règles qui hérite de `jeu.gd`, un écran qui hérite de `ecran_dmd.gd`, un dossier de sons (les sons absents reprennent ceux de `assets/sons/`), puis une entrée dans `scripts/tables.gd`.

Rendus : `python3 blender/rendu_captures.py -- 48 pirate` (images dans `captures/pirate/`).

Décor pirate (v0.7) : `blender/decor_pirate.py` (cordages, tentacules 3D, crâne, gouvernail, ancre, lanternes, île, peinture du fronton et des flancs). Salle taverne : `blender/generer_taverne.py` -> `assets/modeles/salle_taverne.glb`, chargée par la clé `salle` du catalogue `scripts/tables.gd` (les tables sans salle gardent la salle de base).

### Règles de L'Or du Kraken
- 3 canons (cibles tombantes) : les baisser ouvre la CALE. Bille dans la cale = LOCK. 2 locks = ABORDAGE (multibille 3 billes).
- Pendant l'abordage : rampes = JACKPOT, puis coffre = SUPER JACKPOT.
- Les 3 cibles de la carte ouvrent le COFFRE (trésor au hasard) et rallument le KICKBACK du couloir gauche.
- Lettres K-R-A-K-E-N : rampe droite, rampe gauche, orbite, 15 tours de spinner, couloirs C-A-P, 3 canons. Les 6 lettres = mode KRAKEN (points x2 pendant 30 s).
- Batte supplémentaire en haut à droite (bouton droit).
- Tourbillon (disque tournant à droite) : il fait tourner la bille. L'orbite l'allume 20 s : chaque passage vaut 25 000.
- Poteau de secours entre les battes : il monte 30 s quand les couloirs C-A-P sont complets ou grâce au trésor POTEAU, et redescend après avoir sauvé une bille.
- Perroquet sur le plastique gauche : il bat des ailes et crie sur les rampes et les jackpots.
- Plastiques peints (`blender/atlas_pirate.py`), panneaux BUTIN et ABORDAGE à l'entrée des rampes, pièces d'or près du coffre, boulets de canon.

### Neon Circuit (v0.9)
Table plus grande (plateau large 0,60 x 1,15 m au lieu de 0,514 x 1,067 m) : `gf.dimensions()` dans `blender/generer_flipper.py` redimensionne la caisse et le fronton, et `jeu.gd` lit la position du couloir de lancement dans le repère `REPERE_LANCEUR`.
Décor : `blender/decor_cyber.py` (néons, immeubles, drone, tête d'IA, tube de lock, noyau), `blender/atlas_cyber.py` (écrans et plastiques), salle `blender/generer_salle_neon.py` -> `assets/modeles/salle_neon.glb` (les repères `LUMIERE_SALLE_n_RRGGBB` donnent la couleur des lumières). Rendus : `python3 blender/rendu_captures.py -- 48 cyber`.

- 4 battes (2 en bas, 1 en haut à gauche, 1 en haut à droite), 3 rampes, 2 orbites qui forment une boucle, spinner, 4 bumpers, couloirs N-E-O.
- PARE-FEU : 4 cibles tombantes devant la rampe centrale. Les baisser ouvre la CHAMBRE FORTE : la bille reste bloquée, visible dans le tube transparent. 3 locks = SURCHARGE (multibille 4 billes).
- Pendant la surcharge : rampes gauche et droite = JACKPOT 250 000, après 2 jackpots la chambre forte donne le SUPER JACKPOT 1 000 000.
- NOYAU magnétique au centre : allumé par le trou PORT (ou par le terminal), il attrape la bille, la fait léviter 2 s puis la relance. 3 captures = FUSION (une bille en plus).
- TERMINAL (trou à droite) : les 3 cibles I-C-E le préparent, puis il donne un hack au hasard (crédits, noyau, kickback, réinjection, ball save, bonus, lettre, pare-feu, extra ball).
- Lettres H-A-C-K-E-R : rampe gauche, rampe droite, orbite gauche, orbite droite, 15 tours de spinner, couloirs N-E-O. Les 6 lettres = OVERDRIVE (points x3 pendant 30 s).
- Orbite gauche puis droite (ou l'inverse) en moins de 2,5 s = BOUCLE NEON.
- KICKBACK à gauche, RÉINJECTION à droite (la bille perdue repart du lanceur), porte à sens unique en haut du couloir de lancement.
- La tête d'IA suit la bille des yeux et sa visière change de couleur, le drone flotte en haut à droite.

## Sakura Strike (table manga, v0.13)
Même plateau large que Neon Circuit (4 battes), habillé en manga : plateau papier avec lignes de vitesse et trames, plastiques illustrés (héros, dragon, torii, DOKAN!), caisse laquée rouge, torii et pagode sur le fronton, salle « manga kissa » (`blender/generer_salle_manga.py` -> `assets/modeles/salle_manga.glb`).
- 4 masques ONI tombants : les abattre ouvre le DOJO (rampe centrale). 3 billes au dojo = COMBAT FINAL (multibille 4 billes, jackpots sur les rampes, super jackpot au dojo).
- Cibles K-E-N : préparent le SANCTUAIRE (trou à droite), qui tire un omikuji au hasard (daikichi, orbe de ki, kickback, 2e vie, ball save, bonus, lettre, oni KO, extra ball).
- TORII (trou à gauche) : allume l'ORBE DE KI, qui retient la bille 2 s ; 3 charges = ULTRA KI (+1 bille).
- Lettres S-A-K-U-R-A (rampes, orbites, spinner, couloirs Z-E-N) = HISSATSU (points x3 pendant 30 s).
- COMBO : chaque tir réussi moins de 3 s après le précédent ajoute un coup ; 3, 5, 8, 12, 16, 20 et 30 HITS donnent 5 000 x le nombre de coups.
- Orbite gauche puis droite en moins de 2,5 s = TORNADE.
- Le dragon suit la bille des yeux (ils changent de couleur selon le mode), la lanterne se balance en haut à droite.
- Régénérer : `python3 blender/generer_manga.py`, `python3 blender/generer_salle_manga.py`, `python3 outils/generer_sons_manga.py`, rendus `python3 blender/rendu_captures.py -- 48 manga`.

## Réglages VR et lumière (v0.14)
- Options : « Lumières du flipper » (intensité des inserts, néons, flashers et de la lampe au-dessus de la table), « Position (casque VR) » Debout / Assis (assis = vue remontée de 40 cm et recentrage) et « Hauteur (casque VR) » pour ajuster finement.
- Les petites lampes du plateau éclairent moins loin, la pièce est plus éclairée, le halo (glow) est réduit.
- En VR, « Haute qualité » garde l'ombre et l'occlusion mais coupe SSR et SSIL (cause des saccades), MSAA 2x, sonde de reflets figée après le chargement.
- Lanceur : même un appui court envoie la bille en haut ; en VR, A, B ou un clic du stick droit tirent le lanceur.
- Rampe fil gauche (Stellar Forge, L'Or du Kraken) relevée et bloc sous sa sortie : la bille ne se coince plus dessous. Si une bille reste bloquée malgré la recherche, elle est remise au lanceur.

## Machu Picchu (table 5, v0.15)
Plateau large à 4 battes, thème inca original : pierres taillées, terrasses, condor, lamas, soleil d'or. Salle en pierre avec fenêtre sur les sommets (`blender/generer_salle_inca.py` -> `assets/modeles/salle_inca.glb`).
- MEGA RAMPE (« Chemin de l'Inca ») : elle grimpe à gauche, traverse tout le haut du plateau en pont au-dessus des couloirs et redescend en fil jusqu'au couloir droit. Chaque tour vaut 50 000 + 25 000 par tour déjà fait dans la balle ; tous les 3 tours, PELERINAGE (+250 000).
- Rampe du TEMPLE (droite) : la bille entre dans le temple et ressort par l'OFFRANDE (trou du temple du soleil), qui donne une récompense au hasard (or du soleil, disque d'Inti, kickback, 2e vie, ball save, bonus, lettre, idoles, extra ball).
- 4 IDOLES d'or tombantes : les abattre ouvre la chambre ; 3 billes enfermées = CITE D'OR (multibille, jackpots sur les rampes).
- Cibles O-R-O, lettres C-O-N-D-O-R (rampes, orbites, spinner, couloirs S-O-L) = VOL DU CONDOR (points x3 pendant 30 s), le condor bat des ailes.
- DISQUE D'INTI (centre) : retient la bille, 3 charges = ECLIPSE. Combos CHASQUI, orbites enchaînées = VENT DES ANDES.
- Régénérer : `python3 blender/generer_inca.py`, `python3 blender/generer_salle_inca.py`, `python3 outils/generer_sons_inca.py`, rendus `python3 blender/rendu_captures.py -- 48 inca`.
- Entrées de rampe adoucies et collisions du sommet abaissées sous le pont : testé de 2,2 à 5 m/s.
- v0.16 : dessin du plateau refait (ciel à l'aube, Andes enneigées, Huayna Picchu, citadelle et terrasses, condors, pierres incas polygonales, grand soleil Inti entouré de tocapus, colonnes de tocapus sur les côtés), couleurs plus vives.

## Pixel Quest (table 6, v0.17)
Plateau large à 4 battes, thème jeu vidéo rétro original : héros chevalier en pixels, boss dragon, blocs à pièces, coucher de soleil synthwave et grille néon. Décor en voxels (sprites extrudés), bornes d'arcade sur la tête du flipper et dans la salle (`blender/generer_salle_arcade.py` -> `assets/modeles/salle_arcade.glb`).
- PIECES : chaque bumper donne une pièce ; 100 pièces = EXTRA BALL (une fois par partie), ensuite 50 000.
- 4 BLOCS tombants : les casser ouvre le DONJON ; 3 billes enfermées = BOSS FINAL (multibille 4 billes, jackpots sur les rampes).
- Cibles 1-U-P = SAVE POINT (borne, récompense au hasard : high score, portail, kickback, continue, ball save, bonus, lettre, blocs, extra ball).
- Lettres A-R-C-A-D-E (rampes WARP, orbites, spinner XP, couloirs) = TURBO (points x3 pendant 30 s). Trou POWER = portail, 3 charges = HYPER PORTAIL. Combos et SPEEDRUN (orbites enchaînées).
- Sons et musique chiptune (`python3 outils/generer_sons_arcade.py`). Régénérer : `python3 blender/generer_arcade.py`, rendus `python3 blender/rendu_captures.py -- 48 arcade`.

## v0.18 (correctifs)
- Reflets d'écran (SSR) coupés : ils faisaient sauter l'arche du haut des plateaux.
- Le réglage « Lumières du flipper » assombrit aussi les couleurs de la table quand on le baisse ; Neon Circuit, Sakura Strike, Machu Picchu et Pixel Quest sont 20 % plus sombres.
- Stellar Forge et L'Or du Kraken : slings remontés (la bille restait coincée pour de bon au bas du couloir de retour droit), cale sous le fil gauche refaite.
- L'Or du Kraken : coin entre la petite batte du haut et le mur du lanceur, cale sous le fil de la rampe droite.

## Claude (table 9, v0.26)
La table de Claude : un bureau d'écrivain la nuit. Plateau large, 3 battes, bibliothèque sous les étoiles autour. Thème, textes, dessins, sons et musique créés pour ce jeu (piano doux et kalimba). Le bas du plateau et le tracé des rampes reprennent le squelette testé de L'Antre du Dragon ; les objets, les règles et le décor sont nouveaux.
- LA PAGE : au centre du plateau, une page où la table écrit à la main pendant la partie (haïkus, contes, encouragements).
- C-L-A-U-D-E : les 6 lettres préparent une idée ; l'allée centrale mène sous l'ÉTINCELLE, qui lance une DEMANDE.
- 4 DEMANDES : POÈME (3 rampes = 3 vers), CODE (8 bumpers = 8 bugs, puis l'allée, le thé ou le tiroir pour lancer les tests), ENQUÊTE (3 sources différentes), CONTE (4 tirs différents). Deux demandes = extra ball à la rampe gauche, les quatre = multibille MERCI (3 billes, jackpots doublés).
- FENÊTRE DE CONTEXTE : chaque tir ajoute un jeton ; 10 jetons = COMPACTION, bonus +1 et multibille PENSÉES PARALLÈLES. En multibille les rampes donnent BELLE IDÉE, 3 jackpots allument EURÊKA dans l'allée.
- O-U-I (couloirs du haut) : bonus +1, et le temps ralentit un instant quand la bille redescend vers les battes (PRENDS TON TEMPS).
- GRUES EN PAPIER : la rampe droite plie une grue ; 3 grues = un vœu à faire dans le thé.
- PAUSE THÉ (trou du haut) : la table propose deux cadeaux, on choisit avec les battes.
- TIROIR À OUTILS : les 3 cibles « ? » font glisser le couvercle du tiroir ; la bille qui y tombe gagne un outil (loupe, boulier, sablier, carnet, origami, gomme).
- BATTES PRÉCISES (seulement sur cette table) : le moment où l'on appuie choisit le tir. De la base vers le bout de la batte gauche : rampe gauche, allée, thé, rampe droite. Batte droite : rampe droite, allée, rampe gauche, orbite gauche. La petite batte du haut reste une batte ordinaire. Les points visés sont les vides `VISEE_*` du modèle, les fenêtres sont dans `regles_claude.gd` (`FENETRES`, `TIRS`).
- Régénérer : `python3 blender/generer_claude.py`, pièce `python3 blender/generer_salle_claude.py`, sons `python3 outils/generer_sons_claude.py`, rendus `python3 blender/rendu_captures.py -- 24 claude`. Polices OFL (Caveat, DM Serif Display) dans `blender/polices/` et `assets/polices/`.

## L'Antre du Dragon (table 8, v0.25)
Plateau large, 3 battes, thème donjon et dragon original (noms, textes et dessins créés pour ce jeu). Sculptures faites par le code (`blender/sculpter_dragon.py`) : tête de dragon articulée, cou à écailles, grotte, donjon.
- B-R-A-I-S-E : les cibles et les coups sur le museau allument les lettres ; les 6 ouvrent la GUEULE. Le dragon avale la bille et la recrache dans les flammes. 1er passage = PREMIER SANG, 2e = FUREUR (multibille), 3e = DRAGON VAINCU (1 000 000).
- DONJON : 3 coups lèvent la herse, la bille lance le DÉ À 20 FACES (1 = échec, 20 = critique avec extra ball).
- GELÉE VORACE : la rampe droite traverse un bloc de gelée qui gobe les billes ; 3 billes = INDIGESTION (multibille 3 billes). Orbites ou écus pour la nourrir.
- SENTIER (rampe gauche) : avance sur la CARTE DU ROYAUME, 5 lieux = extra ball.
- 5 CLASSES (dragon, donjon, orbites, échoppe, sentier) = LÉGENDE, points x3 pendant 40 s. CHAUDRONS = or, 100 PO = un objet au hasard à l'ÉCHOPPE.
- Régénérer : `python3 blender/sculpter_dragon.py`, `python3 blender/rendu_art_dragon.py`, `python3 blender/generer_dragon.py`, sons `python3 outils/generer_sons_dragon.py`, rendus `python3 blender/rendu_captures.py -- 24 dragon`. Polices OFL dans `blender/polices/`.

## v0.24 : La Citadelle, milieu des étages rempli (`blender/plateau_ascension.py`)
- PUITS AUX VŒUX au centre de chaque étage : une bille lente y tombe et fait un vœu (objectif +1 ou pont-levis baissé, bonus X, super rampe, 50 000), puis ressort vers une batte.
- CIBLES DE QUÊTE : 3 cibles sur le mur opposé à la rampe, à viser avec l'autre batte. Les 3 = SUPER RAMPE (la prochaine montée rapporte le double).
- Plateau peint par étape : grand médaillon avec l'emblème de l'étape, couloirs de tir dessinés vers la rampe et les cibles, rose des vents autour du puits, cartouche du nom.
- Correctif : les textures des étages ne s'affichaient pas (coordonnées de texture désactivées après la fusion des objets).

## v0.23 : La Citadelle refaite avec de vraies rampes (`blender/generer_ascension.py`, `scripts/tables/ascension/`)
- Chaque étage est une vraie petite table avec 2 battes, 2 slings, des bumpers et des couloirs en haut. Le seul moyen de monter : viser la RAMPE de l'étage (flèches lumineuses) avec la batte opposée. La bille monte alors sur un rail jusqu'au couloir d'entrée de l'étage suivant. Une bille perdue entre les battes retombe à l'étage du dessous (perte de balle seulement au premier étage).
- La rampe est fermée tant que l'objectif de l'étape n'est pas rempli (affiché sur l'écran) : village = abattre les 3 tonneaux, moulins = viser entre les ailes qui tournent devant la rampe, puis faire tourner la roue 12 fois, forêt = toucher les arbres (bumpers), douves = baisser le pont-levis avec la cible du treuil, remparts = 3 écus, joute = la rampe allumée change de côté, donjon = libérer le prisonnier du cachot, dragon = frapper le dragon.
- Dernière rampe : la bille est déposée sur le trône = victoire.

## v0.22 : mode ascension « La Citadelle » (table 7, `blender/generer_ascension.py`, `scripts/tables/ascension/`)
- Un flipper de 100 m à gravir en 16 étages (6,25 m chacun), avec 2 battes et 2 slings à chaque étage. On monte par les couloirs extérieurs (portes à sens unique) ; une bille qui tombe dans la goulotte centrale redescend à l'étage du dessous. Seule la goulotte du tout premier étage fait perdre la bille.
- La vue (casque ou caméra) glisse d'étage en étage avec la bille.
- Runes bleues d'élan au milieu de chaque étage, obstacles par étape : village (tonneaux), moulins (ailes qui tournent), forêt, douves (ponts-levis, PLOUF = retour en bas de l'étage), remparts (herses), cour (fléaux), donjon, dragon.
- Bannières aux étages 5, 9 et 13 : une balle rendue, et on y reprend si on retombe plus bas (au prix d'une balle).
- Victoire : la bille dans le trône tout en haut = 1 000 000 + bonus de temps + bonus de balles restantes.
- Décor extérieur (ciel, soleil, montagnes, château) : `blender/decor_ascension.py`, textures `blender/textures_ascension.py`, rendus `python3 blender/rendu_ascension.py -- 20`. Sons médiévaux : `python3 outils/generer_sons_ascension.py`.

## v0.21 : Neon Circuit enrichie (`blender/cyber_riche.py`, `scripts/tables/cyber/`)
- SENTINELLE : un robot de sécurité patrouille sur un rail en haut à droite (cible mobile, de plus en plus rapide). 3 coups = SENTINELLE HS : elle s'enfonce dans le plateau et le PARE-FEU (lasers rouges devant le terminal) tombe pendant 25 s.
- INTRUSION : pendant la brèche, le terminal donne 200 000 (plus à chaque niveau) et un hack garanti.
- Correctif pour Neon Circuit, Sakura Strike, Machu Picchu et Pixel Quest : la bille ne peut plus rester posée sur l'axe de la petite batte haut gauche, contre le mur de l'orbite.

## v0.20 : L'Or du Kraken enrichie (`blender/pirate_riche.py`, `scripts/tables/pirate/`)
- CANON DU GALION : hors lock, une bille qui tombe dans la cale est chargée dans le canon à l'avant du galion. Le canon pivote d'une cible à l'autre (X haut gauche, tourbillon, X du trésor) ; une batte fait feu (tir automatique après 6 s). La bille part en cloche au-dessus du plateau et retombe sur la cible visée.
- PISTE DU TRÉSOR : 6 pas lumineux entre les deux bras de la rampe mènent au X. Chaque boulet avance d'un pas (deux pas sur le X du trésor), l'orbite aussi. Au bout : TRÉSOR ENTERRÉ (300 000, puis 100 000 de plus à chaque fois) et le coffre s'ouvre.

## v0.19 : Stellar Forge enrichie (`blender/stellar_riche.py`, `scripts/tables/stellar/`)
- TUBE DE FORGE : une bille qui entre dans un trou LOCK remonte dans un tube de verre cerclé de cuivre jusqu'au RÉSERVOIR (coin haut gauche). Les billes bloquées restent visibles dans le réservoir et redescendent au multibille ; hors lock, la bille fait le voyage et ressort en haut du plateau.
- Deux fours à marteau derrière les trous (le marteau frappe à chaque capture), mobile de planètes au-dessus des bumpers.
- Échelle FORGE (rampe gauche) : FER, CUIVRE, BRONZE, ACIER, ARGENT, OR, puis ETOILE FORGEE (250 000). Échelle RAMPE (rampe droite) : 10K à 150K puis EXTRA BALL.
