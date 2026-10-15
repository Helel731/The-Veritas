@tool
## The Veritas - builds the Lux Arena, in Godot's own language.
##
## This is the arena generator (formerly lux_arena.cpp, C++) rewritten in GDScript.
## It lays out the lanes, trails, rivers, castles and groves, then builds every
## shape of the arena: the ground, water, lanes, the rim wall, the dome, the plaza,
## the Dark Obelisk and the Key, seven castles of seven ages, villages, gas lamps,
## the forest, the underside of the island and the far sky.
##
## Units are metres, Y is up. The island is 520 m across (radius R = 260).
## Usage:  var arena: Node3D = ArenaGenerator.new().build()
## (or run tools/build_arena.gd in the editor, which saves the result as a scene).
##
## Left out on purpose: the floating lanterns that hung inside the dome, and - for
## now - Solis and Luna (set with_solis_luna to bring them back).
class_name ArenaGenerator
extends RefCounted

const R := 260.0                 # radius of the floating island (m)
const KL := R / 200.0            # layout scale against the hand-designed 400 m plan
const S := R / 100.0             # scale relative to the first, 200 m versions
const LANE_R := 0.72 * R         # ring-lane radius = each base's distance from the centre
const LANE_W := 12.0             # lane width
const TRAIL_W := 5.0             # jungle trail width
const RIVER_W := 6.0             # river and moat width
const PLAZA_R := 24.0            # central plaza radius
const SPAWN_R := 10.0            # spawn platform inside each base castle
const BASE_ZONE := 50.0          # base castle + moat
const MOAT_R := 47.0
const LAKE_X := 0.0
const LAKE_Z := -0.45 * R        # the contested north lake
const LAKE_R := 18.0
const SOUTH_CASTLE_Z := 0.45 * R # the contested south castle
const DOME_Y0 := 6.0
const DOME_H := 150.0
const DOME_TOP := DOME_Y0 + DOME_H
const DOME_R := R + 4.0
const OB_TOP := DOME_TOP - 18.0  # the obelisk's tip, just under the glass
const KEY_Y := OB_TOP + 2.0      # bottom of the floating Key
const RIM_N := 320               # rim wall segments
const PS := PLAZA_R / 19.0       # plaza scale against the first design
const OB_BASE := 9.0             # obelisk half-widths (m) and pyramidion height
const OB_NECK := 4.2
const OB_CAP := 13.0
const ORBIT_R := R + 10.0
const ORBIT_Y := 105.0
const FIELD_N := 521           # distance-field samples per side, 1 m apart over [-R, R]

enum { CONCENTRIC, BASTION, GOTHIC, CASTRUM, JAPANESE, NORMAN, KREMLIN }

## Different numbers give different forests, rocks, clouds and galaxies.
var world_seed := 1337
## 0.6 low, 1.0 medium, 1.6 high: how many trees, rocks and segments.
var detail := 1.0
var with_solis_luna := false
## The planets, galaxies, comet and stars around the island.
var with_space := true
## Called with a line of text as the build goes on (for progress messages).
var progress := Callable()

var rng := RandomNumberGenerator.new()
var m: ArenaMesh
var worn := false   # true while building the battle-worn base castles

# castles
var cx := PackedFloat32Array()
var cz := PackedFloat32Array()
var cr := PackedFloat32Array()
var ctype := PackedInt32Array()
# village houses (yaw = facing angle)
var hx := PackedFloat32Array()
var hz := PackedFloat32Array()
var hyaw := PackedFloat32Array()
# shadow groves
var gx := PackedFloat32Array()
var gz := PackedFloat32Array()
var gsize := PackedFloat32Array()
# centre lines (y = water level for rivers and moats)
var lanes: Array[PackedVector3Array] = []
var trails: Array[PackedVector3Array] = []
var streams: Array[PackedVector3Array] = []
var moats: Array[PackedVector3Array] = []
# distances to the nearest lane / trail / river, and that river's water level, on a 1 m grid
var lane_field := PackedFloat32Array()
var trail_field := PackedFloat32Array()
var river_field := PackedFloat32Array()
var level_field := PackedFloat32Array()
# tree trunks already placed (5 m cells), so trees keep their distance
var trunk_cells := {}
var _none: Array[Vector3] = []

var _t0 := 0


# =============================================================== build ====

func build() -> Node3D:
	_t0 = Time.get_ticks_msec()
	rng.seed = world_seed
	m = ArenaMesh.new()
	m.rng = rng

	_plan_layout()
	_say("layout planned")
	_build_fields()
	_say("distance fields ready")
	_plan_villages()

	_build_terrain()
	_say("ground")
	m.stone_alias = "rimstone"      # culverts in the rim wall
	_build_water()
	m.stone_alias = "plazastone"
	_build_lanes()
	_build_spawns()
	m.stone_alias = ""
	_build_underside()
	m.stone_alias = "rimstone"
	_build_rim_wall()
	m.stone_alias = ""
	_say("water, lanes, rim wall")
	_build_dome()
	m.stone_alias = "plazastone"
	_build_obelisk_and_key()
	m.stone_alias = ""
	_build_castles()
	_say("dome, obelisk, castles")
	var bz0 := LAKE_Z + LAKE_R + 8.0
	var bz1 := LAKE_Z - LAKE_R - 8.0   # bridge over the north lake
	m.stone_alias = "plazastone"
	_bridge(0, bz0, 0, bz1, 4.4)
	_bridge_tower(0, bz0, 0, bz1, 4.4)
	m.stone_alias = "housestone"
	_build_villages()
	m.stone_alias = ""
	_build_lamps()
	_build_forest_and_rocks()
	_say("villages, lamps, forest")
	if with_solis_luna:
		_build_solis_luna()

	# detail pass
	_build_underside_details()
	_build_dome_details()
	m.stone_alias = "plazastone"
	_build_plaza_details()
	m.stone_alias = ""
	_build_wilds()
	_build_key_shield()

	if with_space:   # the sky scales with the arena so the planets and galaxies keep their distance
		var sky := m.mark()
		_build_space()
		_build_space_details()
		m.transform_since(sky, _scale_sky)
	_say("details and sky: %d vertices, %d polygons" % [m.verts.size(), m.face_len.size()])

	var root := m.to_node(progress)
	_say("done")
	return root


func _scale_sky(p: Vector3) -> Vector3:
	return p * S


func _say(text: String) -> void:
	var line := "Lux Arena: %s (%.0f s)" % [text, (Time.get_ticks_msec() - _t0) / 1000.0]
	if progress.is_valid():
		progress.call(line)
	else:
		print(line)


# ================================================================ math ====

func U(a: float, b: float) -> float:   # the scene's random stream
	return rng.randf_range(a, b)


func D(n: float) -> int:   # scale a count by the detail level
	return maxi(3, roundi(n * detail))


static func smooth(e0: float, e1: float, x: float) -> float:   # works for e0 > e1 too
	var t := clampf((x - e0) / (e1 - e0), 0.0, 1.0)
	return t * t * (3.0 - 2.0 * t)


static func hyp(a: float, b: float) -> float:
	return sqrt(a * a + b * b)


static func polar(r: float, deg: float, y := 0.0) -> Vector3:
	var a := deg_to_rad(deg)
	return Vector3(r * cos(a), y, r * sin(a))


static func P(r: float, deg: float, y := 0.0) -> Vector3:   # the hand-designed plan, scaled out
	return polar(r * KL, deg, y)


func hash2(x: int, z: int) -> float:
	var h := (x * 374761393 + z * 668265263 + world_seed * 2246822519) & 0xFFFFFFFF
	h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
	return float(h ^ (h >> 16)) / 4294967295.0


func vnoise(x: float, z: float) -> float:   # smooth value noise in [0, 1]
	var xi := floori(x)
	var zi := floori(z)
	var fx := x - xi
	var fz := z - zi
	fx = fx * fx * (3.0 - 2.0 * fx)
	fz = fz * fz * (3.0 - 2.0 * fz)
	var a := hash2(xi, zi)
	var b := hash2(xi + 1, zi)
	var c := hash2(xi, zi + 1)
	var d := hash2(xi + 1, zi + 1)
	return lerpf(lerpf(a, b, fx), lerpf(c, d, fx), fz)


func fbm(x: float, z: float, oct: int) -> float:   # fractal noise in about [-1, 1]
	var s := 0.0
	var amp := 0.5
	var f := 1.0
	for i in oct:
		s += amp * (vnoise(x * f, z * f) * 2.0 - 1.0)
		f *= 2.03
		amp *= 0.5
	return s * 2.0


# ============================================================== layout ====

## Smooth curve through control points (Catmull-Rom), sampled about every 2 m.
static func curve(c: Array) -> PackedVector3Array:
	var out := PackedVector3Array()
	var n_c := c.size()
	for i in n_c - 1:
		var p0: Vector3 = c[i - 1 if i > 0 else 0]
		var p1: Vector3 = c[i]
		var p2: Vector3 = c[i + 1]
		var p3: Vector3 = c[mini(n_c - 1, i + 2)]
		var n := maxi(2, int(hyp(p2.x - p1.x, p2.z - p1.z) / 2.0))
		for k in n:
			var t := float(k) / n
			var t2 := t * t
			var t3 := t2 * t
			out.append((p1 * 2.0 + (p2 - p0) * t + (p0 * 2.0 - p1 * 5.0 + p2 * 4.0 - p3) * t2
					+ (p1 * 3.0 - p0 - p2 * 3.0 + p3) * t3) * 0.5)
	out.append(c[-1])
	return out


func _add_castle(x: float, z: float, r: float, kind: int) -> void:
	cx.append(x)
	cz.append(z)
	cr.append(r)
	ctype.append(kind)


## Lanes, trails, rivers, castles and groves. One quadrant (south-east, x > 0, z > 0)
## is designed by hand and mirrored into the other three, so the west and east teams
## get identical ground; north and south differ only in which castles stand there and
## where the rivers rise.
func _plan_layout() -> void:
	# Lanes: the mid lane from each spawn platform to the plaza, and the ring through both bases.
	lanes.append(curve([Vector3(-LANE_R + SPAWN_R - 1, 0, 0), Vector3(-PLAZA_R + 1, 0, 0)]))
	lanes.append(curve([Vector3(PLAZA_R - 1, 0, 0), Vector3(LANE_R - SPAWN_R + 1, 0, 0)]))
	var ring := PackedVector3Array()
	for i in 289:
		ring.append(polar(LANE_R, i * 1.25))
	lanes.append(ring)

	var hub := P(78, 40)                       # inner jungle crossroads
	var jungle := P(112, 32)
	var outer := P(174, 42)
	var jf := Vector3(-jungle.x, 0, -jungle.z).normalized()   # toward the plaza
	var js := Vector3(-jf.z, 0, jf.x)                         # sideways
	var of := Vector3(-outer.x, 0, -outer.z).normalized()
	var quad := [
		[P(25, 45), P(50, 44), hub],                                             # plaza stairs -> hub
		[P(92, 0), P(86, 18), hub, P(108, 56), polar(LANE_R, 64)],               # mid lane -> hub -> ring lane
		[hub, P(72, 62), P(62, 80), Vector3(0, 0, 62 * KL)],                     # hub -> axis trail
		[polar(LANE_R, 16), P(122, 18), P(104, 16), P(86, 18)],                  # ring lane -> mid-lane trail
		[hub, jungle + jf * 22.0, jungle + jf * 15.0],                           # hub -> jungle castle front gate
		[polar(LANE_R, 28), P(160, 30), outer + of * 4.0, P(166, 54), polar(LANE_R, 58)],  # outer loop through a castle
		[P(48, 44), P(46, 24), P(55, 8), P(64, 0)],                              # stealth flank onto the mid lane
		[P(108, 56), jungle - js * 20.0, jungle - js * 11.0],                    # jungle castle side gate
	]
	var grove_plan := [[60.0, 24.0, 8.0], [118.0, 76.0, 7.0], [186.0, 30.0, 6.0]]
	for q in [[1, 1], [-1, 1], [1, -1], [-1, -1]]:
		var sx: float = q[0]
		var sz: float = q[1]
		for t in quad:
			var pts := []
			for v in t:
				pts.append(Vector3(v.x * sx, v.y, v.z * sz))
			trails.append(curve(pts))
		var south := sz > 0
		_add_castle(jungle.x * sx, jungle.z * sz, 21, JAPANESE if south else CASTRUM)
		_add_castle(outer.x * sx, outer.z * sz, 18, KREMLIN if south else NORMAN)
		for g in grove_plan:
			var w := P(g[0], g[1])
			gx.append(w.x * sx)
			gz.append(w.z * sz)
			gsize.append(g[2] * 1.15)

	# Rivers (y = water level, falling toward the rim): two from springs beside the
	# south castle, two from the north lake.
	var lake := Vector3(LAKE_X, 0, LAKE_Z)
	var n1 := P(104, -64, 2.5)
	var shore := lake + Vector3(n1.x - lake.x, 0, n1.z - lake.z).normalized() * (LAKE_R + 1.0)
	var south_river := [P(88, 74, 3.4), P(104, 64, 3.1), P(122, 60, 2.8),
			polar(LANE_R, 55, 2.5), P(168, 50, 2.2), polar(R - 6, 50, 2.0)]
	var north_river := [Vector3(shore.x, 2.6, shore.z), n1, P(122, -60, 2.4),
			polar(LANE_R, -55, 2.2), P(168, -50, 2.0), polar(R - 6, -50, 1.9)]
	for sx: float in [1.0, -1.0]:
		for r in [south_river, north_river]:
			var pts := []
			for v in r:
				pts.append(Vector3(v.x * sx, v.y, v.z))
			streams.append(curve(pts))
	# Moats around both bases.
	for sx: float in [-1.0, 1.0]:
		var moat := PackedVector3Array()
		for i in 121:
			moat.append(Vector3(sx * LANE_R, 2.4, 0) + polar(MOAT_R, i * 3.0))
		moats.append(moat)
	# Axis trails: plaza -> lake bridge -> north lane, and plaza -> south castle gate.
	trails.append(curve([Vector3(0, 0, -PLAZA_R - 1), Vector3(0, 0, -62 * KL), Vector3(0, 0, LAKE_Z + LAKE_R + 8)]))
	trails.append(curve([Vector3(0, 0, LAKE_Z - LAKE_R - 8), Vector3(0, 0, -LANE_R)]))
	trails.append(curve([Vector3(0, 0, PLAZA_R + 1), Vector3(0, 0, 62 * KL), Vector3(0, 0, SOUTH_CASTLE_Z - 15)]))
	# The base castles and the contested south castle.
	_add_castle(-LANE_R, 0, 44, CONCENTRIC)
	_add_castle(LANE_R, 0, 44, BASTION)
	_add_castle(0, SOUTH_CASTLE_Z, 16, GOTHIC)


