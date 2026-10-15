@tool
## The Veritas - the arena builder's mesh: polygons sorted by material.
##
## The arena generator adds shapes (boxes, cylinders, rings, spheres...) to it,
## exactly like the C++ generator did. to_node() turns it into one MeshInstance3D
## per material (named after the material), with normals, texture coordinates and,
## for the ground, vertex shading.
class_name ArenaMesh
extends RefCounted

## Surfaces drawn with smooth (shared) normals; everything else is flat-shaded.
const SMOOTH := ["terrain", "dome", "planet", "moon", "atmo", "cloud", "mist", "nebula", "lake",
		"shieldlight", "shielddark", "shadowmist", "solis", "luna", "leafred", "willow"]

var rng: RandomNumberGenerator
## While set, "stone" means this stone instead (rim wall, houses, plaza...).
var stone_alias := ""

var verts := PackedVector3Array()
var colors := PackedColorArray()          # r < 0: no colour
var face_idx := PackedInt32Array()        # every polygon's vertex indices, one after another
var face_start := PackedInt32Array()
var face_len := PackedInt32Array()
var face_mat := PackedInt32Array()
var mat_names: Array[String] = []
var _mat_id := {}
var _cur := 0


func _init() -> void:
	use("stone")


func use(m: String) -> void:
	if m == "stone" and stone_alias != "":
		m = stone_alias
	if not _mat_id.has(m):
		_mat_id[m] = mat_names.size()
		mat_names.append(m)
	_cur = _mat_id[m]


func vert(p: Vector3) -> int:
	verts.append(p)
	colors.append(Color(-1, -1, -1))
	return verts.size() - 1


func mark() -> int:
	return verts.size()


## Colours the vertices made since `from`: fn(position) -> Color.
func color_since(from: int, fn: Callable) -> void:
	for i in range(from, verts.size()):
		colors[i] = fn.call(verts[i])


## Moves the vertices made since `from`: fn(position) -> position.
func transform_since(from: int, fn: Callable) -> void:
	for i in range(from, verts.size()):
		verts[i] = fn.call(verts[i])


# ---------------------------------------------------------------- faces ----

func _normal(f: PackedInt32Array) -> Vector3:   # Newell's method
	var n := Vector3.ZERO
	var cnt := f.size()
	for i in cnt:
		var a := verts[f[i]]
		var b := verts[f[(i + 1) % cnt]]
		n.x += (a.y - b.y) * (a.z + b.z)
		n.y += (a.z - b.z) * (a.x + b.x)
		n.z += (a.x - b.x) * (a.y + b.y)
	return n


func _centroid(f: PackedInt32Array) -> Vector3:
	var c := Vector3.ZERO
	for i in f:
		c += verts[i]
	return c / float(f.size())


func _add(f: PackedInt32Array) -> void:
	face_start.append(face_idx.size())
	face_len.append(f.size())
	face_mat.append(_cur)
	face_idx.append_array(f)


## Polygon whose normal points away from `inside` (convex shapes).
func face_away(f: PackedInt32Array, inside: Vector3) -> void:
	if _normal(f).dot(_centroid(f) - inside) < 0.0:
		f.reverse()
	_add(f)


## Polygon whose normal points toward `ref`.
func face_toward(f: PackedInt32Array, ref: Vector3) -> void:
	if _normal(f).dot(_centroid(f) - ref) >= 0.0:
		f.reverse()
	_add(f)


func face_up(f: PackedInt32Array) -> void:
	if _normal(f).y < 0.0:
		f.reverse()
	_add(f)


func face_down(f: PackedInt32Array) -> void:
	if _normal(f).y > 0.0:
		f.reverse()
	_add(f)


func raw_quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	_add(PackedInt32Array([vert(a), vert(b), vert(c), vert(d)]))


# ---------------------------------------------------------------- shapes ----

## Cylinder / cone / frustum standing on `b`. Radius 0 gives a sharp point.
func frustum(b: Vector3, r0: float, r1: float, h: float, seg: int, rot := 0.0, bottom_cap := true) -> void:
	var mid := Vector3(b.x, b.y + h * 0.5, b.z)
	var lo := _ring_of(b, r0, b.y, seg, rot)
	var hi := _ring_of(b, r1, b.y + h, seg, rot)
	for i in seg:
		var j := (i + 1) % seg
		if r0 > 0.0 and r1 > 0.0:
			face_away(PackedInt32Array([lo[i], lo[j], hi[j], hi[i]]), mid)
		elif r0 <= 0.0:
			face_away(PackedInt32Array([lo[0], hi[j], hi[i]]), mid)
		else:
			face_away(PackedInt32Array([lo[i], lo[j], hi[0]]), mid)
	if r0 > 0.0 and bottom_cap:
		face_away(lo, mid)
	if r1 > 0.0:
		face_away(hi, mid)


