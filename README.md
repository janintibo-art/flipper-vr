# Flipper VR : Stellar Forge

Flipper de bar original (thème « Stellar Forge »), réalisé avec Godot 4.7 et Blender.
Cibles : Meta Quest 3 (.apk), PC VR (.exe OpenXR) et PC classique (.exe bureau).

## Structure

- `blender/generer_flipper.py` : construit tout le flipper par script (caisse, pieds, fronton, écran, plateau, rampe, bumpers, battes, inserts, textures) et exporte `assets/modeles/flipper.glb`.
- `blender/rendu_captures.py` : rendu photo (Cycles) dans `captures/`.
- `blender/police_dmd.py` : police 5x7 de l'écran à points.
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

## Commandes

PC : Shift gauche / Shift droit (ou flèches) pour les battes, Espace pour le lanceur (maintenir puis relâcher), Entrée pour démarrer, C pour changer de vue, Échap pour quitter.

VR : gâchette ou grip gauche/droit pour les battes, A (main droite) pour le lanceur, X/B/Y pour démarrer.

`flipper_vr.exe` démarre en VR si un casque OpenXR est branché, sinon en mode bureau. `flipper_vr_bureau.exe` ne lance jamais la VR.