# ------------------------------------------------------ distance fields ----
# The distance from every point of a 1 m grid to the nearest lane, trail and river
# centre line (and that river's water level), so the ground and the scenery can ask
# cheaply. Worked out by seeding the cells along each line and then sweeping the
# nearest line point across the grid, forward and back.

var _fd := PackedFloat32Array()
var _fx := PackedFloat32Array()
var _fz := PackedFloat32Array()
var _fl := PackedFloat32Array()


func _build_fields() -> void:
	_field(lanes)
	lane_field = _fd
	_field(trails)
	trail_field = _fd
	var water: Array[PackedVector3Array] = []
	water.append_array(streams)
	water.append_array(moats)
	_field(water)
	river_field = _fd
	level_field = _fl


func _field(lines: Array[PackedVector3Array]) -> void:
	var n := FIELD_N
	_fd = PackedFloat32Array()
	_fd.resize(n * n)
	_fd.fill(1e9)
	_fx = PackedFloat32Array()
	_fx.resize(n * n)
	_fz = PackedFloat32Array()
	_fz.resize(n * n)
	_fl = PackedFloat32Array()
	_fl.resize(n * n)
	_fl.fill(2.4)
	# seed: exact distances within 2 m of every segment
	for L: PackedVector3Array in lines:
		for i in L.size() - 1:
			var a: Vector3 = L[i]
			var b: Vector3 = L[i + 1]
			var ax := b.x - a.x
			var az := b.z - a.z
			var l2 := ax * ax + az * az
			var i0 := clampi(floori(minf(a.x, b.x) + R - 2), 0, n - 1)
			var i1 := clampi(ceili(maxf(a.x, b.x) + R + 2), 0, n - 1)
			var j0 := clampi(floori(minf(a.z, b.z) + R - 2), 0, n - 1)
			var j1 := clampi(ceili(maxf(a.z, b.z) + R + 2), 0, n - 1)
			for j in range(j0, j1 + 1):
				var z := j - R
				for ii in range(i0, i1 + 1):
					var x := ii - R
					var t := clampf(((x - a.x) * ax + (z - a.z) * az) / l2, 0.0, 1.0) if l2 > 0.0 else 0.0
					var qx := a.x + ax * t
					var qz := a.z + az * t
					var d := hyp(x - qx, z - qz)
					var k := j * n + ii
					if d < _fd[k]:
						_fd[k] = d
						_fx[k] = qx
						_fz[k] = qz
						_fl[k] = lerpf(a.y, b.y, t)
	# sweep forward, then back
	for j in n:
		for ii in n:
			var k := j * n + ii
			if ii > 0:
				_relax(k, k - 1, ii, j)
			if j > 0:
				_relax(k, k - n, ii, j)
				if ii > 0:
					_relax(k, k - n - 1, ii, j)
				if ii < n - 1:
					_relax(k, k - n + 1, ii, j)
		for ii in range(n - 2, -1, -1):
			_relax(j * n + ii, j * n + ii + 1, ii, j)
	for j in range(n - 1, -1, -1):
		for ii in range(n - 1, -1, -1):
			var k := j * n + ii
			if ii < n - 1:
				_relax(k, k + 1, ii, j)
			if j < n - 1:
				_relax(k, k + n, ii, j)
				if ii < n - 1:
					_relax(k, k + n + 1, ii, j)
				if ii > 0:
					_relax(k, k + n - 1, ii, j)
		for ii in range(1, n):
			_relax(j * n + ii, j * n + ii - 1, ii, j)


func _relax(k: int, kn: int, ii: int, j: int) -> void:
	if _fd[kn] >= 1e8:
		return
	var d := hyp(ii - R - _fx[kn], j - R - _fz[kn])
	if d < _fd[k]:
		_fd[k] = d
		_fx[k] = _fx[kn]
		_fz[k] = _fz[kn]
		_fl[k] = _fl[kn]


static func sample_field(f: PackedFloat32Array, x: float, z: float) -> float:
	var fx := clampf(x + R, 0.0, FIELD_N - 1.001)
	var fz := clampf(z + R, 0.0, FIELD_N - 1.001)
	var i := int(fx)
	var j := int(fz)
	var u := fx - i
	var v := fz - j
	var k := j * FIELD_N + i
	return lerpf(lerpf(f[k], f[k + 1], u), lerpf(f[k + FIELD_N], f[k + FIELD_N + 1], u), v)


func lane_dist(x: float, z: float) -> float:
	return sample_field(lane_field, x, z)


func trail_dist(x: float, z: float) -> float:
	return sample_field(trail_field, x, z)


func river_dist(x: float, z: float) -> float:
	return sample_field(river_field, x, z)


func river_level(x: float, z: float) -> float:
	return sample_field(level_field, x, z)


static func base_dist(x: float, z: float) -> float:
	return minf(hyp(x - LANE_R, z), hyp(x + LANE_R, z))


func path_clear(x: float, z: float) -> float:
	return minf(lane_dist(x, z) - LANE_W / 2, trail_dist(x, z) - TRAIL_W / 2)


## Gentle, walkable ground everywhere: no cliffs or ridges in the jungle.
## `carve` = false gives the ground as if no river ran there (lane decks use it).
func terrain_y(x: float, z: float, carve := true) -> float:
	var r := sqrt(x * x + z * z)
	var h := 5.0 + 2.2 * fbm(x * 0.035, z * 0.035, 4) + 1.4 * fbm(x * 0.011 + 5, z * 0.011 - 2, 3)
	var lane_h := 4.5 + 0.6 * fbm(x * 0.015 + 3, z * 0.015, 3)
	h = lerpf(h, lane_h, smooth(LANE_W / 2 + 18, LANE_W / 2 + 1, lane_dist(x, z)))   # wide, gentle lane shoulders
	h = lerpf(h, 3.0, smooth(R - 10, R, r))                                        # settle to rim height
	h = lerpf(h, 4.0, smooth(PLAZA_R + 4, PLAZA_R - 4, r))                         # central plaza
	h = lerpf(h, 4.5, smooth(BASE_ZONE + 8, BASE_ZONE - 2, base_dist(x, z)))       # base castles
	var dl := hyp(x - LAKE_X, z - LAKE_Z)
	h = lerpf(h, 2.0, smooth(LAKE_R + 16, LAKE_R, dl))                             # lake basin, gently shelving
	for i in cx.size():
		if ctype[i] != CONCENTRIC and ctype[i] != BASTION:
			h = lerpf(h, 5.0, smooth(cr[i] + 8, cr[i] + 1, hyp(x - cx[i], z - cz[i])))
	if carve:   # rivers and moats: sloping banks, then a wadeable channel 0.9 m deep
		var d := river_dist(x, z)
		var wl := river_level(x, z)
		var hw := RIVER_W / 2
		h = lerpf(h, minf(h, wl + 0.6), smooth(hw + 20, hw + 1.5, d))
		h = lerpf(h, wl - 0.9, smooth(hw + 1.5, hw - 2.5, d))
	return h


static func in_lake(x: float, z: float, margin := 0.0) -> bool:
	return hyp(x - LAKE_X, z - LAKE_Z) < LAKE_R + margin


## Keep scenery off lanes, trails, water, the plaza, bases, castles and houses.
## `pad` widens the clearance kept around lanes and trails.
func blocked(x: float, z: float, pad := 0.0) -> bool:
	var r := hyp(x, z)
	if r < PLAZA_R + 3 or r > R - 3:
		return true
	if in_lake(x, z, 2):
		return true
	if base_dist(x, z) < BASE_ZONE + 1:
		return true
	if lane_dist(x, z) < LANE_W / 2 + 2.5 + pad:
		return true
	if trail_dist(x, z) < TRAIL_W / 2 + 1.2 + pad:
		return true
	if river_dist(x, z) < RIVER_W / 2 + 1.5:
		return true
	for i in cx.size():
		if hyp(x - cx[i], z - cz[i]) < cr[i] + 2:
			return true
	for i in hx.size():
		if hyp(x - hx[i], z - hz[i]) < 4.5:
			return true
	return false


func grove_at(x: float, z: float) -> float:   # 1 inside a shadow grove, fading to 0 just past its edge
	var g := 0.0
	for i in gx.size():
		g = maxf(g, smooth(gsize[i] + 3, gsize[i] - 2, hyp(x - gx[i], z - gz[i])))
	return g


# tree trunks: a 5 m grid of the trunks already standing
func _trunk_clear(x: float, z: float, gap: float) -> bool:
	var kx := floori(x / 5.0)
	var kz := floori(z / 5.0)
	for i in range(-1, 2):
		for j in range(-1, 2):
			var cell: Array = trunk_cells.get(Vector2i(kx + i, kz + j), [])
			for p in cell:
				if hyp(p.x - x, p.y - z) < gap:
					return false
	return true


func _trunk_add(x: float, z: float) -> void:
	var k := Vector2i(floori(x / 5.0), floori(z / 5.0))
	if not trunk_cells.has(k):
		trunk_cells[k] = []
	trunk_cells[k].append(Vector2(x, z))


# ====================================================== shared helpers ====

## Pointed-arch ("lancet") window: slab + gable cap. `base` = bottom centre.
func _lancet(base: Vector3, w: float, h: float, yaw: float) -> void:
	m.box(Vector3(base.x, base.y + h / 2, base.z), Vector3(w, h, 0.3), yaw)
	m.prism(Vector3(base.x, base.y + h + w * 0.45, base.z), Vector3(w, w * 0.9, 0.3), yaw)


## Where ribbons are left out: under the lake, the plaza and the base platforms.
static func _skip_ribbon(x: float, z: float) -> bool:
	return in_lake(x, z, 1) or hyp(x, z) < PLAZA_R - 0.5 or base_dist(x, z) < SPAWN_R - 0.5


## Flat ribbon that hugs the ground (lanes, trails, glowing edges), shifted sideways by
## `off`. Sampled every ~3 m across its width so no hump of ground pokes through.
func _ribbon(p: PackedVector3Array, w: float, lift: float, off := 0.0, carve := true) -> void:
	var cols := maxi(1, ceili(w / 3.0))
	var rows: Array[PackedInt32Array] = []
	var c := PackedVector3Array()
	var np := p.size()
	for i in np:
		var t := (p[i + 1] if i + 1 < np else p[i]) - (p[i - 1] if i > 0 else p[i])
		var l := hyp(t.x, t.z)
		if l < 1e-4:
			l = 1.0
		var nx := -t.z / l
		var nz := t.x / l
		var ccx := p[i].x + nx * off
		var ccz := p[i].z + nz * off
		var row := PackedInt32Array()
		for k in cols + 1:
			var o := w * (float(k) / cols - 0.5)
			var x := ccx + nx * o
			var z := ccz + nz * o
			row.append(m.vert(Vector3(x, terrain_y(x, z, carve) + lift, z)))
		rows.append(row)
		c.append(Vector3(ccx, 0, ccz))
	for i in np - 1:
		var mx := (c[i].x + c[i + 1].x) / 2
		var mz := (c[i].z + c[i + 1].z) / 2
		if _skip_ribbon(mx, mz):
			continue
		for k in cols:
			m.face_up(PackedInt32Array([rows[i][k], rows[i + 1][k], rows[i + 1][k + 1], rows[i][k + 1]]))


## Flat water surface along a river or moat centre line (y = water level).
func _water_ribbon(p: PackedVector3Array, w: float) -> void:
	var a := PackedInt32Array()
	var b := PackedInt32Array()
	var np := p.size()
	for i in np:
		var t := (p[i + 1] if i + 1 < np else p[i]) - (p[i - 1] if i > 0 else p[i])
		var l := hyp(t.x, t.z)
		if l < 1e-4:
			l = 1.0
		var nx := -t.z / l * w / 2
		var nz := t.x / l * w / 2
		a.append(m.vert(Vector3(p[i].x + nx, p[i].y, p[i].z + nz)))
		b.append(m.vert(Vector3(p[i].x - nx, p[i].y, p[i].z - nz)))
	for i in np - 1:
		var mx := (p[i].x + p[i + 1].x) / 2
		var mz := (p[i].z + p[i + 1].z) / 2
		if in_lake(mx, mz, -1) or hyp(mx, mz) > R - 1.5:
			continue
		m.face_up(PackedInt32Array([a[i], a[i + 1], b[i + 1], b[i]]))


# ============================================================ builders ====

func _build_terrain() -> void:
	m.use("terrain")
	var first := m.mark()
	m.grid(D(75 * S), D(200 * S), _terrain_pt, 1)
	m.color_since(first, _ground_shade)
	m.use("lake")
	m.frustum(Vector3(LAKE_X, 2.3, LAKE_Z), LAKE_R + 1, LAKE_R + 1, 0.3, 72)


func _terrain_pt(a: float, th: float) -> Vector3:
	var r := a * R
	var x := r * cos(th)
	var z := r * sin(th)
	return Vector3(x, terrain_y(x, z), z)


## The ground's shading: the forest floor darkens into shadow, deepest in the groves,
## the banks are damp and dark, and the sand fades toward the rim.
func _ground_shade(p: Vector3) -> Color:
	var k := lerpf(0.85, 1.1, 0.5 + 0.5 * fbm(p.x * 0.12, p.z * 0.12, 3))
	k *= 1.0 - 0.55 * smooth(3, 14, path_clear(p.x, p.z))                          # under the canopy
	k *= 1.0 - 0.6 * grove_at(p.x, p.z)                                            # deepest in the groves
	k *= 1.0 - 0.35 * smooth(RIVER_W / 2 + 6, RIVER_W / 2, river_dist(p.x, p.z))   # wet banks
	k *= 1.0 - 0.5 * smooth(R - 8, R, hyp(p.x, p.z))
	return Color(k, k, k)


