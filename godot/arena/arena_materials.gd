@tool
## The Veritas - the look of every surface of the Lux Arena.
##
## Each material has a base colour, a glow and a transparency (the same values the
## C++ generator wrote into lux_arena.mtl). Stone, ground, wood, roofs and leaves
## also get a texture from res://textures/ (the LibreQuake set the Quake version
## uses), with crisp, blocky pixels up close for the old-game look.
##
## To try your own texture: replace the PNG in res://textures/ with one of the same
## name (square, seamless, 128 or 256 pixels), then rebuild the arena.
class_name ArenaMaterials
extends RefCounted

## How bright the textures appear. The arena is lit for a dark night; raise this
## (up to 1.0) for brighter stone and sand, lower it for an even gloomier look.
const TEXTURE_SHADE := 0.6
## Crisp pixels up close (the old-game look). Set false for smooth, blurred textures.
const RETRO_PIXELS := true

## name: [base colour, glow colour, opacity]
const BASE := {
	"terrain": [Color(0.55, 0.32, 0.16), Color.BLACK, 1.0],   # orange sand (under its texture)
	"rock": [Color(0.07, 0.06, 0.08), Color.BLACK, 1.0],
	"stone": [Color(0.13, 0.11, 0.16), Color.BLACK, 1.0],
	"rimstone": [Color(0.12, 0.11, 0.14), Color.BLACK, 1.0],
	"housestone": [Color(0.15, 0.12, 0.12), Color.BLACK, 1.0],
	"plazastone": [Color(0.14, 0.12, 0.15), Color.BLACK, 1.0],
	"obelisk": [Color(0.04, 0.04, 0.06), Color(0, 0, 0.02), 1.0],
	"tree": [Color(0.02, 0.05, 0.04), Color.BLACK, 1.0],
	"glow": [Color(1.0, 0.55, 0.15), Color(1.0, 0.55, 0.15), 1.0],
	"path": [Color(0.95, 0.22, 0.04), Color(1.0, 0.25, 0.04), 1.0],
	"gold": [Color(0.95, 0.70, 0.20), Color(0.8, 0.55, 0.1), 1.0],
	"dome": [Color(0.85, 0.92, 1.0), Color(0, 0.01, 0.03), 0.10],
	"glassframe": [Color(0.14, 0.18, 0.28), Color(0.05, 0.09, 0.20), 1.0],
	"domerib": [Color(0.4, 0.55, 1.0), Color(0.3, 0.45, 1.0), 1.0],
	"domeweb": [Color(0.6, 0.35, 1.0), Color(0.5, 0.25, 1.0), 1.0],
	"lake": [Color(0.08, 0.13, 0.30), Color(0.01, 0.02, 0.06), 1.0],
	"cloud": [Color(0.30, 0.29, 0.40), Color(0.05, 0.05, 0.09), 0.9],
	"mist": [Color(0.70, 0.65, 0.75), Color(0.08, 0.06, 0.10), 0.18],
	"waterfall": [Color(0.50, 0.40, 1.0), Color(0.50, 0.35, 1.0), 0.7],
	"planet": [Color(0.10, 0.10, 0.14), Color.BLACK, 1.0],
	"moon": [Color(0.30, 0.20, 0.15), Color(0.10, 0.05, 0.02), 1.0],
	"atmo": [Color(0.35, 0.25, 0.80), Color(0.25, 0.15, 0.70), 0.12],
	"asteroid": [Color(0.15, 0.13, 0.12), Color.BLACK, 1.0],
	"trunk": [Color(0.07, 0.045, 0.035), Color.BLACK, 1.0],
	"banner": [Color(0.40, 0.02, 0.04), Color(0.06, 0, 0.01), 1.0],
	"crystal": [Color(0.60, 0.30, 1.0), Color(0.50, 0.20, 1.0), 1.0],
	"planetring": [Color(0.45, 0.38, 0.32), Color(0.05, 0.04, 0.03), 0.8],
	"shieldlight": [Color(1.0, 0.92, 0.70), Color(1.0, 0.88, 0.60), 0.25],
	"shielddark": [Color(0.12, 0.02, 0.20), Color(0.20, 0.04, 0.40), 0.45],
	"lane": [Color(0.11, 0.09, 0.12), Color(0.01, 0, 0.01), 1.0],
	"trail": [Color(0.17, 0.05, 0.04), Color(0.02, 0, 0), 1.0],
	"shadowtree": [Color(0.015, 0.01, 0.03), Color.BLACK, 1.0],
	"shadowmist": [Color(0.06, 0.02, 0.10), Color(0.03, 0, 0.06), 0.35],
	"brick": [Color(0.30, 0.08, 0.06), Color.BLACK, 1.0],
	"tile": [Color(0.40, 0.15, 0.09), Color.BLACK, 1.0],
	"roof": [Color(0.10, 0.11, 0.14), Color.BLACK, 1.0],
	"rooftile": [Color(0.08, 0.22, 0.16), Color.BLACK, 1.0],
	"plaster": [Color(0.62, 0.60, 0.56), Color.BLACK, 1.0],
	"earth": [Color(0.20, 0.10, 0.07), Color.BLACK, 1.0],
	"iron": [Color(0.04, 0.04, 0.045), Color.BLACK, 1.0],
	"gaslight": [Color(1.0, 0.78, 0.45), Color(1.0, 0.72, 0.38), 1.0],
	"scorch": [Color(0.02, 0.015, 0.015), Color.BLACK, 1.0],
	"leafred": [Color(0.20, 0.02, 0.03), Color(0.01, 0, 0), 1.0],
	"leafcedar": [Color(0.03, 0.07, 0.06), Color.BLACK, 1.0],
	"willow": [Color(0.05, 0.09, 0.04), Color.BLACK, 1.0],
	"solis": [Color(1.0, 0.78, 0.30), Color(1.0, 0.70, 0.25), 1.0],
	"solisrays": [Color(1.0, 0.85, 0.45), Color(1.0, 0.80, 0.40), 1.0],
	"luna": [Color(0.70, 0.80, 1.0), Color(0.55, 0.65, 1.0), 1.0],
	"lunadark": [Color(0.25, 0.30, 0.45), Color(0.10, 0.12, 0.25), 1.0],
	"lunahalo": [Color(0.60, 0.70, 1.0), Color(0.45, 0.55, 1.0), 1.0],
	"orbit": [Color(0.85, 0.80, 0.70), Color(0.50, 0.45, 0.40), 0.6],
	"star": [Color(1, 1, 1), Color(1, 1, 1), 1.0],
	"starwarm": [Color(1.0, 0.8, 0.55), Color(1.0, 0.8, 0.55), 1.0],
	"galaxyA": [Color(0.95, 0.40, 0.80), Color(0.85, 0.35, 0.75), 1.0],
	"galaxyB": [Color(0.70, 0.78, 1.0), Color(0.60, 0.70, 1.0), 1.0],
	"galaxycore": [Color(1.0, 0.90, 0.75), Color(1.0, 0.90, 0.70), 1.0],
	"nebula": [Color(0.55, 0.20, 0.65), Color(0.40, 0.12, 0.50), 0.12],
}