func _ring_of(b: Vector3, r: float, y: float, seg: int, rot: float) -> PackedInt32Array:
	var out := PackedInt32Array()
	if r <= 0.0:
		out.append(vert(Vector3(b.x, y, b.z)))
		return out
	for i in seg:
		var a := rot + TAU * i / seg
		out.append(vert(Vector3(b.x + r * cos(a), y, b.z + r * sin(a))))
	return out


## Cylinder / cone between two arbitrary points.
func tube(a: Vector3, b: Vector3, r0: float, r1: float, seg: int, caps := true) -> void:
	var ax := b - a
	var l := ax.length()
	if l < 1e-4:
		return
	ax /= l
	var up := Vector3(1, 0, 0) if absf(ax.y) > 0.9 else Vector3(0, 1, 0)
	var u := ax.cross(up).normalized()
	var w := ax.cross(u)
	var mid := (a + b) * 0.5
	var lo := PackedInt32Array()
	var hi := PackedInt32Array()
	for k in seg:
		var t := TAU * k / seg
		var d := u * cos(t) + w * sin(t)
		lo.append(vert(a + d * r0))
		if r1 > 0.0:
			hi.append(vert(b + d * r1))
	if r1 <= 0.0:
		hi.append(vert(b))
	for k in seg:
		var j := (k + 1) % seg
		if r1 > 0.0:
			face_away(PackedInt32Array([lo[k], lo[j], hi[j], hi[k]]), mid)
		else:
			face_away(PackedInt32Array([lo[k], lo[j], hi[0]]), mid)
	if caps:
		face_away(lo, mid)
		if r1 > 0.0:
			face_away(hi, mid)


## Ring (torus) around axis n, centred at c.
func ring(c: Vector3, n: Vector3, rm_big: float, rm: float, ms := 32, ns := 6) -> void:
	n = n.normalized()
	var up := Vector3(1, 0, 0) if absf(n.y) > 0.9 else Vector3(0, 1, 0)
	var u := n.cross(up).normalized()
	var w := n.cross(u)
	var g: Array[PackedInt32Array] = []
	var centers := PackedVector3Array()
	for i in ms:
		var a := TAU * i / ms
		var rd := u * cos(a) + w * sin(a)
		centers.append(c + rd * rm_big)
		var row := PackedInt32Array()
		for j in ns:
			var b := TAU * j / ns
			row.append(vert(centers[i] + rd * (rm * cos(b)) + n * (rm * sin(b))))
		g.append(row)
	for i in ms:
		for j in ns:
			var i2 := (i + 1) % ms
			var j2 := (j + 1) % ns
			face_away(PackedInt32Array([g[i][j], g[i2][j], g[i2][j2], g[i][j2]]), centers[i])


## Box centred at c, turned by `yaw` about Y. Local X = (cos yaw, 0, -sin yaw),
## local Z = (sin yaw, 0, cos yaw).
func box(c: Vector3, s: Vector3, yaw := 0.0) -> void:
	var cy := cos(yaw)
	var sy := sin(yaw)
	var id := PackedInt32Array()
	for i in 8:
		var lx := (0.5 if (i & 1) != 0 else -0.5) * s.x
		var ly := (0.5 if (i & 2) != 0 else -0.5) * s.y
		var lz := (0.5 if (i & 4) != 0 else -0.5) * s.z
		id.append(vert(Vector3(c.x + lx * cy + lz * sy, c.y + ly, c.z - lx * sy + lz * cy)))
	_box_faces(id, c)


## Slanted bar from a to b (buttresses, arch ribs, parapets, rays).
func beam(a: Vector3, b: Vector3, w: float, h: float) -> void:
	var d := b - a
	var l := d.length()
	if l < 1e-4:
		return
	var ex := d / l
	var up := Vector3(1, 0, 0) if absf(ex.y) > 0.99 else Vector3(0, 1, 0)
	var ez := ex.cross(up).normalized()
	var ey := ez.cross(ex)
	var id := PackedInt32Array()
	for i in 8:
		id.append(vert(a + ex * (l if (i & 1) != 0 else 0.0) + ey * (h * 0.5 if (i & 2) != 0 else -h * 0.5)
				+ ez * (w * 0.5 if (i & 4) != 0 else -w * 0.5)))
	_box_faces(id, (a + b) * 0.5)