# ---- rivers and moats: water, spring pools, fords, culverts and waterfalls ----
func _build_water() -> void:
	m.use("lake")
	for L: PackedVector3Array in streams:
		_water_ribbon(L, RIVER_W - 0.6)
	for L: PackedVector3Array in moats:
		_water_ribbon(L, RIVER_W - 0.6)
	for L: PackedVector3Array in streams:
		var a := L[0]
		var e := L[-1]
		if not in_lake(a.x, a.z, 4):   # a spring pool where the river rises
			m.use("lake")
			m.frustum(Vector3(a.x, a.y - 0.3, a.z), 4.5, 4.5, 0.3, 24)
			m.use("rock")
			for k in 9:
				var t := k * TAU / 9
				m.box(Vector3(a.x + 5.2 * cos(t), a.y + 0.1, a.z + 5.2 * sin(t)), Vector3(1.4, 0.9, 1.1), t)
		# culvert where the river slips under the rim wall, and its waterfall outside
		var th := atan2(e.z, e.x)
		var c := cos(th)
		var sn := sin(th)
		var yaw := atan2(-c, -sn)
		var tng := Vector3(-sn, 0, c)
		var w := Vector3(c, 0, sn) * (R - 2.0)
		m.use("stone")   # a round-arched culvert mouth in the rim wall
		for sg: int in [-1, 1]:
			m.box(w + tng * (sg * (RIVER_W / 2 + 0.8)) + Vector3(0, 2.6, 0), Vector3(1.6, 5.2, 1.8), yaw)
		for k in 9:   # voussoirs of the arch
			var aa := PI * k / 8
			var ax := (RIVER_W / 2 + 0.8) * cos(aa)
			var ay := 5.2 + 2.4 * sin(aa)
			m.box(w + tng * ax + Vector3(0, ay, 0), Vector3(1.3, 1.1, 1.9), yaw)
		m.use("iron")   # grate across the water
		for k in range(-3, 4):
			m.box(w + tng * (k * 0.85) + Vector3(0, 3.6, 0) + Vector3(c, 0, sn) * 0.6, Vector3(0.14, 6.0, 0.14), yaw)
		for y: float in [1.8, 4.6]:
			m.box(w + Vector3(0, y, 0) + Vector3(c, 0, sn) * 0.6, Vector3(RIVER_W + 0.4, 0.16, 0.16), yaw)
		m.use("waterfall")
		m.box(Vector3((R + 1.6) * c, -28 * S, (R + 1.6) * sn), Vector3(RIVER_W - 1.0, 56 * S, 0.6), yaw)
	# stepping stones where trails ford a river
	m.use("rock")
	for T: PackedVector3Array in trails:
		for i in range(1, T.size() - 1):
			if river_dist(T[i].x, T[i].z) > RIVER_W / 2 - 0.5:
				continue
			var d := (T[i + 1] - T[i - 1]).normalized()
			var sd := Vector3(-d.z, 0, d.x)
			var lvl := river_level(T[i].x, T[i].z)
			var yaw := atan2(-d.z, d.x)
			for k in range(-1, 2):
				m.box(T[i] + sd * (k * 1.5) + Vector3(0, lvl + 0.1, 0), Vector3(1.0, 0.5, 1.1), yaw)


# ---- lanes and jungle trails ----
func _build_lanes() -> void:
	for L: PackedVector3Array in lanes:
		m.use("lane")
		_ribbon(L, LANE_W, 0.25, 0, false)   # lanes run level over rivers and moats (on decks)
		m.use("path")   # glowing edges
		for sgn: int in [-1, 1]:
			_ribbon(L, 0.6, 0.29, sgn * (LANE_W / 2 - 0.4), false)
		var run := 12.0   # lamp posts about every 24 m along both edges
		for i in range(1, L.size()):
			run += (L[i] - L[i - 1]).length()
			if run < 24:
				continue
			run = 0.0
			var t := (L[i] - L[i - 1]).normalized()
			for sgn: int in [-1, 1]:
				var off: float = sgn * (LANE_W / 2 + 1.2)
				var x := L[i].x - t.z * off
				var z := L[i].z + t.x * off
				if _skip_ribbon(x, z) or base_dist(x, z) < BASE_ZONE + 1 or hyp(x, z) < PLAZA_R + 1 \
						or river_dist(x, z) < RIVER_W / 2 + 2:
					continue
				var g := terrain_y(x, z)
				m.use("stone")
				m.box(Vector3(x, g + 1.6, z), Vector3(0.45, 3.6, 0.45))
				m.use("glow")
				m.box(Vector3(x, g + 3.7, z), Vector3(0.6, 0.8, 0.6))
				m.use("gold")
				m.frustum(Vector3(x, g + 4.1, z), 0.5, 0, 0.6, 4)
		# stone decks with parapets where a lane crosses a river or moat
		var di := 0
		while di < L.size():
			if river_dist(L[di].x, L[di].z) > RIVER_W / 2 + 3:
				di += 1
				continue
			var j := di
			while j + 1 < L.size() and river_dist(L[j + 1].x, L[j + 1].z) <= RIVER_W / 2 + 3:
				j += 1
			var a := L[di - 1 if di > 0 else di]
			var b := L[mini(L.size() - 1, j + 1)]
			var ya := terrain_y(a.x, a.z, false)
			var yb := terrain_y(b.x, b.z, false)
			var d := (b - a).normalized()
			var sd := Vector3(-d.z, 0, d.x)
			m.use("stone")
			m.beam(Vector3(a.x, ya - 0.4, a.z), Vector3(b.x, yb - 0.4, b.z), LANE_W + 1.0, 1.2)
			for sg: int in [-1, 1]:
				var o := sd * (sg * (LANE_W / 2 + 0.5))
				m.beam(a + o + Vector3(0, ya + 0.85, 0), b + o + Vector3(0, yb + 0.85, 0), 0.5, 1.2)
			di = j + 1
	for T: PackedVector3Array in trails:
		m.use("trail")
		_ribbon(T, TRAIL_W, 0.3)
		m.use("path")   # a thin ember line down the middle
		_ribbon(T, 0.35, 0.34)


# ---- spawn platforms in the inner ward of each base castle ----
func _build_spawns() -> void:
	for sgn: int in [-1, 1]:
		var c := Vector3(sgn * LANE_R, 0, 0)
		m.use("stone")
		m.frustum(Vector3(c.x, 3.6, c.z), SPAWN_R, SPAWN_R - 0.8, 1.6, 48)   # top at y = 5.2
		m.use("glow")
		m.torus(Vector3(c.x, 5.25, c.z), SPAWN_R - 1.5, 0.25, false, 48, 6)
		m.torus(Vector3(c.x, 5.25, c.z), 4.0, 0.2, false, 32, 6)
		for k in 12:
			var a := k * PI / 6
			var d := Vector3(cos(a), 0, sin(a))
			m.beam(c + d * 4.3 + Vector3(0, 5.25, 0), c + d * (SPAWN_R - 1.8) + Vector3(0, 5.25, 0), 0.25, 0.1)


func _build_underside() -> void:
	m.use("rock")
	m.grid(40, 256, _underside_pt, -1)
	for f: float in [0.97, 0.9, 0.8, 0.7, 0.58, 0.45, 0.3, 0.15]:
		var n := maxi(3, int(TAU * f * R / 8.0))
		var surf: float = -2 - 18 * S * (1 - f * f)
		for i in n:
			var th := TAU * (i + U(-0.3, 0.3)) / n
			var rho: float = f * R * U(0.96, 1.0)
			var l: float = U(12, 36) * S * (1.3 if f > 0.9 else 1.0)
			m.frustum(Vector3(rho * cos(th), surf - l, rho * sin(th)), 0, l * 0.1 + 1.2, l + 2, 6, U(0, 1))
	m.frustum(Vector3(0, -92 * S, 0), 0, 12 * S, 72 * S, 8)   # giant central spike
	# floating debris under and around the island
	for i in 50:
		var th := U(0, TAU)
		var r := U(25, 145) * S
		var y := U(-20, 25) * S if r > R + 18 else U(-135, -45) * S
		m.sphere(Vector3(r * cos(th), y, r * sin(th)), U(1.5, 5.0), 6, 9, 0.4)
	# glowing waterfalls spilling off the rim
	m.use("waterfall")
	for i in 12:
		var th := U(0, TAU)
		var c := cos(th)
		var s := sin(th)
		m.box(Vector3((R + 1.4) * c, -30 * S, (R + 1.4) * s), Vector3(1.1, 52 * S, 0.5), atan2(-c, -s))


func _underside_pt(a: float, th: float) -> Vector3:
	var r := a * R
	var y := -2 - 18 * S * (1 - a * a) + 1.2 * sin(th * 9 + a * 14)
	return Vector3(r * cos(th), y, r * sin(th))


## A dome of clear glass: an outer and an inner surface, a fine frame between the
## panes, and a glowing base ring.
static func dome_pt(a: float, th: float, k: float) -> Vector3:
	var phi := a * PI / 2
	var rr := DOME_R * sin(phi) * k
	return Vector3(rr * cos(th), DOME_Y0 + DOME_H * cos(phi) * k, rr * sin(th))


func _dome_outer(a: float, th: float) -> Vector3:
	return dome_pt(a, th, 1.0)


func _dome_inner(a: float, th: float) -> Vector3:
	return dome_pt(a, th, 0.995)


func _build_dome() -> void:
	var inside := Vector3(0, DOME_Y0 + 1, 0)
	m.use("dome")
	m.grid(D(40), D(160), _dome_outer, 0, inside)   # outer surface
	m.grid(D(40), D(160), _dome_inner, 2, inside)   # inner surface (the glass has real thickness)
	m.use("domerib")
	m.torus(Vector3(0, DOME_Y0, 0), DOME_R - 0.4, 0.9, false, 192, 8)   # glowing base ring seals the edge
	m.use("glassframe")
	var kk := 1.002
	for k in 16:   # meridians
		var th := TAU * k / 16
		var w := 0.0025
		for i in 32:
			var a0 := i / 32.0
			var a1 := (i + 1) / 32.0
			m.face_away(PackedInt32Array([m.vert(dome_pt(a0, th - w, kk)), m.vert(dome_pt(a0, th + w, kk)),
					m.vert(dome_pt(a1, th + w, kk)), m.vert(dome_pt(a1, th - w, kk))]), inside)
	for a: float in [0.2, 0.4, 0.6, 0.8]:   # parallels
		for j in 128:
			var t0 := TAU * j / 128
			var t1 := TAU * (j + 1) / 128
			m.face_away(PackedInt32Array([m.vert(dome_pt(a - 0.002, t0, kk)), m.vert(dome_pt(a + 0.002, t0, kk)),
					m.vert(dome_pt(a + 0.002, t1, kk)), m.vert(dome_pt(a - 0.002, t1, kk))]), inside)

	# Constellation web: glowing lines linking random nodes across the glass.
	m.use("domeweb")
	var nodes: Array[Vector2] = []   # (a, theta)
	for i in 90:
		nodes.append(Vector2(U(0.05, 0.95), U(0, TAU)))
	var done := {}
	for i in nodes.size():
		var pi_ := dome_pt(nodes[i].x, nodes[i].y, 1.0)
		var d := []
		for j in nodes.size():
			if j != i:
				d.append([(pi_ - dome_pt(nodes[j].x, nodes[j].y, 1.0)).length(), j])
		d.sort_custom(func(p: Array, q: Array) -> bool: return p[0] < q[0])
		for k in 2:
			var j: int = d[k][1]
			var key := Vector2i(mini(i, j), maxi(i, j))
			if not done.has(key):
				done[key] = true
				_web_strip(nodes[i], nodes[j], inside)

	# Cloud banks along the far horizon, high above the north lane.
	m.use("cloud")
	for k in 30:
		var th := U(PI * 0.95, PI * 2.05)
		var r := U(74, 95) * S
		var y := U(42, 80)
		var n := int(U(4, 7.99))
		var ccx := r * cos(th)
		var ccz := r * sin(th)
		m.sphere(Vector3(ccx, y, ccz), U(9, 13), 10, 18, 0.06, 0.22)   # flat base layer
		for i in n:   # rounded puffs on top
			var pr := U(3.0, 6.0)
			m.sphere(Vector3(ccx + U(-8, 8), y + pr * 0.45, ccz + U(-8, 8)), pr, 10, 16, 0.08, 0.75)


func _web_at(pa: Vector3, pb: Vector3, t: float) -> Vector3:
	var q := pa * (1 - t) + pb * t
	var th := atan2(q.z, q.x)
	var a := asin(minf(1.0, hyp(q.x, q.z) / DOME_R)) * 2 / PI
	return dome_pt(a, th, 1.006)


func _web_strip(A: Vector2, B: Vector2, inside: Vector3) -> void:
	var n := 16
	var pl := 0
	var pr := 0
	var pa := dome_pt(A.x, A.y, 1.0)
	var pb := dome_pt(B.x, B.y, 1.0)
	for k in n + 1:
		var t := float(k) / n
		var p := _web_at(pa, pb, t)
		var tng := (_web_at(pa, pb, minf(1.0, t + 0.02)) - _web_at(pa, pb, maxf(0.0, t - 0.02))).normalized()
		var nrm := (p - Vector3(0, DOME_Y0 - 10, 0)).normalized()
		var sd := tng.cross(nrm).normalized() * 0.35
		var l := m.vert(p + sd)
		var r := m.vert(p - sd)
		if k > 0:
			m.face_away(PackedInt32Array([pl, l, r, pr]), inside)
		pl = l
		pr = r


# ---- the plaza, the Dark Obelisk and the Key ----
# The obelisk: a sheer, square, jet-black shaft with a sharp pyramidion, rising from a
# heap of broken stone almost to the glass. Its masonry courses (every 4 m) stand
# slightly proud: they are the ledges Pugiles climb by.
func _build_obelisk_and_key() -> void:
	m.use("stone")   # the plaza platform
	m.frustum(Vector3(0, 3.5, 0), PLAZA_R, PLAZA_R - 2, 1.5, 72)
	for k in 8:   # ring of pillars with pointed caps, between the stairways
		var a := PI / 8 + k * PI / 4
		var px := 15.5 * PS * cos(a)
		var pz := 15.5 * PS * sin(a)
		m.box(Vector3(px, 7.75, pz), Vector3(1.3, 5.5, 1.3), -a)
		m.frustum(Vector3(px, 10.5, pz), 1.1, 0, 3.0, 4, PI / 4 - a)
	m.use("glow")
	m.torus(Vector3(0, 5.2, 0), 15.0 * PS, 0.35, false, 72, 6)
	m.torus(Vector3(0, 5.2, 0), 17.6 * PS, 0.25, false, 72, 6)
	for k in 16:   # sigil spokes
		var a := k * PI / 8
		m.beam(Vector3(13.2 * PS * cos(a), 5.25, 13.2 * PS * sin(a)),
				Vector3(17.4 * PS * cos(a), 5.25, 17.4 * PS * sin(a)), 0.4, 0.15)

	# The heap of broken stone at the obelisk's foot.
	m.use("rock")
	m.frustum(Vector3(0, 4.6, 0), 15.0, 10.5, 1.6, 24, 0.3)
	for k in D(90):
		var a := U(0, TAU)
		var d := U(OB_BASE * 1.05, 15.5)
		var sz := U(0.6, 2.0) * (1.3 - (d - OB_BASE) / 15.0)
		m.sphere(Vector3(d * cos(a), 5.6 + U(-0.3, 1.4) * (15.5 - d) / 6, d * sin(a)), maxf(0.4, sz), 5, 7, 0.35, 0.7)

	# The shaft: square, tapering, with slightly proud masonry courses every 4 m.
	var y0 := 5.0
	var y1 := OB_TOP - OB_CAP
	var r2 := sqrt(2.0)
	m.use("obelisk")
	m.frustum(Vector3(0, y0, 0), OB_BASE * r2, OB_NECK * r2, y1 - y0, 4, PI / 4)
	m.frustum(Vector3(0, y1, 0), OB_NECK * r2, 0, OB_CAP, 4, PI / 4)   # pyramidion
	var y := y0 + 4
	while y < y1 - 1:
		var h0 := lerpf(OB_BASE, OB_NECK, (y - y0) / (y1 - y0))
		var h1 := lerpf(OB_BASE, OB_NECK, (y + 0.4 - y0) / (y1 - y0))
		m.frustum(Vector3(0, y, 0), (h0 + 0.22) * r2, (h1 + 0.22) * r2, 0.4, 4, PI / 4)
		y += 4

	# The Key of Veritas, floating just above the tip.
	var k0 := KEY_Y
	m.use("gold")
	m.frustum(Vector3(0, k0, 0), 0.3, 0.3, 7.0, 8)
	m.torus(Vector3(0, k0 + 8.0, 0), 1.3, 0.24, true, 32, 8)
	m.box(Vector3(0, k0 + 8.0, 0), Vector3(0.2, 2.4, 0.2))
	m.box(Vector3(0, k0 + 8.0, 0), Vector3(2.4, 0.2, 0.2))
	for i in 3:
		m.box(Vector3(0.8, k0 + 0.8 + i * 1.1, 0), Vector3(1.2, 0.5, 0.25))
	m.torus(Vector3(0, k0 + 8.0, 0), 0.6, 0.08, true, 16, 4)   # small inner ring
	m.frustum(Vector3(0, k0 + 9.4, 0), 0.2, 0, 1.0, 6)         # finial

	# Star flare on top of the glass dome.
	var ft := DOME_TOP + 0.8
	m.use("starwarm")
	m.beam(Vector3(-14, ft, 0), Vector3(14, ft, 0), 0.35, 0.35)
	m.beam(Vector3(0, ft, -14), Vector3(0, ft, 14), 0.35, 0.35)
	m.beam(Vector3(-8, ft, -8), Vector3(8, ft, 8), 0.3, 0.3)
	m.beam(Vector3(-8, ft, 8), Vector3(8, ft, -8), 0.3, 0.3)
	m.frustum(Vector3(0, DOME_TOP + 0.2, 0), 0.7, 0, 2.8, 4)


