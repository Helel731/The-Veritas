#!/usr/bin/env python3
"""Convert lux_arena.obj/.mtl into a single binary glTF (.glb) for Godot.

One node and mesh per material (named after it), so Godot gets a MeshInstance3D
per material, the same layout as in Blender. Materials carry colour, glow
(KHR_materials_emissive_strength), glass and metal. Faces without normals get
flat normals; n-gons are fanned into triangles.

usage: obj2glb.py in.obj out.glb
"""
import json, struct, sys
from collections import OrderedDict
import numpy as np

# glow strengths, as in the Blender script
GLOW = {"glow": 1.4, "path": 1.1, "gaslight": 2.2, "gold": 1.5, "domerib": 2, "domeweb": 2, "star": 4, "starwarm": 4,
        "galaxycore": 4, "crystal": 2.5, "shieldlight": 3, "shielddark": 2, "solis": 4, "solisrays": 3, "luna": 3,
        "lunahalo": 2.5, "waterfall": 1.5}
METAL = {"iron": 0.7, "gold": 0.8}
# Left out of the map for now: Solis, Luna and their orbit come later.
SKIP = {"solis", "solisrays", "luna", "lunadark", "lunahalo", "orbit"}
ROUGH = {"dome": 0.05, "lake": 0.2, "iron": 0.5, "gold": 0.35, "obelisk": 0.6}


def read_mtl(path):
    mats, cur = OrderedDict(), None
    for line in open(path):
        p = line.split()
        if not p:
            continue
        if p[0] == "newmtl":
            cur = p[1]
            mats[cur] = {"Kd": [0.5] * 3, "Ke": [0.0] * 3, "d": 1.0}
        elif cur and p[0] in ("Kd", "Ke"):
            mats[cur][p[0]] = [float(x) for x in p[1:4]]
        elif cur and p[0] == "d":
            mats[cur]["d"] = float(p[1])
    return mats