## Gable / pointed cap: footprint s.x by s.z, height s.y, ridge along local Z.
func prism(c: Vector3, s: Vector3, yaw := 0.0) -> void:
	var cy := cos(yaw)
	var sy := sin(yaw)
	var hx := s.x / 2.0
	var hy := s.y / 2.0
	var hz := s.z / 2.0
	var a0 := _local(c, cy, sy, -hx, -hy, -hz)
	var a1 := _local(c, cy, sy, hx, -hy, -hz)
	var a2 := _local(c, cy, sy, hx, -hy, hz)
	var a3 := _local(c, cy, sy, -hx, -hy, hz)
	var r0 := _local(c, cy, sy, 0, hy, -hz)
	var r1 := _local(c, cy, sy, 0, hy, hz)
	face_away(PackedInt32Array([a0, a1, a2, a3]), c)
	face_away(PackedInt32Array([a0, a1, r0]), c)
	face_away(PackedInt32Array([a3, a2, r1]), c)
	face_away(PackedInt32Array([a0, a3, r1, r0]), c)
	face_away(PackedInt32Array([a1, a2, r1, r0]), c)


func _local(c: Vector3, cy: float, sy: float, lx: float, ly: float, lz: float) -> int:
	return vert(Vector3(c.x + lx * cy + lz * sy, c.y + ly, c.z - lx * sy + lz * cy))


## Ring (torus). vertical = false: lies flat in XZ; true: stands in the XY plane.
func torus(c: Vector3, rm_big: float, rm: float, vertical: bool, ms := 48, ns := 8) -> void:
	var g: Array[PackedInt32Array] = []
	var centers := PackedVector3Array()
	for i in ms:
		var u := TAU * i / ms
		var cu := cos(u)
		var su := sin(u)
		centers.append(Vector3(c.x + rm_big * cu, c.y + rm_big * su, c.z) if vertical
				else Vector3(c.x + rm_big * cu, c.y, c.z + rm_big * su))
		var row := PackedInt32Array()
		for j in ns:
			var v := TAU * j / ns
			var rho := rm_big + rm * cos(v)
			var h := rm * sin(v)
			row.append(vert(Vector3(c.x + rho * cu, c.y + rho * su, c.z + h) if vertical
					else Vector3(c.x + rho * cu, c.y + h, c.z + rho * su)))
		g.append(row)
	for i in ms:
		for j in ns:
			var i2 := (i + 1) % ms
			var j2 := (j + 1) % ns
			face_away(PackedInt32Array([g[i][j], g[i2][j], g[i2][j2], g[i][j2]]), centers[i])


## UV sphere with optional random jitter (rocks) and vertical squash `sy` (clouds, mist).
func sphere(c: Vector3, r: float, lat: int, lon: int, jit: float, sy := 1.0) -> void:
	var top := vert(Vector3(c.x, c.y + _jr(r, jit) * sy, c.z))
	var g: Array[PackedInt32Array] = []
	for i in range(1, lat):
		var p := PI * i / lat
		var row := PackedInt32Array()
		for j in lon:
			var t := TAU * j / lon
			var q := _jr(r, jit)
			row.append(vert(Vector3(c.x + q * sin(p) * cos(t), c.y + q * cos(p) * sy, c.z + q * sin(p) * sin(t))))
		g.append(row)
	var bot := vert(Vector3(c.x, c.y - _jr(r, jit) * sy, c.z))
	for j in lon:
		var j2 := (j + 1) % lon
		face_away(PackedInt32Array([top, g[0][j2], g[0][j]]), c)
		face_away(PackedInt32Array([bot, g[-1][j], g[-1][j2]]), c)
	for i in g.size() - 1:
		for j in lon:
			var j2 := (j + 1) % lon
			face_away(PackedInt32Array([g[i][j], g[i + 1][j], g[i + 1][j2], g[i][j2]]), c)


func _jr(r: float, jit: float) -> float:
	return r * (1.0 + jit * rng.randf_range(-1.0, 1.0))


## Polar grid: fn(a, theta) -> point, with a in [0, 1] from the centre to the edge.
## orient: +1 normals up, -1 down, 0 away from `ref`, 2 toward `ref`.
func grid(nr: int, ns: int, fn: Callable, orient: int, ref := Vector3.ZERO) -> void:
	var c := vert(fn.call(0.0, 0.0))
	var rings: Array[PackedInt32Array] = []
	for i in nr:
		var row := PackedInt32Array()
		for j in ns:
			row.append(vert(fn.call((i + 1) / float(nr), TAU * j / ns)))
		rings.append(row)
	for j in ns:
		_emit(PackedInt32Array([c, rings[0][j], rings[0][(j + 1) % ns]]), orient, ref)
	for i in nr - 1:
		for j in ns:
			var j2 := (j + 1) % ns
			_emit(PackedInt32Array([rings[i][j], rings[i + 1][j], rings[i + 1][j2], rings[i][j2]]), orient, ref)