# ---- the High Gothic castle (14th century), contested, south of the plaza ----
func _gothic_castle(x: float, z: float, s: float) -> void:
	var y := 5.0
	m.use("stone")
	m.box(Vector3(x, y + 3 * s, z), Vector3(14 * s, 6 * s, 9 * s))                            # main hall
	m.prism(Vector3(x, y + 6 * s + 1.4 * s, z), Vector3(9.6 * s, 2.8 * s, 14.4 * s), PI / 2)   # gabled roof
	for sx: int in [-1, 1]:
		for sz: int in [-1, 1]:   # corner towers
			var tx: float = x + sx * 7 * s
			var tz: float = z + sz * 4.5 * s
			m.frustum(Vector3(tx, y, tz), 1.6 * s, 1.3 * s, 13 * s, 8)
			m.frustum(Vector3(tx, y + 13 * s, tz), 1.9 * s, 0, 7 * s, 8)
	m.frustum(Vector3(x, y + 6 * s, z), 3.2 * s, 2.6 * s, 18 * s, 8)   # central keep
	m.frustum(Vector3(x, y + 24 * s, z), 3.4 * s, 0, 22 * s, 8)        # keep spire
	for k in 4:   # needle spires
		var a := PI / 4 + k * PI / 2
		var d := 5.2 * s
		var nx := x + d * cos(a) * 0.6
		var nz := z + d * sin(a) * 0.6
		m.frustum(Vector3(nx, y + 6 * s, nz), 0.8 * s, 0.6 * s, 14 * s, 6)
		m.frustum(Vector3(nx, y + 20 * s, nz), 0.9 * s, 0, 9 * s, 6)
	for side: int in [-1, 1]:   # flying buttresses along both long sides
		for bx: float in [-4.1, -1.4, 1.4, 4.1]:
			var wx: float = x + bx * s
			m.beam(Vector3(wx, y + 5.5 * s, z + side * 4.4 * s), Vector3(wx, y + 0.6 * s, z + side * 8.2 * s), 0.6 * s, 0.6 * s)
			m.box(Vector3(wx, y + 2.6 * s, z + side * 8.2 * s), Vector3(0.9 * s, 5.2 * s, 0.9 * s))
			m.frustum(Vector3(wx, y + 5.2 * s, z + side * 8.2 * s), 0.6 * s, 0, 2.2 * s, 4, PI / 4)
	m.use("glow")
	for side: int in [-1, 1]:
		for i in 5:
			if i == 2:
				continue   # the centre slot is the rose window
			var wx := x - 5.5 * s + i * 2.75 * s
			_lancet(Vector3(wx, y + 1.4 * s, z + side * 4.6 * s), 0.9 * s, 2.4 * s, 0)
		var rz: float = z + side * 4.7 * s
		var ry := y + 4.2 * s   # rose window
		m.torus(Vector3(x, ry, rz), 0.9 * s, 0.12 * s, true, 24, 5)
		m.beam(Vector3(x - 0.9 * s, ry, rz), Vector3(x + 0.9 * s, ry, rz), 0.1 * s, 0.1 * s)
		m.beam(Vector3(x, ry - 0.9 * s, rz), Vector3(x, ry + 0.9 * s, rz), 0.1 * s, 0.1 * s)
		_lancet(Vector3(x, y + 10 * s, z + side * 3.05 * s), 0.9 * s, 4.0 * s, 0)        # keep, front/back
		_lancet(Vector3(x + side * 3.05 * s, y + 10 * s, z), 0.9 * s, 4.0 * s, PI / 2)    # keep, sides
		for sz: int in [-1, 1]:   # tower slits
			var tx: float = x + side * 7 * s
			var tz: float = z + sz * 4.5 * s
			_lancet(Vector3(tx, y + 8 * s, tz + sz * 1.4 * s), 0.6 * s, 2.2 * s, 0)


func _bridge(x0: float, z0: float, x1: float, z1: float, y: float) -> void:
	var dx := x1 - x0
	var dz := z1 - z0
	var l := sqrt(dx * dx + dz * dz)
	var yaw := atan2(-dz, dx)
	var dir := Vector3(dx / l, 0, dz / l)
	var side := Vector3(-dz / l, 0, dx / l)
	m.use("stone")
	m.box(Vector3((x0 + x1) / 2, y, (z0 + z1) / 2), Vector3(l, 1.4, 3.4), yaw)   # deck
	for sgn: int in [-1, 1]:   # parapets
		m.beam(Vector3(x0 + side.x * 1.6 * sgn, y + 1.1, z0 + side.z * 1.6 * sgn),
				Vector3(x1 + side.x * 1.6 * sgn, y + 1.1, z1 + side.z * 1.6 * sgn), 0.3, 0.8)
	var n := maxi(2, int(l / 5))
	var span := l / n
	for k in n + 1:   # pillars at span boundaries, arches between them
		var t := float(k) / n
		var px := lerpf(x0, x1, t)
		var pz := lerpf(z0, z1, t)
		var g := terrain_y(px, pz)
		var h := y - 0.7 - g
		if h > 0.5:
			m.box(Vector3(px, g + h / 2, pz), Vector3(1.6, h, 2.6), yaw)
		if k < n:
			var spring_y := maxf(g + 0.5, y - 3.2)
			if spring_y < y - 1.0:   # arch ribs: half-ellipse made of 7 beams
				var prev := Vector3.ZERO
				for q in 8:
					var u := q / 7.0
					var c := Vector3(px + dir.x * span * u, spring_y + (y - 0.7 - spring_y) * sin(PI * u),
							pz + dir.z * span * u)
					if q > 0:
						m.beam(prev, c, 2.4, 0.5)
					prev = c
			m.use("glow")   # lamp on each parapet post
			for sgn: int in [-1, 1]:
				m.box(Vector3(px + side.x * 1.6 * sgn, y + 1.9, pz + side.z * 1.6 * sgn), Vector3(0.35, 0.5, 0.35))
			m.use("stone")


# ---- trees ----

## A tall pine whose lowest boughs start 5-6 m up, so anyone can walk beneath it.
func _pine(x: float, z: float, h: float, rad: float, leaf := "tree") -> void:
	var y := terrain_y(x, z) - 0.2
	var clear := 4.2 + 0.08 * h
	var crown := h - clear
	m.use("trunk")
	m.frustum(Vector3(x, y - 0.3, z), 0.3 + rad * 0.07, 0.12, h * 0.75, 6)
	m.use(leaf)
	for k in 4:
		m.frustum(Vector3(x, y + clear + crown * 0.2 * k, z), rad * (1 - 0.2 * k), 0, crown * 0.42, 7, k * 0.5)


## A tall, narrow cypress: a flame-shaped spire of foliage from 5 m up.
func _cypress(x: float, z: float, h: float, leaf := "tree") -> void:
	var y := terrain_y(x, z) - 0.2
	var clear := 5.0
	var rad := 1.4 + h * 0.03
	var f := h - clear
	m.use("trunk")
	m.frustum(Vector3(x, y - 0.3, z), 0.32, 0.12, h * 0.6, 6)
	m.use(leaf)
	m.frustum(Vector3(x, y + clear, z), rad * 0.5, rad, f * 0.35, 8)
	m.frustum(Vector3(x, y + clear + f * 0.35, z), rad, 0, f * 0.65, 8)


## A cedar: broad, flat tiers of blue-black foliage on a stout trunk, from 6.5 m up.
func _cedar(x: float, z: float, h: float, rad: float) -> void:
	var y := terrain_y(x, z) - 0.2
	var clear := 6.5
	m.use("trunk")
	m.frustum(Vector3(x, y - 0.3, z), 0.55, 0.2, h * 0.85, 7)
	m.use("leafcedar")
	for k in 4:
		var ty := y + clear + (h - clear - 2.5) * k / 3.5
		var rr := rad * (1 - 0.18 * k)
		m.frustum(Vector3(x, ty, z), rr, rr * 0.7, 0.9, 9, k * 0.6)
	m.frustum(Vector3(x, y + h - 2.6, z), rad * 0.25, 0, 2.6, 6)


## A broadleaf oak with a crown of crimson leaves, branching from 6 m up.
func _oak(x: float, z: float, h: float) -> void:
	var y := terrain_y(x, z) - 0.2
	var crad := h * 0.17
	var fork := Vector3(x, y + h * 0.45, z)
	m.use("trunk")
	m.frustum(Vector3(x, y - 0.3, z), 0.6, 0.35, h * 0.48, 7)
	var crowns: Array[Vector3] = [Vector3(x, y + h * 0.78, z)]
	var a0 := U(0, TAU)
	for k in 3:
		var a := a0 + k * TAU / 3
		var c := Vector3(x + cos(a) * h * 0.2, y + h * U(0.6, 0.68), z + sin(a) * h * 0.2)
		m.use("trunk")
		m.tube(fork, c, 0.32, 0.15, 5, false)
		crowns.append(c)
	m.use("leafred")
	for c in crowns:
		m.sphere(c, crad * U(0.9, 1.15), 3, 7, 0.15, 0.72)


## A willow by the water: a drooping dome with long hanging strands.
func _willow(x: float, z: float, h: float) -> void:
	var y := terrain_y(x, z) - 0.2
	var crad := h * 0.3
	var top := Vector3(x, y + h * 0.72, z)
	m.use("trunk")
	m.frustum(Vector3(x, y - 0.3, z), 0.5, 0.3, h * 0.65, 6)
	m.use("willow")
	m.sphere(top, crad, 4, 9, 0.12, 0.55)
	for k in 14:   # strands end 3.5 m above the ground
		var a := k * TAU / 14 + U(-0.1, 0.1)
		var e := Vector3(x + cos(a) * crad * 0.95, y + h * 0.66, z + sin(a) * crad * 0.95)
		m.beam(e, Vector3(e.x + cos(a) * 0.4, y + 3.5 + U(0, 1.0), e.z + sin(a) * 0.4), 0.35, 0.2)


## The shadow forest. Trunks stand at least 3.8 m apart (3.4 m in the groves) and the
## canopy starts 5-6 m up, so every Pugil can move anywhere through it; the trees are
## 14-26 m tall, so the whole forest lies in their shadow.
func _build_forest_and_rocks() -> void:
	for gi in gx.size():   # the groves first: the tallest, darkest pines and cypresses
		for k in D(60):
			var a := U(0, TAU)
			var d := sqrt(U(0, 1)) * gsize[gi]
			var x := gx[gi] + d * cos(a)
			var z := gz[gi] + d * sin(a)
			if blocked(x, z) or not _trunk_clear(x, z, 3.6):
				continue
			_trunk_add(x, z)
			if k % 3 != 0:
				_pine(x, z, U(30, 38), U(3.2, 4.0), "shadowtree")
			else:
				_cypress(x, z, U(26, 32), "shadowtree")
	# The rest of the forest: the kind of tree changes from stand to stand.
	var want := D(7000)
	var placed := 0
	var tries := 0
	while placed < want and tries < want * 25:
		tries += 1
		var r := sqrt(U(0, 1)) * (R - 4)
		var th := U(0, TAU)
		var x := r * cos(th)
		var z := r * sin(th)
		if blocked(x, z):
			continue
		var stand := fbm(x * 0.012 + 31, z * 0.012 - 17, 2)
		var wet := river_dist(x, z) < RIVER_W / 2 + 10 and U(0, 1) < 0.6
		var kind := 0
		if wet:
			kind = 4
		elif r > LANE_R + 10:
			kind = 2 if stand > 0.05 else 0
		elif stand > 0.3:
			kind = 3
		elif stand < -0.35:
			kind = 1
		else:
			kind = 1 if U(0, 1) < 0.15 else 0
		var gap := 4.8 if kind == 2 or kind == 3 else (4.6 if kind == 4 else 3.8)
		if not _trunk_clear(x, z, gap):
			continue
		_trunk_add(x, z)
		if grove_at(x, z) > 0.5:
			_pine(x, z, U(30, 38), U(3.2, 4.0), "shadowtree")
		else:
			match kind:
				0: _pine(x, z, U(22, 34), U(3.4, 4.6))
				1: _cypress(x, z, U(20, 30))
				2: _cedar(x, z, U(18, 26), U(4.5, 6.0))
				3: _oak(x, z, U(18, 26))
				_: _willow(x, z, U(14, 19))
		placed += 1
	m.use("shadowmist")
	for gi in gx.size():
		m.sphere(Vector3(gx[gi], terrain_y(gx[gi], gz[gi]) + 2.0, gz[gi]), gsize[gi] + 3, 10, 18, 0.1, 0.22)
	m.use("mist")   # low drifting mist between the trunks
	want = D(80)
	placed = 0
	tries = 0
	while placed < want and tries < 8000:
		tries += 1
		var r := sqrt(U(0, 1)) * (R - 12)
		var th := U(0, TAU)
		var x := r * cos(th)
		var z := r * sin(th)
		if blocked(x, z):
			continue
		m.sphere(Vector3(x, terrain_y(x, z) + 2.2, z), U(6, 11), 8, 14, 0.12, 0.14)
		placed += 1