def main(src, dst):
    mats = read_mtl(src[:-4] + ".mtl")
    pos, col, nrm = [], [], []
    groups = OrderedDict()  # material -> list of (vi[], ni[] or None)
    mat = None
    with open(src) as f:
        for line in f:
            if line.startswith("v "):
                p = line.split()
                pos.append((float(p[1]), float(p[2]), float(p[3])))
                col.append((float(p[4]), float(p[5]), float(p[6])) if len(p) >= 7 else None)
            elif line.startswith("vn "):
                p = line.split()
                nrm.append((float(p[1]), float(p[2]), float(p[3])))
            elif line.startswith("usemtl"):
                mat = line.split()[1]
                groups.setdefault(mat, [])
            elif line.startswith("f "):
                vi, ni = [], []
                for t in line.split()[1:]:
                    a = t.split("/")
                    vi.append(int(a[0]) - 1)
                    ni.append(int(a[2]) - 1 if len(a) > 2 and a[2] else -1)
                groups[mat].append((vi, ni))
    P = np.array(pos, dtype=np.float32)
    N = np.array(nrm, dtype=np.float32) if nrm else np.zeros((0, 3), np.float32)

    gl = {"asset": {"version": "2.0", "generator": "The Veritas obj2glb"}, "scene": 0,
          "scenes": [{"name": "LuxArena", "nodes": []}], "nodes": [], "meshes": [], "materials": [],
          "accessors": [], "bufferViews": [], "buffers": [], "extensionsUsed": ["KHR_materials_emissive_strength"]}
    blob = bytearray()

    def add_view(data, target):
        while len(blob) % 4:
            blob.append(0)
        off = len(blob)
        blob.extend(data)
        gl["bufferViews"].append({"buffer": 0, "byteOffset": off, "byteLength": len(data), "target": target})
        return len(gl["bufferViews"]) - 1

    def add_acc(arr, comp, typ, target, minmax=False):
        v = add_view(arr.tobytes(), target)
        a = {"bufferView": v, "componentType": comp, "count": int(arr.shape[0]), "type": typ}
        if minmax:
            a["min"] = arr.min(axis=0).tolist()
            a["max"] = arr.max(axis=0).tolist()
        gl["accessors"].append(a)
        return len(gl["accessors"]) - 1

    total_v = total_t = 0
    for name, faces in groups.items():
        if not faces or name in SKIP:
            continue
        m = mats.get(name, {"Kd": [0.5] * 3, "Ke": [0] * 3, "d": 1.0})
        has_col = any(col[f[0][0]] is not None for f in faces[:50])
        verts, norms, cols, idx = [], [], [], []
        cache = {}
        for vi, ni in faces:
            smooth = all(n >= 0 for n in ni) and len(N) > 0
            if not smooth:
                a, b, c = P[vi[0]], P[vi[1]], P[vi[2]]
                fn = np.cross(b - a, c - a)
                l = float(np.linalg.norm(fn))
                fn = fn / l if l > 1e-12 else np.array([0, 1, 0], np.float32)
            corner = []
            for k, v in enumerate(vi):
                if smooth:
                    key = (v, ni[k])
                    j = cache.get(key)
                    if j is None:
                        j = cache[key] = len(verts)
                        verts.append(P[v]); norms.append(N[ni[k]])
                        if has_col: cols.append(col[v] or (1, 1, 1))
                else:
                    j = len(verts)
                    verts.append(P[v]); norms.append(fn)
                    if has_col: cols.append(col[v] or (1, 1, 1))
                corner.append(j)
            for k in range(1, len(corner) - 1):
                idx += (corner[0], corner[k], corner[k + 1])
        V = np.asarray(verts, dtype=np.float32)
        Nn = np.asarray(norms, dtype=np.float32)
        Nn /= np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-12)
        I = np.asarray(idx, dtype=np.uint32)
        attrs = {"POSITION": add_acc(V, 5126, "VEC3", 34962, True), "NORMAL": add_acc(Nn, 5126, "VEC3", 34962)}
        if has_col:
            attrs["COLOR_0"] = add_acc(np.asarray(cols, dtype=np.float32), 5126, "VEC3", 34962)
        ia = add_acc(I, 5125, "SCALAR", 34963)

        kd, ke, d = m["Kd"], m["Ke"], m["d"]
        base = [1.0, 1.0, 1.0, d] if has_col else [kd[0], kd[1], kd[2], d]
        mat_json = {"name": name, "doubleSided": True,
                    "pbrMetallicRoughness": {"baseColorFactor": base, "metallicFactor": METAL.get(name, 0.0),
                                             "roughnessFactor": ROUGH.get(name, 0.9)}}
        if max(ke) > 0.001:
            mat_json["emissiveFactor"] = [min(1.0, x) for x in ke]
            mat_json["extensions"] = {"KHR_materials_emissive_strength": {"emissiveStrength": GLOW.get(name, 1.5)}}
        if d < 0.99:
            mat_json["alphaMode"] = "BLEND"
        gl["materials"].append(mat_json)
        gl["meshes"].append({"name": name, "primitives": [{"attributes": attrs, "indices": ia,
                                                           "material": len(gl["materials"]) - 1}]})
        gl["nodes"].append({"name": name, "mesh": len(gl["meshes"]) - 1})
        gl["scenes"][0]["nodes"].append(len(gl["nodes"]) - 1)
        total_v += len(V); total_t += len(I) // 3

    while len(blob) % 4:
        blob.append(0)
    gl["buffers"].append({"byteLength": len(blob)})
    js = json.dumps(gl, separators=(",", ":")).encode()
    while len(js) % 4:
        js += b" "
    with open(dst, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack("<II", len(blob), 0x004E4942)); f.write(blob)
    print(f"{dst}: {len(gl['meshes'])} meshes, {total_v} vertices, {total_t} triangles, {len(blob)/1e6:.1f} MB")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