## name: [texture file in res://textures/, metres per repeat]
const TEXTURES := {
	"terrain": ["sand_orange", 8.0],
	"lane": ["cobble", 3.0],
	"trail": ["gravel", 3.0],
	"earth": ["earth", 4.0],
	"rock": ["rock", 6.0],
	"stone": ["castle_stone", 3.0],
	"rimstone": ["rim_stone", 5.0],
	"housestone": ["house_stone", 3.0],
	"plazastone": ["plaza_stone", 4.0],
	"obelisk": ["obelisk_black", 4.0],
	"brick": ["red_brick", 3.0],
	"plaster": ["plaster_white", 3.0],
	"scorch": ["scorch", 3.0],
	"roof": ["slate", 3.0],
	"rooftile": ["green_shingle", 3.0],
	"tile": ["terracotta", 3.0],
	"trunk": ["bark", 2.0],
	"tree": ["leaves_pine", 3.0],
	"shadowtree": ["leaves_shadow", 3.0],
	"leafred": ["leaves_red", 3.0],
	"leafcedar": ["leaves_cedar", 3.0],
	"willow": ["leaves_willow", 3.0],
	"iron": ["iron", 1.5],
	"gold": ["gold", 1.0],
}

## Glow strength, as in the Blender script.
const GLOW := {"glow": 1.4, "path": 1.1, "gaslight": 2.2, "gold": 1.5, "domerib": 2.0, "domeweb": 2.0,
		"star": 4.0, "starwarm": 4.0, "galaxycore": 4.0, "crystal": 2.5, "shieldlight": 3.0,
		"shielddark": 2.0, "solis": 4.0, "solisrays": 3.0, "luna": 3.0, "lunahalo": 2.5, "waterfall": 1.5}
const METAL := {"iron": 0.7, "gold": 0.8}
const ROUGH := {"dome": 0.05, "lake": 0.2, "iron": 0.5, "gold": 0.35, "obelisk": 0.6}


## Metres per texture repeat (used for the texture coordinates).
static func tile_of(name: String) -> float:
	return TEXTURES[name][1] if TEXTURES.has(name) else 2.0


static func make(name: String, vertex_shading: bool) -> StandardMaterial3D:
	var row: Array = BASE.get(name, [Color(0.5, 0.5, 0.5), Color.BLACK, 1.0])
	var kd: Color = row[0]
	var ke: Color = row[1]
	var alpha: float = row[2]
	var m := StandardMaterial3D.new()
	m.resource_name = name
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.metallic = METAL.get(name, 0.0)
	m.roughness = ROUGH.get(name, 0.9)
	m.albedo_color = Color(kd.r, kd.g, kd.b, alpha)
	if TEXTURES.has(name):
		var path := "res://textures/%s.png" % TEXTURES[name][0]
		var tex: Texture2D = load(path) if ResourceLoader.exists(path) else null
		if tex:
			m.albedo_texture = tex
			m.albedo_color = Color(TEXTURE_SHADE, TEXTURE_SHADE, TEXTURE_SHADE, alpha)
			m.texture_filter = (BaseMaterial3D.TEXTURE_FILTER_NEAREST_WITH_MIPMAPS if RETRO_PIXELS
					else BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS)
	if vertex_shading:
		# The ground's vertices carry its shading (dark under the trees, by the water, at the rim).
		m.vertex_color_use_as_albedo = true
	if maxf(ke.r, maxf(ke.g, ke.b)) > 0.001:
		m.emission_enabled = true
		m.emission = Color(minf(ke.r, 1.0), minf(ke.g, 1.0), minf(ke.b, 1.0))
		m.emission_energy_multiplier = GLOW.get(name, 1.5)
	if alpha < 0.99:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return m