# ---- the far sky ----

func _galaxy_rot(p: Vector3, c: Vector3, tilt_x: float, tilt_z: float) -> Vector3:
	var ccx := cos(tilt_x)
	var ssx := sin(tilt_x)
	var q := Vector3(p.x, p.y * ccx - p.z * ssx, p.y * ssx + p.z * ccx)
	var ccz := cos(tilt_z)
	var ssz := sin(tilt_z)
	return Vector3(q.x * ccz - q.y * ssz, q.x * ssz + q.y * ccz, q.z) + c


func _galaxy(c: Vector3, rad: float, tilt_x: float, tilt_z: float, arms: int, arm_mat: String) -> void:
	for k in arms:
		for i in D(1500):
			var t := pow(U(0, 1), 1.4)
			var r := rad * t
			var a := k * TAU / arms + t * 4.2 + U(-0.45, 0.45) * (1.2 - t)
			var s := U(1.4, 4.6) * (rad / 90.0) * (1.3 - t * 0.6)
			var p := Vector3(r * cos(a), U(-1, 1) * rad * 0.02 * (1 - t), r * sin(a))
			m.use("star" if U(0, 1) < 0.22 else arm_mat)
			m.raw_quad(_galaxy_rot(p + Vector3(-s, 0, -s), c, tilt_x, tilt_z), _galaxy_rot(p + Vector3(s, 0, -s), c, tilt_x, tilt_z),
					_galaxy_rot(p + Vector3(s, 0, s), c, tilt_x, tilt_z), _galaxy_rot(p + Vector3(-s, 0, s), c, tilt_x, tilt_z))
	m.use("galaxycore")
	m.sphere(c, rad * 0.14, 8, 12, 0.1, 0.6)


func _build_space() -> void:
	m.use("planet")
	m.sphere(Vector3(-250, -90, 60), 38, 24, 48, 0)
	m.use("atmo")
	m.sphere(Vector3(-250, -90, 60), 40, 16, 32, 0)
	m.use("moon")
	m.sphere(Vector3(-260, 110, -110), 10, 16, 32, 0)
	m.use("planet")
	m.sphere(Vector3(255, 80, -120), 13, 16, 32, 0)
	m.use("asteroid")
	for i in 14:
		var a := U(0, TAU)
		var d := U(200, 300)
		if cos(a) < 0.3 and cos(a) > -0.3:
			continue   # keep the view clear
		m.sphere(Vector3(d * cos(a), U(-150, 120), d * sin(a) * 0.5), U(3, 9), 8, 12, 0.35)
	for i in D(500):
		var th := U(0, TAU)
		var c := U(-1, 1)
		var s := sqrt(1 - c * c)
		m.use("starwarm" if U(0, 1) < 0.25 else "star")
		m.box(Vector3(700 * s * cos(th), 700 * c, 700 * s * sin(th)), Vector3(2.5, 2.5, 2.5), th)
	# spiral galaxies and nebulae far behind the island
	_galaxy(Vector3(-340, 120, -550), 110, 1.2, 0.3, 2, "galaxyA")
	_galaxy(Vector3(330, 150, -500), 100, 1.15, -0.5, 3, "galaxyB")
	m.use("nebula")
	m.sphere(Vector3(-300, 90, -560), 90, 10, 16, 0.25, 0.5)
	m.sphere(Vector3(290, 130, -520), 80, 10, 16, 0.25, 0.5)
	m.sphere(Vector3(-120, -140, -480), 70, 10, 16, 0.25, 0.5)


# ====================================================== detail pass ====

## Merlons (battlement teeth) along the segment a -> b at height y.
func _merlons(a: Vector3, b: Vector3, y: float, size: float, depth: float) -> void:
	var dx := b.x - a.x
	var dz := b.z - a.z
	var l := hyp(dx, dz)
	var yaw := atan2(-dz, dx)
	var n := maxi(1, int(l / (size * 2.0)))
	for i in n:
		var t := (i + 0.5) / n
		m.box(Vector3(lerpf(a.x, b.x, t), y + size * 0.5, lerpf(a.z, b.z, t)), Vector3(size, size, depth), yaw)


## Straight wall from a to b, bottom at `base`, height h, thickness t.
func _wall_seg(a: Vector3, b: Vector3, base: float, h: float, t: float) -> void:
	var dx := b.x - a.x
	var dz := b.z - a.z
	m.box(Vector3((a.x + b.x) / 2, base + h / 2, (a.z + b.z) / 2), Vector3(hyp(dx, dz), h, t), atan2(-dz, dx))


func _finial(tip: Vector3, s: float) -> void:   # gold needle + ring on a spire tip
	m.use("gold")
	m.beam(tip, tip + Vector3(0, 2.5 * s, 0), 0.15 * s, 0.15 * s)
	m.torus(tip + Vector3(0, 1.0 * s, 0), 0.35 * s, 0.08 * s, false, 10, 4)


# ---- the Gothic castle: curtain wall, gatehouse, corner towers, banners, dormers ----
func _gothic_details(x: float, z: float, s: float) -> void:
	var y := 5.0
	var W := 11 * s
	var H := 4.5 * s
	var T := 1.2 * s
	var base := y - 3
	var top := base + 3 + H
	var c: Array[Vector3] = [Vector3(x - W, 0, z - W), Vector3(x + W, 0, z - W), Vector3(x + W, 0, z + W), Vector3(x - W, 0, z + W)]
	var gate_side := 0   # the side whose midpoint is closest to the central plaza
	var best := 1e9
	for i in 4:
		var mid := (c[i] + c[(i + 1) % 4]) * 0.5
		var d := hyp(mid.x, mid.z)
		if d < best:
			best = d
			gate_side = i
	for i in 4:
		var a := c[i]
		var b := c[(i + 1) % 4]
		var dir := (b - a).normalized()
		var mid := (a + b) * 0.5
		m.use("stone")
		if i != gate_side:
			_wall_seg(a, b, base, 3 + H, T)
			_merlons(a, b, top, 0.7 * s, T * 0.9)
			continue
		var g0 := mid - dir * (1.8 * s)
		var g1 := mid + dir * (1.8 * s)
		_wall_seg(a, g0, base, 3 + H, T)
		_wall_seg(g1, b, base, 3 + H, T)
		_merlons(a, g0, top, 0.7 * s, T * 0.9)
		_merlons(g1, b, top, 0.7 * s, T * 0.9)
		var yaw := atan2(-dir.z, dir.x)
		for sgn: int in [-1, 1]:   # gatehouse towers
			var p := mid + dir * (2.7 * s * sgn)
			m.use("stone")
			m.box(Vector3(p.x, base + (3 + H + 2.5 * s) / 2, p.z), Vector3(1.9 * s, 3 + H + 2.5 * s, 1.9 * s), yaw)
			m.frustum(Vector3(p.x, top + 2.5 * s, p.z), 1.5 * s, 0, 4.0 * s, 4, PI / 4 - yaw)
			_finial(Vector3(p.x, top + 6.5 * s, p.z), s)
		m.use("stone")   # lintel over the gate
		_wall_seg(g0, g1, y + 3.2 * s, H + 2 - 3.2 * s + 1.0 * s, T * 1.1)
		_merlons(g0, g1, maxf(top, y + 3.2 * s + H + 2 - 3.2 * s + 1.0 * s), 0.7 * s, T)
		m.use("glow")   # lit doorway
		m.box(Vector3(mid.x, y + 1.5 * s, mid.z), Vector3(3.4 * s, 3.0 * s, 0.25 * s), yaw)
	for i in 4:   # round corner towers
		m.use("stone")
		m.frustum(Vector3(c[i].x, base, c[i].z), 1.8 * s, 1.5 * s, 3 + H + 3 * s, 10)
		m.torus(Vector3(c[i].x, top + 3 * s, c[i].z), 1.75 * s, 0.25 * s, false, 16, 4)
		m.frustum(Vector3(c[i].x, top + 3 * s, c[i].z), 2.0 * s, 0, 5.0 * s, 10)
		_finial(Vector3(c[i].x, top + 8 * s, c[i].z), s)
		m.use("glow")
		var out := (c[i] - Vector3(x, 0, z)).normalized()
		_lancet(Vector3(c[i].x + out.x * 1.62 * s, top, c[i].z + out.z * 1.62 * s), 0.5 * s, 1.6 * s, atan2(out.x, out.z))
	# keep: carved bands, spire finial, hanging banners
	m.use("stone")
	for yy: float in [12.0, 18.0, 23.5]:
		var r: float = 3.2 - 0.6 * (yy - 6) / 18
		m.torus(Vector3(x, y + yy * s, z), (r + 0.1) * s, 0.22 * s, false, 24, 5)
	_finial(Vector3(x, y + 46 * s, z), s * 1.4)
	for k in 4:
		var a := PI / 4 + k * PI / 2
		var d := 5.2 * s * 0.6
		_finial(Vector3(x + d * cos(a), y + 29 * s, z + d * sin(a)), s * 0.8)
	for side: int in [-1, 1]:
		m.use("banner")
		m.box(Vector3(x, y + 15 * s, z + side * 3.0 * s), Vector3(1.3 * s, 5.0 * s, 0.12 * s))
		m.prism(Vector3(x, y + 12.2 * s, z + side * 3.0 * s), Vector3(1.3 * s, 0.8 * s, 0.12 * s), 0)
		m.use("gold")
		m.beam(Vector3(x - 0.9 * s, y + 17.6 * s, z + side * 3.05 * s), Vector3(x + 0.9 * s, y + 17.6 * s, z + side * 3.05 * s),
				0.12 * s, 0.12 * s)
	# dormers on the hall roof, with glowing windows
	for dx: float in [-4.6, 4.6]:
		for sz: int in [-1, 1]:
			var p := Vector3(x + dx * s, y + 6.9 * s, z + sz * 2.3 * s)
			m.use("stone")
			m.box(p, Vector3(1.3 * s, 1.5 * s, 1.3 * s))
			m.prism(p + Vector3(0, 1.15 * s, 0), Vector3(1.5 * s, 0.8 * s, 1.5 * s), 0)
			m.use("glow")
			m.box(p + Vector3(0, -0.1 * s, sz * 0.67 * s), Vector3(0.5 * s, 0.8 * s, 0.05 * s))


# ---- bridges: a gate tower over the middle of the span ----
func _bridge_tower(x0: float, z0: float, x1: float, z1: float, y: float) -> void:
	var dx := x1 - x0
	var dz := z1 - z0
	var yaw := atan2(-dz, dx)
	var c := Vector3((x0 + x1) / 2, 0, (z0 + z1) / 2)
	var side := Vector3(-dz, 0, dx).normalized()
	m.use("stone")
	for sgn: int in [-1, 1]:   # piers either side of the deck
		var p := c + side * (2.4 * sgn)
		m.box(Vector3(p.x, y + 3.5, p.z), Vector3(2.4, 7.0, 1.4), yaw)
	m.box(Vector3(c.x, y + 7.5, c.z), Vector3(2.6, 2.0, 6.2), yaw)   # chamber over the deck
	_merlons(c - side * 3.0, c + side * 3.0, y + 8.5, 0.6, 2.4)
	m.frustum(Vector3(c.x, y + 8.5, c.z), 2.2, 0, 6.0, 4, PI / 4 - yaw)
	_finial(Vector3(c.x, y + 14.5, c.z), 1.0)
	m.use("glow")
	for sgn: int in [-1, 1]:
		var d := Vector3(dx, 0, dz).normalized() * (1.32 * sgn)
		_lancet(Vector3(c.x + d.x, y + 6.8, c.z + d.z), 0.6, 1.0, atan2(d.x, d.z))


# ---- underside: rock strata ridges, glowing crystal clusters ----
static func _under_surf(a: float) -> float:
	return -2 - 18 * S * (1 - a * a)


func _build_underside_details() -> void:
	m.use("rock")
	for a: float in [0.35, 0.55, 0.75, 0.9]:
		m.torus(Vector3(0, _under_surf(a) - 0.3, 0), a * R, 1.3 * S, false, D(192), 6)
	m.use("crystal")
	for i in D(80):
		var a := sqrt(U(0.02, 0.95))
		var th := U(0, TAU)
		var p := Vector3(a * R * cos(th), _under_surf(a) + 0.5, a * R * sin(th))
		var n := int(U(3, 6.99))
		for k in n:
			var l := U(3, 9)
			var w := U(0.4, 0.9)
			m.beam(p, p + Vector3(U(-3, 3), -l, U(-3, 3)), w, w)


# ---- dome: secondary ribs and crown (the floating lanterns are left out) ----
func _build_dome_details() -> void:
	var inside := Vector3(0, DOME_Y0 + 1, 0)
	m.use("glassframe")   # finer secondary frame between the meridians
	for k in 16:
		var th := TAU * (k + 0.5) / 16
		var w := 0.0015
		for i in range(4, 32):   # stop short of the apex so the crown stays clean
			var a0 := i / 32.0
			var a1 := (i + 1) / 32.0
			m.face_away(PackedInt32Array([m.vert(dome_pt(a0, th - w, 1.002)), m.vert(dome_pt(a0, th + w, 1.002)),
					m.vert(dome_pt(a1, th + w, 1.002)), m.vert(dome_pt(a1, th - w, 1.002))]), inside)
	m.use("domerib")   # glowing crown rings resting on top of the glass
	m.torus(Vector3(0, DOME_TOP + 0.35, 0), 6.0, 0.4, false, 32, 6)
	m.torus(Vector3(0, DOME_TOP + 0.05, 0), 11.0, 0.3, false, 48, 6)


# ---- plaza stairways, braziers, and the rings around the Key ----
func _build_plaza_details() -> void:
	m.use("stone")
	for k in 8:   # eight stairways: lanes, axis trails and jungle trails arrive here
		var a := k * PI / 4
		var c := cos(a)
		var s := sin(a)
		var yaw := -a
		for st in 4:
			var d := 17.6 * PS + st * 1.2
			var top_y := 5.0 - st * 0.4
			m.box(Vector3(d * c, (top_y + 2) / 2, d * s), Vector3(1.3, top_y - 2, 5.0), yaw)
	for k in 8:   # braziers on the pillars
		var a := PI / 8 + k * PI / 4
		var px := 15.5 * PS * cos(a)
		var pz := 15.5 * PS * sin(a)
		m.use("gold")
		m.torus(Vector3(px, 13.6, pz), 0.6, 0.1, false, 12, 4)
		m.use("glow")
		m.frustum(Vector3(px, 13.5, pz), 0.5, 0, 1.4, 6)
	m.use("gold")   # orbiting rings and motes around the Key
	m.torus(Vector3(0, KEY_Y + 4.5, 0), 4.0, 0.12, false, 48, 5)
	m.torus(Vector3(0, KEY_Y + 4.5, 0), 4.6, 0.1, true, 48, 5)
	for k in 12:
		var a := k * PI / 6
		m.box(Vector3(7.4 * cos(a), KEY_Y + 5.2 + 1.5 * sin(a * 3), 7.4 * sin(a)), Vector3(0.3, 0.3, 0.3), a)


