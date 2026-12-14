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

PC : Shift gauche / Shift droit (ou flèches) pour les battes, Espace pour le lanceur (maintenir puis relâcher), Entrée pour démarrer, C pour changer de vue, Échap pour quitter.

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
