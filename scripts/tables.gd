extends RefCounted

const LISTE := [
	{
		"id": "stellar",
		"nom": "STELLAR FORGE",
		"accroche": "Forge d'étoiles, rampes et multibille cosmique",
		"modele": "res://assets/modeles/flipper.glb",
		"regles": "res://scripts/tables/stellar/regles_stellar.gd",
		"ecran": "res://scripts/ecran_dmd.gd",
		"sons": "",
		"apercu": "res://assets/interface/tables/stellar.jpg",
		"couleur": Color(1.0, 0.5, 0.15),
	},
	{
		"id": "pirate",
		"nom": "L'OR DU KRAKEN",
		"accroche": "Galion, coffre au trésor, canons et abordage",
		"modele": "res://assets/modeles/pirate.glb",
		"regles": "res://scripts/tables/pirate/regles_pirate.gd",
		"ecran": "res://scripts/tables/pirate/ecran_pirate.gd",
		"sons": "pirate",
		"salle": "res://assets/modeles/salle_taverne.glb",
		"apercu": "res://assets/interface/tables/pirate.jpg",
		"couleur": Color(0.95, 0.75, 0.3),
	},
	{
		"id": "cyber",
		"teinte": 0.8,
		"nom": "NEON CIRCUIT",
		"accroche": "Plateau large, 4 battes, chambre forte et noyau magnétique",
		"modele": "res://assets/modeles/cyber.glb",
		"regles": "res://scripts/tables/cyber/regles_cyber.gd",
		"ecran": "res://scripts/tables/cyber/ecran_cyber.gd",
		"sons": "cyber",
		"salle": "res://assets/modeles/salle_neon.glb",
		"apercu": "res://assets/interface/tables/cyber.jpg",
		"couleur": Color(0.2, 0.9, 1.0),
	},
	{
		"id": "manga",
		"teinte": 0.8,
		"nom": "SAKURA STRIKE",
		"accroche": "Héros, dragon, masques oni, sanctuaire et combos",
		"modele": "res://assets/modeles/manga.glb",
		"regles": "res://scripts/tables/manga/regles_manga.gd",
		"ecran": "res://scripts/tables/manga/ecran_manga.gd",
		"sons": "manga",
		"salle": "res://assets/modeles/salle_manga.glb",
		"apercu": "res://assets/interface/tables/manga.jpg",
		"couleur": Color(1.0, 0.4, 0.65),
	},
	{
		"id": "inca",
		"teinte": 0.8,
		"nom": "MACHU PICCHU",
		"accroche": "Méga rampe sur les sommets, temple du soleil et cité d'or",
		"modele": "res://assets/modeles/inca.glb",
		"regles": "res://scripts/tables/inca/regles_inca.gd",
		"ecran": "res://scripts/tables/inca/ecran_inca.gd",
		"sons": "inca",
		"salle": "res://assets/modeles/salle_inca.glb",
		"apercu": "res://assets/interface/tables/inca.jpg",
		"couleur": Color(1.0, 0.72, 0.15),
	},
	{
		"id": "arcade",
		"teinte": 0.8,
		"nom": "PIXEL QUEST",
		"accroche": "Rétro arcade : héros pixel, boss dragon et pièces à gogo",
		"modele": "res://assets/modeles/arcade.glb",
		"regles": "res://scripts/tables/arcade/regles_arcade.gd",
		"ecran": "res://scripts/tables/arcade/ecran_arcade.gd",
		"sons": "arcade",
		"salle": "res://assets/modeles/salle_arcade.glb",
		"apercu": "res://assets/interface/tables/arcade.jpg",
		"couleur": Color(1.0, 0.3, 0.75),
	},
	{
		"id": "ascension",
		"nom": "LA CITADELLE",
		"accroche": "Mode ascension : 100 m de flipper à gravir jusqu'au trône",
		"modele": "res://assets/modeles/ascension.glb",
		"regles": "res://scripts/tables/ascension/regles_ascension.gd",
		"ecran": "res://scripts/tables/ascension/ecran_ascension.gd",
		"sons": "ascension",
		"exterieur": true,
		"apercu": "res://assets/interface/tables/ascension.jpg",
		"couleur": Color(0.95, 0.7, 0.3),
	},
	{
		"id": "dragon",
		"teinte": 0.8,
		"nom": "L'ANTRE DU DRAGON",
		"accroche": "Donjon, dé à 20 faces, gelée vorace et dragon cracheur de feu",
		"modele": "res://assets/modeles/dragon.glb",
		"regles": "res://scripts/tables/dragon/regles_dragon.gd",
		"ecran": "res://scripts/tables/dragon/ecran_dragon.gd",
		"sons": "dragon",
		"salle": "res://assets/modeles/salle_taverne.glb",
		"apercu": "res://assets/interface/tables/dragon.jpg",
		"couleur": Color(1.0, 0.35, 0.1),
	},
	{"id": "table_9", "nom": "TABLE 9", "accroche": "Bientôt disponible"},
	{"id": "table_10", "nom": "TABLE 10", "accroche": "Bientôt disponible"},
]


static func disponible(i: int) -> bool:
	return i >= 0 and i < LISTE.size() and LISTE[i].has("modele")


static func index_de(id: String) -> int:
	for i in LISTE.size():
		if LISTE[i]["id"] == id:
			return i
	return 0