# ---- wilds: dead trees, boulders, ridge crystals ----
func _build_wilds() -> void:
	var placed := 0
	var want := D(100)
	var tries := 0
	while placed < want and tries < 50000:
		tries += 1
		var r := U(30, R - 8)
		var th := U(0, TAU)
		var x := r * cos(th)
		var z := r * sin(th)
		if blocked(x, z) or not _trunk_clear(x, z, 3.8):
			continue
		_trunk_add(x, z)
		var g := terrain_y(x, z)
		var h := U(5, 10)
		var b := Vector3(x, g - 0.3, z)
		var t := Vector3(x + U(-1, 1), g + h, z + U(-1, 1))
		m.use("trunk")
		m.beam(b, t, 0.45, 0.45)
		var nb := int(U(3, 5.99))
		for k in nb:   # branches above head height
			var f := U(0.6, 0.95)
			var a := U(0, TAU)
			var l := U(1.5, 3.5)
			var p := b + (t - b) * f
			m.beam(p, p + Vector3(l * cos(a), l * U(0.3, 0.9), l * sin(a)), 0.2, 0.2)
		placed += 1
	m.use("rock")
	placed = 0
	want = D(260)
	tries = 0
	while placed < want and tries < 50000:
		tries += 1
		var r := U(22, R - 5)
		var th := U(0, TAU)
		var x := r * cos(th)
		var z := r * sin(th)
		if blocked(x, z):
			continue
		m.sphere(Vector3(x, terrain_y(x, z), z), U(0.6, 1.8), 5, 8, 0.35, 0.7)
		placed += 1
	m.use("crystal")
	placed = 0
	want = D(50)
	tries = 0
	while placed < want and tries < 20000:
		tries += 1
		var r := U(32, R - 16)
		var th := U(0, TAU)
		var x := r * cos(th)
		var z := r * sin(th)
		if blocked(x, z) or path_clear(x, z) < 10 or not _trunk_clear(x, z, 3.0):
			continue
		var p := Vector3(x, terrain_y(x, z) - 0.3, z)
		var n := int(U(3, 5.99))
		for k in n:
			var w := U(0.3, 0.6)
			m.beam(p, p + Vector3(U(-1.2, 1.2), U(1.5, 4.0), U(-1.2, 1.2)), w, w)
		placed += 1


# ---- space: planet ring, moon craters, comet, asteroid belt, flare stars ----
func _ring_tilt(p: Vector3, pc: Vector3) -> Vector3:
	var ccx := cos(0.35)
	var ssx := sin(0.35)
	var ccz := cos(0.25)
	var ssz := sin(0.25)
	var q := Vector3(p.x, p.y * ccx - p.z * ssx, p.y * ssx + p.z * ccx)
	return Vector3(q.x * ccz - q.y * ssz, q.x * ssz + q.y * ccz, q.z) + pc


func _build_space_details() -> void:
	var pc := Vector3(-250, -90, 60)
	m.use("planetring")
	for b in [[48.0, 56.0], [57.5, 66.0], [67.0, 72.0]]:
		var n := D(96)
		for i in n:
			var a0 := TAU * i / n
			var a1 := TAU * (i + 1) / n
			m.raw_quad(_ring_tilt(Vector3(b[0] * cos(a0), 0, b[0] * sin(a0)), pc), _ring_tilt(Vector3(b[1] * cos(a0), 0, b[1] * sin(a0)), pc),
					_ring_tilt(Vector3(b[1] * cos(a1), 0, b[1] * sin(a1)), pc), _ring_tilt(Vector3(b[0] * cos(a1), 0, b[0] * sin(a1)), pc))
	m.use("planet")   # craters on the moon
	var mc := Vector3(-260, 110, -110)
	for i in D(10):
		var th := U(0, TAU)
		var cph := U(-1, 1)
		var sph := sqrt(1 - cph * cph)
		var d := Vector3(sph * cos(th), cph, sph * sin(th))
		m.sphere(mc + d * 9.6, U(1.0, 2.4), 6, 10, 0.1, 0.6)
	# comet with a two-layer tail
	var head := Vector3(170, 150, -280)
	var tdir := Vector3(1, 0.35, -0.4).normalized()
	m.use("galaxycore")
	m.sphere(head, 2.2, 8, 12, 0.15)
	for k in 14:
		var p0 := head + tdir * (k * 9.0)
		var p1 := head + tdir * ((k + 1) * 9.0)
		var w0 := 1.5 + k * 1.1
		var w1 := w0 + 1.1
		var up := Vector3(0, 1, 0)
		var sd := tdir.cross(up).normalized()
		m.use("galaxyB" if k < 6 else "nebula")
		m.raw_quad(p0 + up * w0, p1 + up * w1, p1 - up * w1, p0 - up * w0)
		m.raw_quad(p0 + sd * w0, p1 + sd * w1, p1 - sd * w1, p0 - sd * w0)
	m.use("asteroid")   # belt behind the island
	for i in D(70):
		var a := U(PI * 1.05, PI * 1.95)
		var r := U(150, 195)
		m.sphere(Vector3(r * cos(a), -30 + 25 * sin(a * 2) + U(-6, 6), r * sin(a)), U(1.0, 3.5), 6, 9, 0.4)
	for i in D(25):   # bright flare stars
		var th := U(0, TAU)
		var c := U(-0.3, 1)
		var s := sqrt(1 - c * c)
		var p := Vector3(650 * s * cos(th), 650 * c, 650 * s * sin(th))
		var l := U(6, 14)
		m.use("star" if U(0, 1) < 0.5 else "starwarm")
		m.beam(p - Vector3(l, 0, 0), p + Vector3(l, 0, 0), 1.0, 1.0)
		m.beam(p - Vector3(0, l, 0), p + Vector3(0, l, 0), 1.0, 1.0)


# ---- the Key's shield: a sphere of light and dark matter around the Key ----
# The Key is 10.4 m tall, so the shield (radius 6) sits just outside it.
func _build_key_shield() -> void:
	var c := Vector3(0, KEY_Y + 5.2, 0)
	var r := 6.0
	m.use("shielddark")
	m.sphere(c, r - 0.35, 24, 40, 0)   # dark inner shell
	m.use("shieldlight")
	m.sphere(c, r, 28, 48, 0)          # light outer shell
	m.torus(c, r + 0.05, 0.07, false, 64, 4)   # equator seam
	for k in 14:   # energy arcs crawling over the surface, alternating light and dark
		m.use("shielddark" if k % 2 == 1 else "shieldlight")
		var th := U(0, TAU)
		var ph := U(0.3, PI - 0.3)
		var dth := U(-1.2, 1.2)
		var dph := U(-0.8, 0.8)
		var prev := Vector3.ZERO
		for i in 9:
			var t := i / 8.0
			var a := th + dth * t + U(-0.12, 0.12)
			var b := clampf(ph + dph * t + U(-0.12, 0.12), 0.1, PI - 0.1)
			var p := c + Vector3(sin(b) * cos(a), cos(b), sin(b) * sin(a)) * (r + 0.12)
			if i > 0:
				m.beam(prev, p, 0.09, 0.09)
			prev = p


# ---- Solis and Luna, circling the glass dome on a shared orbit (off for now) ----
func _build_solis_luna() -> void:
	m.use("orbit")
	m.torus(Vector3(0, ORBIT_Y, 0), ORBIT_R, 0.35, false, D(480), 5)
	var sp := polar(ORBIT_R, 30, ORBIT_Y)
	var lp := polar(ORBIT_R, 210, ORBIT_Y)
	m.use("solis")
	m.sphere(sp, 11, 16, 28, 0)
	m.use("solisrays")   # a corona of rays and a halo ring
	for k in 16:
		var a := k * TAU / 16
		var l := 6.0 if k % 2 == 1 else 9.0
		var d := Vector3(cos(a), sin(a), 0)
		var dd := Vector3(d.x * 0.7, d.y, d.x * 0.7).normalized()
		m.beam(sp + dd * 12.0, sp + dd * (12.0 + l), 0.6, 0.6)
	m.ring(sp, Vector3(0, 1, 0), 15.0, 0.4, 40, 5)
	m.use("luna")
	m.sphere(lp, 10, 16, 28, 0)
	m.use("lunadark")   # maria and craters
	for k in 9:
		var th := U(0, TAU)
		var cph := U(-0.9, 0.9)
		var sph := sqrt(1 - cph * cph)
		var d := Vector3(sph * cos(th), cph, sph * sin(th))
		m.sphere(lp + d * 9.4, U(1.2, 2.6), 5, 9, 0.1, 0.5)
	m.use("lunahalo")
	m.ring(lp, Vector3(0, 1, 0), 13.5, 0.3, 40, 5)
	m.ring(lp, Vector3(1, 0, 0), 12.5, 0.2, 40, 5)


# =============================================== castles of seven ages ====
# Every castle is built in a local frame: u runs toward the plaza, v sideways.

class Frame:
	var c: Vector3
	var f: Vector3
	var s: Vector3

	func _init(x: float, z: float) -> void:
		c = Vector3(x, 0, z)
		f = Vector3(-x, 0, -z).normalized()
		s = Vector3(-f.z, 0, f.x)

	func at(u: float, v: float, y := 0.0) -> Vector3:
		return Vector3(c.x + f.x * u + s.x * v, y, c.z + f.z * u + s.z * v)

	func yaw() -> float:   # box yaw whose local X runs along f
		return atan2(-f.z, f.x)

	func ang() -> float:   # polar angle of f (frustum rotation)
		return atan2(f.z, f.x)


## Rubble: a heap of fallen blocks around p.
func _rubble(p: Vector3, spread: float, n: int, g: float) -> void:
	m.use("rock")
	for k in n:
		var a := U(0, TAU)
		var d := U(0, spread)
		m.box(Vector3(p.x + d * cos(a), g + U(0.0, 0.6), p.z + d * sin(a)), Vector3(U(0.6, 1.6), U(0.5, 1.1), U(0.6, 1.6)), U(0, PI))


## A battle-worn stretch of wall: a battered, uneven top, missing merlons, the odd breach
## with rubble spilled on both sides, and soot where fire licked the stone.
func _worn_wall(a: Vector3, b: Vector3, g: float, h: float, t: float, mer: float, mat: String) -> void:
	var l := (b - a).length()
	var n := maxi(1, int(l / 2.6))
	var d := (b - a).normalized()
	var o := Vector3(-d.z, 0, d.x)
	var yaw := atan2(-d.z, d.x)
	for i in n:
		var p0 := a + (b - a) * (float(i) / n)
		var p1 := a + (b - a) * (float(i + 1) / n)
		var mid := (p0 + p1) * 0.5
		var r := U(0, 1)
		var hh := h
		if r < 0.07:
			hh = h * U(0.4, 0.6)          # a breach
		elif r < 0.38:
			hh = h - U(0.6, 3.2)          # battered top
		m.use(mat)
		_wall_seg(p0, p1, g - 2.5, hh + 2.5, t)
		if mer > 0 and hh > h - 0.1 and U(0, 1) > 0.35:
			_merlons(p0, p1, g + hh, mer, t * 0.9)
		if hh < h * 0.65:
			for sg: int in [-1, 1]:
				_rubble(mid + o * (sg * (t / 2 + 2.0)), 2.2, 7, g)
		if U(0, 1) < 0.3:
			m.use("scorch")
			var sg := -1.0 if U(0, 1) < 0.5 else 1.0
			var sh := U(2.0, maxf(2.5, hh - 1))
			m.box(mid + o * (sg * (t / 2 + 0.05)) + Vector3(0, g + U(0.5, maxf(0.6, hh - sh)) + sh / 2, 0),
					Vector3(l / n * U(0.6, 1.0), sh, 0.08), yaw)


## Curtain wall along a closed polygon. Wherever a lane or trail crosses it (or at a
## forced gate point) a gap is left and gate(a, b) builds the gatehouse there.
func _curtain(poly: Array[Vector3], g: float, h: float, t: float, mer: float, forced: Array[Vector3],
		gate: Callable, mat := "stone") -> void:
	var sp := PackedVector3Array()
	var sgap := PackedByteArray()
	var sedge := PackedInt32Array()
	var n := poly.size()
	for e in n:
		var a := poly[e]
		var b := poly[(e + 1) % n]
		var k := maxi(1, int((b - a).length() / 0.5))
		for i in k:
			var p := a + (b - a) * (float(i) / k)
			var gap := path_clear(p.x, p.z) < 1.5
			for q in forced:
				gap = gap or hyp(p.x - q.x, p.z - q.z) < 3.0
			sp.append(p)
			sgap.append(1 if gap else 0)
			sedge.append(e)
	var N := sp.size()
	var start := 0
	while start < N and sgap[start] != 0:
		start += 1
	if start == N:
		return
	var j := 0
	while j < N:
		if sgap[(start + j) % N] != 0:
			var kg := j
			while kg < N and sgap[(start + kg) % N] != 0:
				kg += 1
			gate.call(sp[(start + j) % N], sp[(start + kg) % N])
			j = kg
			continue
		var k := j
		while k + 1 < N and sgap[(start + k + 1) % N] == 0 and sedge[(start + k + 1) % N] == sedge[(start + j) % N]:
			k += 1
		var a := sp[(start + j) % N]
		var b := sp[(start + k + 1) % N]
		m.use(mat)
		if worn:
			_worn_wall(a, b, g, h, t, mer, mat)
		else:
			_wall_seg(a, b, g - 2.5, h + 2.5, t)
			if mer > 0:
				_merlons(a, b, g + h, mer, t * 0.9)
		j = k + 1