func _emit(f: PackedInt32Array, orient: int, ref: Vector3) -> void:
	if orient == 2:
		face_toward(f, ref)
	elif orient == 1:
		face_up(f)
	elif orient == -1:
		face_down(f)
	else:
		face_away(f, ref)


func _box_faces(id: PackedInt32Array, c: Vector3) -> void:
	const F := [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]]
	for f in F:
		face_away(PackedInt32Array([id[f[0]], id[f[1]], id[f[2]], id[f[3]]]), c)


# ------------------------------------------------------------ to Godot ----

## One MeshInstance3D per material, named after it, under a "LuxArena" node.
func to_node(progress := Callable()) -> Node3D:
	var root := Node3D.new()
	root.name = "LuxArena"
	var nm := mat_names.size()
	var nf := face_len.size()

	# Sort the polygons by material (counting sort).
	var counts := PackedInt32Array()
	counts.resize(nm)
	counts.fill(0)
	for fi in nf:
		counts[face_mat[fi]] += 1
	var first := PackedInt32Array()
	first.resize(nm + 1)
	first[0] = 0
	for i in nm:
		first[i + 1] = first[i] + counts[i]
	var fill := first.duplicate()
	var order := PackedInt32Array()
	order.resize(nf)
	for fi in nf:
		var mi := face_mat[fi]
		order[fill[mi]] = fi
		fill[mi] += 1

	# Area-weighted vertex normals for the smooth surfaces.
	var vn := PackedVector3Array()
	vn.resize(verts.size())
	vn.fill(Vector3.ZERO)
	for mi in nm:
		if not (mat_names[mi] in SMOOTH):
			continue
		for o in range(first[mi], first[mi + 1]):
			var f := _face(order[o])
			var n := _normal(f)
			for v in f:
				vn[v] += n

	var remap := PackedInt32Array()
	remap.resize(verts.size())
	var stamp := PackedInt32Array()
	stamp.resize(verts.size())
	stamp.fill(-1)

	for mi in nm:
		if first[mi + 1] == first[mi]:
			continue
		var name := mat_names[mi]
		var tile := ArenaMaterials.tile_of(name)
		var smooth := name in SMOOTH
		var coloured := false
		var P := PackedVector3Array()
		var N := PackedVector3Array()
		var UV := PackedVector2Array()
		var C := PackedColorArray()
		var I := PackedInt32Array()
		for o in range(first[mi], first[mi + 1]):
			var f := _face(order[o])
			if colors[f[0]].r >= 0.0:
				coloured = true
			var r := PackedInt32Array()
			if smooth:
				for v in f:
					if stamp[v] != mi:
						stamp[v] = mi
						remap[v] = P.size()
						var n := vn[v].normalized()
						if n == Vector3.ZERO:
							n = Vector3.UP
						P.append(verts[v])
						N.append(n)
						UV.append(_uv(verts[v], Vector3.UP if name == "terrain" else n, tile))
						C.append(_col(v))
					r.append(remap[v])
			else:
				var n := _normal(f).normalized()
				if n == Vector3.ZERO:
					n = Vector3.UP
				for v in f:
					r.append(P.size())
					P.append(verts[v])
					N.append(n)
					UV.append(_uv(verts[v], n, tile))
					C.append(_col(v))
			# Godot's front faces wind clockwise: fan the polygon the other way round.
			for k in range(1, r.size() - 1):
				I.append(r[0])
				I.append(r[k + 1])
				I.append(r[k])
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = P
		arrays[Mesh.ARRAY_NORMAL] = N
		arrays[Mesh.ARRAY_TEX_UV] = UV
		if coloured:
			arrays[Mesh.ARRAY_COLOR] = C
		arrays[Mesh.ARRAY_INDEX] = I
		var mesh := ArrayMesh.new()
		mesh.resource_name = name
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		mesh.surface_set_material(0, ArenaMaterials.make(name, coloured))
		var inst := MeshInstance3D.new()
		inst.name = name
		inst.mesh = mesh
		root.add_child(inst)
		if progress.is_valid():
			progress.call("mesh %s: %d triangles" % [name, I.size() / 3])
	return root


func _face(fi: int) -> PackedInt32Array:
	var s := face_start[fi]
	return face_idx.slice(s, s + face_len[fi])


func _col(v: int) -> Color:
	var c := colors[v]
	return Color(1, 1, 1) if c.r < 0.0 else c


## Texture coordinates: the surface is projected from the side it faces most,
## so a texture repeats every `tile` metres on walls, floors and roofs alike.
static func _uv(p: Vector3, n: Vector3, tile: float) -> Vector2:
	var a := n.abs()
	if a.y >= a.x and a.y >= a.z:
		return Vector2(p.x, p.z) / tile
	if a.x >= a.z:
		return Vector2(p.z, -p.y) / tile
	return Vector2(p.x, -p.y) / tile