## Round tower; cap 0 = crenellated, 1 = conical roof, 2 = tall tented roof.
func _round_tower(p: Vector3, r: float, g: float, h: float, cap: int, mat := "stone") -> void:
	var broken := false
	if worn:   # battle damage: some tops shot away, crenels missing, soot, rubble below
		if U(0, 1) < 0.35:
			h -= U(2.0, 5.0)
			broken = true
			cap = 0
		m.use("scorch")
		var a := U(0, TAU)
		m.box(Vector3(p.x + (r + 0.04) * cos(a), g + h * 0.5, p.z + (r + 0.04) * sin(a)), Vector3(0.08, h * 0.5, r * 0.9), -a)
		if broken:
			_rubble(Vector3(p.x + (r + 2) * cos(a + 1), 0, p.z + (r + 2) * sin(a + 1)), 2.5, 8, g)
	m.use(mat)
	m.frustum(Vector3(p.x, g - 2.5, p.z), r * 1.08, r, h + 2.5, 14)
	var top := g + h
	if broken:   # a jagged, broken crown
		for k in 7:
			var a := k * TAU / 7 + U(-0.2, 0.2)
			var hh := U(0.3, 2.4)
			m.box(Vector3(p.x + (r - 0.5) * cos(a), top + hh / 2, p.z + (r - 0.5) * sin(a)), Vector3(1.0, hh, 1.6), -a)
		return
	if cap == 0:
		for k in 10:
			if worn and U(0, 1) < 0.35:
				continue
			var a := k * TAU / 10
			m.box(Vector3(p.x + (r - 0.35) * cos(a), top + 0.55, p.z + (r - 0.35) * sin(a)), Vector3(0.6, 1.1, 0.9), -a)
	elif cap == 1:
		m.use("roof")
		m.frustum(Vector3(p.x, top, p.z), r * 1.15, 0, r * 2.2, 14)
	else:
		m.use("rooftile")
		m.frustum(Vector3(p.x, top, p.z), r * 1.1, 0, r * 3.2, 8)
		_finial(Vector3(p.x, top + r * 3.2, p.z), 0.8)


func _square_tower(p: Vector3, half: float, g: float, h: float, yaw: float, cap: int, mat := "stone") -> void:
	m.use(mat)
	m.box(Vector3(p.x, g - 2.5 + (h + 2.5) / 2, p.z), Vector3(2 * half, h + 2.5, 2 * half), yaw)
	if cap == 0:
		var a := Vector3(cos(yaw), 0, -sin(yaw))
		var b := Vector3(sin(yaw), 0, cos(yaw))
		for sg: int in [-1, 1]:
			_merlons(p + a * (half - 0.3) * sg + b * -half, p + a * (half - 0.3) * sg + b * half, g + h, 0.6, 0.5)
			_merlons(p + b * (half - 0.3) * sg + a * -half, p + b * (half - 0.3) * sg + a * half, g + h, 0.6, 0.5)
	else:
		m.use("roof" if cap == 1 else "rooftile")
		m.frustum(Vector3(p.x, g + h, p.z), half * 1.55, 0, half * (2.0 if cap == 1 else 3.4), 4, PI / 4 - yaw)
		if cap == 2:
			_finial(Vector3(p.x, g + h + half * 3.4, p.z), 0.8)


func _glow_slit(p: Vector3, out: Vector3, y: float, w: float, h: float) -> void:   # a lit window facing `out`
	m.use("glow")
	_lancet(Vector3(p.x + out.x * 0.05, y, p.z + out.z * 0.05), w, h, atan2(out.x, out.z))


static func _seg_yaw(a: Vector3, b: Vector3) -> float:
	return atan2(-(b - a).z, (b - a).x)


# ---- the rim: a stone curtain wall around the whole arena ----
# Ashlar wall 13 m deep from footing to wall-walk, a battered plinth on the outer face,
# a moulded string course, crenellated parapets on both edges, buttresses every 4
# segments, a round watchtower every 16 (alternating crenellated tops and conical slate
# roofs), and iron-bracketed torches along the inner face. Where a river slips under
# the wall it passes through a stone arch with an iron grate.
func _near_culvert(th: float, tol: float) -> bool:
	for L: PackedVector3Array in streams:
		var e := atan2(L[-1].z, L[-1].x)
		if absf(wrapf(th - e, -PI, PI)) < tol:
			return true
	return false


static func _rim_at(th: float, r: float, y: float) -> Vector3:
	return Vector3(r * cos(th), y, r * sin(th))


func _build_rim_wall() -> void:
	var n := RIM_N
	var l := TAU * (R + 0.5) / n * 1.03
	for i in n:
		var th := TAU * i / n
		var th0 := TAU * (i - 0.5) / n
		var th1 := TAU * (i + 0.5) / n
		var c := cos(th)
		var s := sin(th)
		var yaw := atan2(-c, -s)   # long axis tangent
		m.use("stone")
		m.box(_rim_at(th, R + 0.5, 0.5), Vector3(l, 13.0, 3.2), yaw)     # the wall, -6 .. 7
		m.box(_rim_at(th, R + 2.4, -3.0), Vector3(l, 6.0, 1.2), yaw)     # battered plinth
		m.box(_rim_at(th, R + 2.0, 0.2), Vector3(l, 0.6, 0.6), yaw)      # plinth cap
		m.use("rock")
		m.box(_rim_at(th, R + 0.5, 4.6), Vector3(l, 0.45, 3.9), yaw)     # string course
		m.box(_rim_at(th, R + 0.5, 7.15), Vector3(l, 0.3, 3.5), yaw)     # wall-walk coping
		m.use("stone")
		_merlons(_rim_at(th0, R + 1.75, 0), _rim_at(th1, R + 1.75, 0), 7.3, 1.0, 0.7)   # outer parapet
		_merlons(_rim_at(th0, R - 0.75, 0), _rim_at(th1, R - 0.75, 0), 7.3, 0.7, 0.5)   # low inner parapet
		if i % 4 == 2 and not _near_culvert(th, 0.05):   # buttress, stepped top
			m.box(_rim_at(th, R + 3.4, -1.0), Vector3(1.8, 12.0, 1.6), yaw)
			m.box(_rim_at(th, R + 2.9, 5.6), Vector3(1.8, 1.4, 1.0), yaw)
		if i % 8 == 4:   # spires of rock hanging under the rim
			m.use("rock")
			m.frustum(_rim_at(th, R + 0.5, -45), 0, 2.6, 42, 6)
		if i % 8 == 0 and not _near_culvert(th, 0.04):   # torch on the inner face
			var p := _rim_at(th, R - 1.35, 3.6)
			var inward := Vector3(-c, 0, -s)
			m.use("iron")
			m.beam(_rim_at(th, R - 1.1, 3.3), p + inward * 0.25, 0.12, 0.12)
			m.frustum(p + inward * 0.25, 0.12, 0.28, 0.5, 6)
			m.use("glow")
			m.frustum(p + inward * 0.25 + Vector3(0, 0.5, 0), 0.22, 0, 0.7, 6)
	# watchtowers every 16 segments (about 82 m apart), set half outside the wall
	var towers := n / 16
	for k in towers:
		var th := TAU * (k + 0.5) / towers
		if _near_culvert(th, 0.06):
			th += 0.08
		var p := _rim_at(th, R + 3.0, 0)
		_round_tower(p, 4.2, -6.0, 18.5, k % 2)   # footing at -6, top at 12.5
		m.use("rock")
		m.torus(Vector3(p.x, 7.3, p.z), 4.35, 0.25, false, 20, 4)   # string course carried round
		for j in 4:   # arrow slits facing outward and along the wall
			var a := th + (j - 1.5) * 0.55
			var out := Vector3(cos(a), 0, sin(a))
			_glow_slit(p + out * 4.15, out, 9.5, 0.25, 1.6)


# ---- West base: concentric castle (after Beaumaris, Wales, begun 1295) ----
func _build_concentric(x: float, z: float) -> void:
	var F := Frame.new(x, z)
	var g := 4.5
	var outer: Array[Vector3] = []
	var inner: Array[Vector3] = []
	for k in 8:   # outer curtain: an octagon whose flat faces meet the lanes
		var a := PI / 8 + k * PI / 4
		outer.append(F.at(38 * cos(a), 38 * sin(a)))
	var gate := func(a: Vector3, b: Vector3) -> void:   # outer gate: twin round towers
		_round_tower(a, 3.4, g, 16, 0)
		_round_tower(b, 3.4, g, 16, 0)
		m.use("stone")
		m.beam(a + Vector3(0, g + 13.5, 0), b + Vector3(0, g + 13.5, 0), 3.2, 3.0)
	_curtain(outer, g, 11, 2.6, 0.9, _none, gate)
	for v in outer:
		_round_tower(v, 3.6, g, 16, 0)
	for sv: int in [-1, 1]:
		for su: int in [-1, 1]:
			inner.append(F.at(20.0 * su * sv, 20.0 * sv))
	var great_gate := func(a: Vector3, b: Vector3) -> void:   # great twin-towered gatehouses
		_round_tower(a, 4.6, g, 25, 0)
		_round_tower(b, 4.6, g, 25, 0)
		m.use("stone")
		m.beam(a + Vector3(0, g + 20.0, 0), b + Vector3(0, g + 20.0, 0), 8.0, 8.0)
		var d := (b - a).normalized()
		var o := Vector3(d.z, 0, -d.x)
		for sg: int in [-1, 1]:
			_glow_slit((a + b) * 0.5 + o * (sg * 4.05), o * sg, g + 18, 1.0, 2.4)
	_curtain(inner, g, 19, 3.2, 1.2, _none, great_gate)
	for v in inner:
		_round_tower(v, 5.5, g, 27, 0)
		var out := (v - F.c).normalized()
		_glow_slit(v + out * 5.55, out, g + 16, 0.9, 2.8)
	_round_tower(F.at(-20, 0), 4.4, g, 24, 0)   # D-tower on the rim side, the only side without a gate
	m.use("stone")   # great hall against the rim-side wall
	m.box(F.at(-15, 0, g + 5.0), Vector3(6, 10, 22), F.yaw())
	m.use("roof")
	m.prism(F.at(-15, 0, g + 11.2), Vector3(7, 2.6, 23), F.yaw())
	for k in range(-2, 3):
		_glow_slit(F.at(-11.95, k * 4.0), F.f, g + 3.0, 1.0, 3.2)
	_rubble(F.at(10, 30), 4, 10, g)   # siege debris in the outer ward
	_rubble(F.at(-28, -18), 4, 10, g)


# ---- East base: bastion fort (after the Castillo de San Marcos, Florida, 1672-95) ----
func _build_bastion_fort(x: float, z: float) -> void:
	var F := Frame.new(x, z)
	var g := 4.5
	var h := 18.0
	var star: Array[Vector3] = []
	var salients: Array[Vector3] = []
	for cu: int in [-1, 1]:
		for cv: int in [-1, 1]:   # an arrowhead bastion at each corner of the square
			for q in [[h, h - 7], [h + 5, h - 7], [h + 10, h + 10], [h - 7, h + 5], [h - 7, h]]:
				star.append(F.at(cu * q[0], cv * q[1]))
			salients.append(F.at(cu * (h + 10), cv * (h + 10)))
	var ccx := F.c.x
	var ccz := F.c.z
	var by_angle := func(a: Vector3, b: Vector3) -> bool:   # the outline is star-shaped about its centre
		return atan2(a.z - ccz, a.x - ccx) < atan2(b.z - ccz, b.x - ccx)
	star.sort_custom(by_angle)
	var gate := func(a: Vector3, b: Vector3) -> void:   # gate: massive piers and a lintel
		_square_tower(a, 2.0, g, 17, _seg_yaw(a, b), 0)
		_square_tower(b, 2.0, g, 17, _seg_yaw(a, b), 0)
		m.use("stone")
		m.beam(a + Vector3(0, g + 14.0, 0), b + Vector3(0, g + 14.0, 0), 5.2, 3.0)
	_curtain(star, g, 14, 5.0, 1.1, _none, gate)
	for p in salients:   # garitas: round sentry turrets on every bastion point
		var inward := (F.c - p).normalized()
		var q := p + inward * 2.2
		if U(0, 1) < 0.25:
			_rubble(p - inward * 3.0, 2.5, 8, g)   # one shot away
			continue
		m.use("stone")
		m.frustum(Vector3(q.x, g + 14, q.z), 1.4, 1.4, 3.4, 12)
		m.frustum(Vector3(q.x, g + 17.4, q.z), 1.6, 0, 1.8, 12)   # domed cap
	m.use("stone")   # chapel and bell tower against the rim-side curtain
	m.box(F.at(-13, 0, g + 4.5), Vector3(6, 9, 14), F.yaw())
	m.use("tile")
	m.prism(F.at(-13, 0, g + 10.1), Vector3(7, 2.4, 15), F.yaw())
	_square_tower(F.at(-13, 9.5), 2.1, g, 26, F.yaw(), 1)
	for k in range(-1, 2):
		_glow_slit(F.at(-9.95, k * 4.0), F.f, g + 2.4, 1.0, 3.0)
	_rubble(F.at(8, 13), 3, 9, g)   # fallen masonry in the parade ground
	_rubble(F.at(6, -14), 3, 9, g)


# ---- Roman castrum (2nd century): a playing-card fort with four gates ----
func _build_castrum(x: float, z: float) -> void:
	var F := Frame.new(x, z)
	var g := 5.0
	var hu := 17.0
	var hv := 13.0
	var rc := 4.0
	var poly: Array[Vector3] = []
	var cs := [[1, 1], [-1, 1], [-1, -1], [1, -1]]
	for k in 4:
		for i in 5:   # rounded corners
			var a := deg_to_rad(k * 90.0 + i * 22.5)
			poly.append(F.at(cs[k][0] * (hu - rc) + rc * cos(a), cs[k][1] * (hv - rc) + rc * sin(a)))
	var gates: Array[Vector3] = [F.at(hu, 0), F.at(-hu, 0), F.at(0, hv), F.at(0, -hv)]
	var gate := func(a: Vector3, b: Vector3) -> void:
		_square_tower(a, 1.6, g, 8, _seg_yaw(a, b), 0)
		_square_tower(b, 1.6, g, 8, _seg_yaw(a, b), 0)
		m.use("stone")
		m.beam(a + Vector3(0, g + 6.0, 0), b + Vector3(0, g + 6.0, 0), 1.8, 1.6)
	_curtain(poly, g, 5, 1.4, 0.7, gates, gate)
	for su: int in [-1, 1]:   # interval towers along the long sides
		for sv: int in [-1, 1]:
			_square_tower(F.at(su * 8.5, sv * (hv - 1.0)), 1.5, g, 7, F.yaw(), 0)
	# principia (headquarters) around a courtyard, at the crossing of the two roads
	m.use("stone")
	for sg: int in [-1, 1]:
		m.box(F.at(sg * 4.0, 0, g + 2), Vector3(1.6, 4, 9), F.yaw())
		m.box(F.at(0, sg * 4.0, g + 2), Vector3(9, 4, 1.6), F.yaw())
	m.use("tile")
	m.prism(F.at(-4.0, 0, g + 4.6), Vector3(2.4, 1.2, 10), F.yaw())
	for su: int in [-1, 1]:   # barracks blocks in the four quarters
		for sv: int in [-1, 1]:
			m.use("stone")
			m.box(F.at(su * 11.0, sv * 7.0, g + 1.5), Vector3(9, 3, 4), F.yaw())
			m.use("tile")
			m.prism(F.at(su * 11.0, sv * 7.0, g + 3.6), Vector3(4.6, 1.2, 9.6), F.yaw() + PI / 2)
			_glow_slit(F.at(su * 11.0, sv * 4.95), F.s * -sv, g + 0.6, 0.6, 1.2)


# ---- Japanese castle (17th century, after Himeji): a tiered keep on a battered stone base ----
func _build_japanese(x: float, z: float) -> void:
	var F := Frame.new(x, z)
	var g := 5.0
	var r2 := sqrt(2.0)
	var rot := F.ang() + PI / 4
	var sq: Array[Vector3] = []
	for sv: int in [-1, 1]:
		for su: int in [-1, 1]:
			sq.append(F.at(14.0 * su * sv, 14.0 * sv))
	var forced: Array[Vector3] = [F.at(14, 0)]
	var gate := func(a: Vector3, b: Vector3) -> void:   # gate with a roofed gate tower
		_square_tower(a, 1.5, g, 5, _seg_yaw(a, b), 1)
		_square_tower(b, 1.5, g, 5, _seg_yaw(a, b), 1)
		m.use("plaster")
		m.beam(a + Vector3(0, g + 4.4, 0), b + Vector3(0, g + 4.4, 0), 3.0, 2.2)
	_curtain(sq, g, 3.5, 1.6, 0, forced, gate)
	m.use("roof")   # tiled coping along the walls
	for i in sq.size():
		var a := sq[i]
		var b := sq[(i + 1) % sq.size()]
		var d := (b - a).normalized()
		var mid := (a + b) * 0.5
		if path_clear(mid.x, mid.z) < 1.5:
			continue
		m.prism(mid + Vector3(0, g + 3.9, 0), Vector3(2.2, 0.8, (b - a).length() * 0.97), atan2(-d.z, d.x) + PI / 2)
	# ishigaki: the battered stone base
	var k := F.at(-2, 0)
	m.use("stone")
	m.frustum(Vector3(k.x, g - 1, k.z), 9.5 * r2, 7.5 * r2, 8, 4, rot)
	# the tenshu: five tiers of white walls under flared roofs
	var y := g + 7
	for t in 5:
		var half := 6.4 - 1.05 * t
		var ht := 4.2 if t == 0 else 3.2
		m.use("plaster")
		m.frustum(Vector3(k.x, y, k.z), half * r2, half * r2, ht, 4, rot)
		m.use("roof")
		m.frustum(Vector3(k.x, y + ht, k.z), (half + 1.7) * r2, (half - 0.2) * r2, 1.1, 4, rot)
		for sg: int in [-1, 1]:   # lit windows
			_glow_slit(k + F.f * (sg * (half + 0.05)), F.f * sg, y + ht * 0.35, 0.9, 1.0)
		if t == 1 or t == 3:   # chidori gables
			m.use("roof")
			for sg: int in [-1, 1]:
				m.prism(k + F.f * (sg * half) + Vector3(0, y + ht + 1.3, 0), Vector3(2.6, 1.6, 4.0), F.yaw() + PI / 2)
		y += ht + 1.1
	m.use("roof")
	m.frustum(Vector3(k.x, y, k.z), 2.6 * r2, 0, 2.6, 4, rot)
	m.use("gold")   # shachihoko on the ridge
	for sg: int in [-1, 1]:
		m.box(k + F.s * (sg * 1.4) + Vector3(0, y + 1.6, 0), Vector3(0.4, 1.0, 0.4), F.yaw())
	for sv: int in [-1, 1]:   # two-tier corner turrets (yagura) at the rear corners
		var q := F.at(-11.5, sv * 11.5)
		m.use("plaster")
		m.frustum(Vector3(q.x, g - 0.5, q.z), 2.6 * r2, 2.6 * r2, 5.5, 4, rot)
		m.use("roof")
		m.frustum(Vector3(q.x, g + 5, q.z), 3.6 * r2, 0.6 * r2, 2.6, 4, rot)


# ---- Norman motte and keep (11th century): a stone keep on an earth mound, with a bailey ----
func _build_norman(x: float, z: float) -> void:
	var F := Frame.new(x, z)
	var g := 5.0
	var bailey: Array[Vector3] = []
	for k in 28:   # oval bailey wall toward the plaza
		var a := k * TAU / 28
		bailey.append(F.at(4 + 12 * cos(a), 15 * sin(a)))
	var gate := func(a: Vector3, b: Vector3) -> void:
		_square_tower(a, 1.4, g, 7.5, _seg_yaw(a, b), 0)
		_square_tower(b, 1.4, g, 7.5, _seg_yaw(a, b), 0)
		m.use("stone")
		m.beam(a + Vector3(0, g + 5.8, 0), b + Vector3(0, g + 5.8, 0), 1.6, 1.6)
	_curtain(bailey, g, 5, 1.3, 0.7, _none, gate)
	# the motte at the back, and the square keep on top (after Castle Rising, c. 1138)
	var mt := F.at(-8, 0)
	m.use("earth")
	m.frustum(Vector3(mt.x, g - 1, mt.z), 8.5, 4.8, 8, 20)
	var top := g + 7
	_square_tower(mt, 3.8, top, 13, F.yaw(), 0)
	for su: int in [-1, 1]:
		for sv: int in [-1, 1]:
			_square_tower(mt + F.f * (su * 3.6) + F.s * (sv * 3.6), 1.0, top, 15, F.yaw(), 0)
	for sg: int in [-1, 1]:
		_glow_slit(mt + F.f * (sg * 3.85), F.f * sg, top + 6, 0.8, 2.0)
		_glow_slit(mt + F.s * (sg * 3.85), F.s * sg, top + 8, 0.8, 2.0)
	m.use("trunk")   # a timber stair up the motte from the bailey
	m.beam(F.at(10.5, 0, g + 0.2), F.at(-3.5, 0, top + 0.2), 2.4, 0.4)
	m.use("stone")   # hall in the bailey
	m.box(F.at(12, 0, g + 2), Vector3(4.5, 4, 9), F.yaw())
	m.use("roof")
	m.prism(F.at(12, 0, g + 4.9), Vector3(5.2, 1.8, 9.6), F.yaw())


# ---- Kremlin-style fort (late 15th century): red brick, tented towers, a cathedral ----
func _build_kremlin(x: float, z: float) -> void:
	var F := Frame.new(x, z)
	var g := 5.0
	var tri: Array[Vector3] = [F.at(17, 0), F.at(-8.5, -14.7), F.at(-8.5, 14.7)]
	var gate := func(a: Vector3, b: Vector3) -> void:   # a tall gate tower spans each gateway
		var mid := (a + b) * 0.5
		var yaw := _seg_yaw(a, b)
		var side := (b - a).length() + 2.4
		_square_tower(a, 1.2, g, 8, yaw, 0, "brick")
		_square_tower(b, 1.2, g, 8, yaw, 0, "brick")
		m.use("brick")
		m.box(mid + Vector3(0, g + 12.5, 0), Vector3(side, 9, side), yaw)
		m.frustum(mid + Vector3(0, g + 17, 0), side * 0.5, side * 0.42, 4, 8, PI / 8)
		m.use("rooftile")
		m.frustum(mid + Vector3(0, g + 21, 0), side * 0.45, 0, side * 1.4, 8, PI / 8)
		_finial(mid + Vector3(0, g + 21 + side * 1.4, 0), 1.0)
		m.use("glow")
		m.box(mid + Vector3(0, g + 13, 0), Vector3(side + 0.1, 1.6, 1.0), yaw)   # lit clock-face band
	_curtain(tri, g, 8, 2.0, 0, _none, gate, "brick")
	for i in tri.size():   # swallowtail merlons
		var a := tri[i]
		var b := tri[(i + 1) % tri.size()]
		var n := int((b - a).length() / 1.6)
		for k in n:
			var p := a + (b - a) * ((k + 0.5) / n)
			if path_clear(p.x, p.z) < 2.5:
				continue
			var d := (b - a).normalized()
			var yaw := atan2(-d.z, d.x)
			m.use("brick")
			for sg: int in [-1, 1]:
				m.prism(p + d * (sg * 0.3) + Vector3(0, g + 8.6, 0), Vector3(0.5, 1.2, 1.6), yaw)
	for v in tri:
		_round_tower(v, 3.0, g, 13, 2, "brick")
	# cathedral with five gilded onion domes (after the Cathedral of the Dormition)
	var kc := F.at(-3, 0)
	m.use("plaster")
	m.box(kc + Vector3(0, g + 4, 0), Vector3(8, 8, 9), F.yaw())
	for d in [[0.0, 0.0], [2.4, 2.6], [2.4, -2.6], [-2.4, 2.6], [-2.4, -2.6]]:
		var q: Vector3 = kc + F.f * d[0] + F.s * d[1]
		var big := 1.3 if d[0] == 0.0 else 1.0
		m.use("plaster")
		m.frustum(Vector3(q.x, g + 8, q.z), 1.0 * big, 1.0 * big, 2.2 * big, 12)
		m.use("gold")
		m.frustum(Vector3(q.x, g + 8 + 2.2 * big, q.z), 1.0 * big, 1.5 * big, 0.9 * big, 12)
		m.frustum(Vector3(q.x, g + 8 + 3.1 * big, q.z), 1.5 * big, 0, 2.0 * big, 12)
		_finial(Vector3(q.x, g + 8 + 5.1 * big, q.z), 0.7)


# ---- Victorian gas lamps along some of the trails ----
## A cast-iron post with a fluted column, a ladder bar and a glass lantern.
func _victorian_lamp(p: Vector3, yaw: float) -> void:
	var g := terrain_y(p.x, p.z)
	m.use("iron")
	m.frustum(Vector3(p.x, g - 0.3, p.z), 0.4, 0.3, 0.8, 8)     # plinth
	m.frustum(Vector3(p.x, g + 0.5, p.z), 0.16, 0.11, 3.4, 8)   # fluted column
	m.torus(Vector3(p.x, g + 1.2, p.z), 0.17, 0.05, false, 10, 4)
	m.torus(Vector3(p.x, g + 3.85, p.z), 0.15, 0.05, false, 10, 4)
	var ax := Vector3(cos(yaw), 0, -sin(yaw))
	m.beam(p + ax * -0.55 + Vector3(0, g + 3.7, 0), p + ax * 0.55 + Vector3(0, g + 3.7, 0), 0.06, 0.06)   # ladder bar
	m.frustum(Vector3(p.x, g + 3.9, p.z), 0.22, 0.32, 0.16, 4, PI / 4 - yaw)
	m.use("gaslight")
	m.box(Vector3(p.x, g + 4.45, p.z), Vector3(0.44, 0.78, 0.44), yaw)
	m.use("iron")
	m.frustum(Vector3(p.x, g + 4.84, p.z), 0.38, 0.04, 0.5, 4, PI / 4 - yaw)
	m.frustum(Vector3(p.x, g + 5.3, p.z), 0.05, 0, 0.3, 6)


func _build_lamps() -> void:
	for t in trails.size():
		# lit: the plaza approaches, the axis paths, castle gates and the axis trails;
		# the stealth flanks and outer ambush loops stay dark
		var k := t % 8
		var lit := t >= 32 or k == 0 or k == 2 or k == 4 or k == 7
		if not lit:
			continue
		var T: PackedVector3Array = trails[t]
		var run := 8.0
		var side := 1
		for i in range(1, T.size() - 1):
			run += (T[i] - T[i - 1]).length()
			if run < 16:
				continue
			var d := (T[i + 1] - T[i - 1]).normalized()
			var off := side * (TRAIL_W / 2 + 1.0)
			var q := Vector3(T[i].x - d.z * off, 0, T[i].z + d.x * off)
			var bad := lane_dist(q.x, q.z) < LANE_W / 2 + 2 or river_dist(q.x, q.z) < RIVER_W / 2 + 2 \
					or in_lake(q.x, q.z, 2) or hyp(q.x, q.z) < PLAZA_R + 2
			for ci in cx.size():
				bad = bad or hyp(q.x - cx[ci], q.z - cz[ci]) < cr[ci] + 1
			if bad:
				continue
			_victorian_lamp(q, atan2(-d.z, d.x))
			run = 0.0
			side = -side


# ---- villages: the old human quarters beside each castle ----
func _plan_villages() -> void:
	for ci in cx.size():
		if ctype[ci] == CONCENTRIC or ctype[ci] == BASTION:
			continue
		var placed := 0
		for t in 800:
			if placed >= 7:
				break
			var a := U(0, TAU)
			var d := cr[ci] + U(6, 22)
			var x := cx[ci] + d * cos(a)
			var z := cz[ci] + d * sin(a)
			if blocked(x, z, 1.5):
				continue
			var ok := true
			for i in hx.size():
				ok = ok and hyp(x - hx[i], z - hz[i]) > 8.5
			if not ok:
				continue
			hx.append(x)
			hz.append(z)
			hyaw.append(atan2(cz[ci] - z, cx[ci] - x))
			placed += 1


func _build_villages() -> void:
	for i in hx.size():
		var g := terrain_y(hx[i], hz[i])
		var yaw := -hyaw[i]
		var dir := Vector3(cos(hyaw[i]), 0, sin(hyaw[i]))
		var side := Vector3(-dir.z, 0, dir.x)
		var longhouse := i % 3 == 0
		var l := 8.5 if longhouse else 4.6
		var w := 4.0
		var ht := 2.8 if longhouse else 3.2
		m.use("stone")
		m.box(Vector3(hx[i], g + ht / 2 - 0.3, hz[i]), Vector3(w, ht + 0.6, l), yaw)
		m.use("roof")
		m.prism(Vector3(hx[i], g + ht + 0.9, hz[i]), Vector3(w + 0.8, 2.0, l + 0.6), yaw)
		m.use("stone")   # chimney
		var ch := Vector3(hx[i], 0, hz[i]) + side * (l * 0.3)
		m.box(Vector3(ch.x, g + ht + 1.5, ch.z), Vector3(0.7, 2.0, 0.7), yaw)
		m.use("glow")   # lit door and window facing the castle
		var d := Vector3(hx[i], 0, hz[i]) + dir * (w / 2 + 0.05)
		m.box(Vector3(d.x, g + 0.9, d.z), Vector3(0.1, 1.8, 0.9), yaw)
		var wp := d + side * (l * 0.28)
		m.box(Vector3(wp.x, g + 1.6, wp.z), Vector3(0.1, 0.7, 0.6), yaw)


func _build_castles() -> void:
	for i in cx.size():
		match ctype[i]:
			CONCENTRIC:
				worn = true
				_build_concentric(cx[i], cz[i])
				worn = false
			BASTION:
				worn = true
				_build_bastion_fort(cx[i], cz[i])
				worn = false
			CASTRUM:
				_build_castrum(cx[i], cz[i])
			JAPANESE:
				_build_japanese(cx[i], cz[i])
			NORMAN:
				_build_norman(cx[i], cz[i])
			KREMLIN:
				_build_kremlin(cx[i], cz[i])
			GOTHIC:
				_gothic_castle(cx[i], cz[i], 1.1)
				_gothic_details(cx[i], cz[i], 1.1)
