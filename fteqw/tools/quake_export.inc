// ============================================================================
// FTEQW / Quake 3 BSP export  (lux_arena --quake <gamedir>)
//
// Writes the arena in the engine's own formats, ready for q3map2:
//   <gamedir>/maps/luxarena.map            the map: sky box, models, lights, spawns
//   <gamedir>/models/veritas/<part>.obj    one model per material, in Quake units
//                                          (32 units = 1 m, Z up) with texture
//                                          coordinates, named after its shader
// Each material gets the texture that matches what it is (castle stone, cobbles,
// orange sand, bark, leaves, water...), how large one texture repeat is in metres,
// and whether it is solid (q3map2 builds collision for it) and lightmapped.
// Solis, Luna and the far sky are left out: the sky is a shader (veritas_stars).
// ============================================================================

namespace quake {

constexpr float kUnits = 32.0f;   // Quake units per metre

// Quake space: x east, y north, z up.  Our space: x, y up, z.
inline V3 toQ(V3 p) { return V3{p.x * kUnits, -p.z * kUnits, p.y * kUnits}; }
// Models are written Y-up (only scaled): q3map2 turns imported models to Z-up itself.
inline V3 toModel(V3 p) { return p * kUnits; }

enum : int { kSolid = 2, kLightmapped = 4, kTerrain = 16 };
// Vertex lighting (light baked into each vertex, like Gothic 1) compiles in minutes;
// lightmaps (kLightmapped) look sharper but take hours on a map this size.
constexpr bool kUseLightmaps = false;

struct QMat {
    const char* mat;      // generator material
    const char* shader;   // textures/veritas/<shader>
    float tile;           // metres per texture repeat
    int flags;            // misc_model spawnflags
    float lmscale;        // lightmap scale (bigger = coarser) for lightmapped parts
};

const QMat kMats[] = {
    // ground and paths
    {"terrain",    "sand_orange",    8.0f, kLightmapped, 4.0f},   // collision: our own column brushes (see groundBrushes)
    {"lane",       "cobble",         3.0f, kLightmapped, 2.0f},   // walked on via the ground below (0.25 m): no seams
    {"trail",      "gravel",         3.0f, kLightmapped, 3.0f},
    {"earth",      "earth",          4.0f, kSolid | kTerrain | kLightmapped, 3.0f},
    {"rock",       "rock",           6.0f, kLightmapped, 4.0f},   // spires under the island and boulders: no collision (keeps the map small)
    {"rubble",     "rock",           6.0f, kSolid | kLightmapped, 4.0f},   // the heap at the obelisk's foot: solid
    // stone of every kind
    {"stone",      "castle_stone",   3.0f, kSolid | kLightmapped, 2.0f},
    {"rimstone",   "rim_stone",      5.0f, kSolid | kLightmapped, 3.0f},
    {"housestone", "house_stone",    3.0f, kSolid | kLightmapped, 2.0f},
    {"plazastone", "plaza_stone",    4.0f, kSolid | kLightmapped, 2.0f},
    {"obelisk",    "obelisk_black",  4.0f, kSolid | kLightmapped, 2.0f},
    {"brick",      "red_brick",      3.0f, kSolid | kLightmapped, 2.0f},
    {"plaster",    "plaster_white",  3.0f, kSolid | kLightmapped, 2.0f},
    {"scorch",     "scorch",         3.0f, 0, 0},
    // roofs
    {"roof",       "slate",          3.0f, kSolid | kLightmapped, 2.0f},
    {"rooftile",   "green_shingle",  3.0f, kSolid | kLightmapped, 2.0f},
    {"tile",       "terracotta",     3.0f, kSolid | kLightmapped, 2.0f},
    // forest
    {"trunk",      "bark",           2.0f, kSolid, 0},
    {"tree",       "leaves_pine",    3.0f, 0, 0},
    {"shadowtree", "leaves_shadow",  3.0f, 0, 0},
    {"leafred",    "leaves_red",     3.0f, 0, 0},
    {"leafcedar",  "leaves_cedar",   3.0f, 0, 0},
    {"willow",     "leaves_willow",  3.0f, 0, 0},
    // metal, cloth
    {"iron",       "iron",           1.5f, 0, 0},                 // lamp posts and fittings: thin, no collision
    {"gold",       "gold",           1.0f, 0, 0},
    {"banner",     "banner_red",     2.0f, 0, 0},
    // water
    {"lake",       "water",          4.0f, 0, 0},
    {"waterfall",  "waterfall",      4.0f, 0, 0},
    // light and glass
    {"glow",       "glow_fire",      1.0f, 0, 0},
    {"gaslight",   "glow_gas",       1.0f, 0, 0},
    {"path",       "glow_ember",     1.0f, 0, 0},
    {"crystal",    "glow_crystal",   1.0f, 0, 0},
    {"domerib",    "glow_dome_rib",  1.0f, 0, 0},
    {"domeweb",    "glow_dome_web",  1.0f, 0, 0},
    {"glassframe", "dome_frame",     4.0f, 0, 0},
    {"dome",       "glass_dome",    20.0f, 0, 0},
    {"shieldlight","shield_light",   2.0f, 0, 0},
    {"shielddark", "shield_dark",    2.0f, 0, 0},
    // haze
    {"mist",       "mist",           8.0f, 0, 0},
    {"cloud",      "cloud",         16.0f, 0, 0},
    {"shadowmist", "shadow_mist",    8.0f, 0, 0},
};

// Left out for now: Solis and Luna come later; the far sky is drawn by the sky shader.
const std::set<std::string> kSkip = {"solis", "solisrays", "luna", "lunadark", "lunahalo", "orbit",
                                     "planet", "moon", "atmo", "asteroid", "star", "starwarm",
                                     "galaxyA", "galaxyB", "galaxycore", "nebula", "planetring"};

// Flat or far-away parts that never need to cast shadows (keeps the lighting compile small).
const std::set<std::string> kNoShadow = {"terrain", "lane", "trail", "rock", "path", "glow", "gaslight", "crystal",
                                         "lake", "waterfall", "dome", "glassframe", "domerib", "domeweb", "cloud",
                                         "mist", "shadowmist", "shieldlight", "shielddark", "scorch", "gold", "iron"};

const QMat* find(const std::string& m) {
    for (const QMat& q : kMats) if (m == q.mat) return &q;
    return nullptr;
}

// Centres of separate blobs of geometry (one per lamp or torch).
std::vector<V3> clusters(const std::vector<V3>& pts, float cell) {
    std::map<std::tuple<int, int, int>, std::pair<V3, int>> grid;
    for (const V3& p : pts) {
        auto k = std::make_tuple((int)std::floor(p.x / cell), (int)std::floor(p.y / cell), (int)std::floor(p.z / cell));
        auto& g = grid[k];
        g.first = g.first + p;
        g.second++;
    }
    std::vector<V3> out;
    std::set<std::tuple<int, int, int>> seen;
    for (const auto& kv : grid) {
        if (seen.count(kv.first)) continue;
        std::vector<std::tuple<int, int, int>> stack{kv.first};
        seen.insert(kv.first);
        V3 sum{0, 0, 0};
        int n = 0;
        while (!stack.empty()) {
            auto k = stack.back();
            stack.pop_back();
            sum = sum + grid[k].first;
            n += grid[k].second;
            for (int dx = -1; dx <= 1; ++dx)
                for (int dy = -1; dy <= 1; ++dy)
                    for (int dz = -1; dz <= 1; ++dz) {
                        auto nk = std::make_tuple(std::get<0>(k) + dx, std::get<1>(k) + dy, std::get<2>(k) + dz);
                        if (grid.count(nk) && !seen.count(nk)) { seen.insert(nk); stack.push_back(nk); }
                    }
        }
        if (n) out.push_back(sum * (1.0f / n));
    }
    return out;
}

// One axial box brush with all six faces the same shader.
void boxBrush(std::ostream& o, V3 lo, V3 hi, const char* shader) {
    char b[512];
    auto face = [&](V3 a, V3 c, V3 d) {
        std::snprintf(b, sizeof b, "( %g %g %g ) ( %g %g %g ) ( %g %g %g ) %s 0 0 0 0.5 0.5 0 0 0\n",
                      a.x, a.y, a.z, c.x, c.y, c.z, d.x, d.y, d.z, shader);
        o << b;
    };
    o << "{\n";
    face({lo.x, 0, 0}, {lo.x, 1, 0}, {lo.x, 0, 1});
    face({hi.x, 0, 0}, {hi.x, 0, 1}, {hi.x, 1, 0});
    face({0, lo.y, 0}, {0, lo.y, 1}, {1, lo.y, 0});
    face({0, hi.y, 0}, {1, hi.y, 0}, {0, hi.y, 1});
    face({0, 0, lo.z}, {1, 0, lo.z}, {0, 1, lo.z});
    face({0, 0, hi.z}, {0, 1, hi.z}, {1, 0, hi.z});
    o << "}\n";
}


// One solid column under a ground triangle: its top is the triangle, its sides are
// vertical, its bottom well below. Neighbouring columns share exact edges, so a
// player walks across them without catching on seams (the classic Quake 3 terrain).
// Invisible (veritas/collision) and marked detail, so it never affects visibility.
void groundColumn(std::ostream& o, V3 a, V3 b, V3 c, float bottom) {
    char buf[400];
    const int kDetail = 134217728;   // CONTENTS_DETAIL
    auto plane = [&](V3 p0, V3 p1, V3 p2, V3 outward) {
        V3 n = cross(p0 - p1, p2 - p1);   // Quake's plane normal from three points
        if (dot(n, outward) < 0) std::swap(p0, p2);
        std::snprintf(buf, sizeof buf, "( %.3f %.3f %.3f ) ( %.3f %.3f %.3f ) ( %.3f %.3f %.3f ) veritas/collision 0 0 0 0.5 0.5 %d 0 0\n",
                      p0.x, p0.y, p0.z, p1.x, p1.y, p1.z, p2.x, p2.y, p2.z, kDetail);
        o << buf;
    };
    V3 up{0, 0, 1};
    V3 n = cross(b - a, c - a);
    if (n.z < 0) std::swap(b, c);   // a, b, c counter-clockwise seen from above
    V3 mid = (a + b + c) * (1.0f / 3.0f);
    o << "{\n";
    plane(a, b, c, up);                                                   // top: the ground itself
    plane(V3{0, 0, bottom}, V3{1, 0, bottom}, V3{0, 1, bottom}, V3{0, 0, -1});   // bottom
    const V3 tri[3] = {a, b, c};
    for (int i = 0; i < 3; ++i) {                                         // three vertical sides
        V3 p = tri[i], q = tri[(i + 1) % 3];
        V3 edgeMid = (p + q) * 0.5f;
        V3 out{edgeMid.x - mid.x, edgeMid.y - mid.y, 0};
        plane(p, q, p + up * 64.0f, out);
    }
    o << "}\n";
}

}  // namespace quake


// ---- light baked into the vertices by the generator (the Gothic 1 way) ----
// Night: a dim violet ambient and faint silver starlight from above. Under the tree
// crowns it is much darker (that is where Vampires hide). Gas lamps and torches add
// warm pools of light. Glowing, glass and haze materials are not lit (they glow).
struct QLight { V3 p; V3 col; float r; };

const std::set<std::string> kUnlit = {"glow", "gaslight", "path", "crystal", "domerib", "domeweb", "glassframe",
                                      "dome", "shieldlight", "shielddark", "lake", "waterfall", "mist", "cloud",
                                      "shadowmist", "gold"};

V3 nightLight(V3 p, V3 n, const std::vector<QLight>& lights, const std::map<std::pair<int, int>, std::vector<int>>& near) {
    const V3 ambient{0.16f, 0.14f, 0.22f};
    const V3 starDir = norm(V3{-0.35f, 0.85f, 0.4f});
    const V3 starCol{0.30f, 0.34f, 0.52f};
    float lam = std::max(0.0f, dot(n, starDir));
    V3 c = ambient + starCol * (0.25f + 0.75f * lam);
    // the floating island's underside and anything below the ground line sits in shadow
    bool inside = std::hypot(p.x, p.z) < R - 2.0f;
    float ground = inside ? terrainY(p.x, p.z) : -1e9f;
    if (p.y < -1.0f) c = c * 0.55f;
    // under the canopy: deep shade
    if (inside && p.y - ground < 16.0f && !gTrunks.clear(p.x, p.z, 4.4f)) c = c * 0.3f;
    // lamps and torches
    auto k = std::make_pair((int)std::floor(p.x / 10), (int)std::floor(p.z / 10));
    for (int i = -1; i <= 1; ++i)
        for (int j = -1; j <= 1; ++j) {
            auto it = near.find({k.first + i, k.second + j});
            if (it == near.end()) continue;
            for (int li : it->second) {
                const QLight& L = lights[li];
                V3 d = L.p - p;
                float dist = len(d);
                if (dist >= L.r) continue;
                float f = 1.0f - dist / L.r;
                float facing = dist > 1e-3f ? std::max(0.2f, dot(n, d * (1.0f / dist))) : 1.0f;
                c = c + L.col * (f * f * facing);
            }
        }
    // FTEQW doubles vertex light ("overbright"), so store half: 0.5 here shows as full texture brightness.
    c = c * 0.5f;
    return V3{std::min(1.0f, c.x), std::min(1.0f, c.y), std::min(1.0f, c.z)};
}

bool Mesh::saveQuake(const std::string& dir) const {
    using namespace quake;
    const std::string mdir = dir + "/models/veritas", mapdir = dir + "/maps";
    if (std::system(("mkdir -p '" + mdir + "' '" + mapdir + "'").c_str()) != 0) return false;

    auto points = [&](const std::string& mat) {
        std::vector<V3> pts;
        auto it = faces_.find(mat);
        if (it != faces_.end())
            for (const auto& f : it->second) for (int i : f) pts.push_back(v_[i - 1]);
        return pts;
    };
    // Gas lamps, and torches and braziers near the ground (lit windows higher up only glow).
    std::vector<QLight> lights;
    for (V3 c : clusters(points("gaslight"), 1.5f)) lights.push_back({c, V3{1.0f, 0.72f, 0.42f} * 1.3f, 13.0f});
    for (V3 c : clusters(points("glow"), 1.0f))
        if (c.y - terrainY(c.x, c.z) <= 4.5f) lights.push_back({c, V3{1.0f, 0.55f, 0.22f} * 1.1f, 8.0f});
    std::map<std::pair<int, int>, std::vector<int>> near;
    for (size_t li = 0; li < lights.size(); ++li)
        near[{(int)std::floor(lights[li].p.x / 10), (int)std::floor(lights[li].p.z / 10)}].push_back((int)li);

    V3 lo{1e9f, 1e9f, 1e9f}, hi{-1e9f, -1e9f, -1e9f};
    std::vector<std::string> parts;
    std::set<std::string> unknown;
    char buf[200];

    for (const auto& kv : faces_) {
        const std::string& mat = kv.first;
        if (kSkip.count(mat) || kv.second.empty()) continue;
        const QMat* q = find(mat);
        if (!q) unknown.insert(mat);
        const std::string shader = std::string("textures/veritas/") + (q ? q->shader : mat.c_str());
        const float tile = (q ? q->tile : 4.0f) * kUnits;

        std::ofstream mtl(mdir + "/" + mat + ".mtl");
        mtl << "newmtl " << shader << "\nKd 1 1 1\n";
        std::ofstream obj(mdir + "/" + mat + ".obj");
        obj << "# The Lux Arena - " << mat << " (" << shader << "), Quake units\nmtllib " << mat << ".mtl\n";

        std::map<int, int> vid;   // our vertex -> obj vertex
        std::map<int, V3> vnorm;  // area-weighted vertex normals for the light
        const bool lit = !kUnlit.count(mat);
        if (lit)
            for (const auto& f : kv.second) {
                V3 n = normal(f);
                for (int i : f) vnorm[i] = vnorm[i] + n;
            }
        int nv = 0, nt = 0;
        for (const auto& f : kv.second)
            for (int i : f)
                if (!vid.count(i)) {
                    V3 p = toQ(v_[i - 1]), w = toModel(v_[i - 1]);
                    V3 c{1, 1, 1};
                    if (lit) c = nightLight(v_[i - 1], norm(vnorm[i]), lights, near);
                    std::snprintf(buf, sizeof buf, "v %.2f %.2f %.2f %.3f %.3f %.3f\n", w.x, w.y, w.z, c.x, c.y, c.z);
                    obj << buf;
                    vid[i] = ++nv;
                    lo = {std::min(lo.x, p.x), std::min(lo.y, p.y), std::min(lo.z, p.z)};
                    hi = {std::max(hi.x, p.x), std::max(hi.y, p.y), std::max(hi.z, p.z)};
                }
        obj << "usemtl " << shader << '\n';
        // Box projection: each face takes its texture from the axis it faces most.
        std::string faces;
        for (const auto& f : kv.second) {
            V3 n = normal(f);
            V3 qn{n.x, -n.z, n.y};
            float ax = std::fabs(qn.x), ay = std::fabs(qn.y), az = std::fabs(qn.z);
            std::string line = "f";
            for (int i : f) {
                V3 p = toQ(v_[i - 1]);
                float u, v;
                if (az >= ax && az >= ay) { u = p.x; v = -p.y; }
                else if (ax >= ay)        { u = p.y; v = -p.z; }
                else                      { u = p.x; v = -p.z; }
                std::snprintf(buf, sizeof buf, "vt %.4f %.4f\n", u / tile, v / tile);
                obj << buf;
                line += ' ' + std::to_string(vid[i]) + '/' + std::to_string(++nt);
            }
            faces += line + '\n';
        }
        obj << faces;
        parts.push_back(mat);
    }

    // ---- the .map ----
    std::ofstream map(mapdir + "/luxarena.map");
    if (!map) return false;
    map << "// The Lux Arena - generated by lux_arena.cpp --quake (compile with q3map2)\n";
    map << "{\n\"classname\" \"worldspawn\"\n\"message\" \"The Lux Arena\"\n"
           "\"_ambient\" \"14\"\n\"_color\" \"0.62 0.62 0.8\"\n\"gridsize\" \"512 512 1024\"\n"
           "\"_blocksize\" \"0\"\n\"_keepLights\" \"1\"\n";
    // A hollow box of sky around everything (seals the map; the stars are drawn on it).
    // It reaches 256 m (8192 units) beyond the arena on every side: room in space for The
    // Darkness to fly around the dome (veritas/qcsrc/darkness.qc).
    const float pad = 8192, t = 64;
    V3 a{lo.x - pad, lo.y - pad, lo.z - pad}, b{hi.x + pad, hi.y + pad, hi.z + pad};
    const char* sky = "veritas/sky_stars";
    boxBrush(map, {a.x - t, a.y - t, a.z - t}, {a.x, b.y + t, b.z + t}, sky);
    boxBrush(map, {b.x, a.y - t, a.z - t}, {b.x + t, b.y + t, b.z + t}, sky);
    boxBrush(map, {a.x, a.y - t, a.z - t}, {b.x, a.y, b.z + t}, sky);
    boxBrush(map, {a.x, b.y, a.z - t}, {b.x, b.y + t, b.z + t}, sky);
    boxBrush(map, {a.x, a.y, a.z - t}, {b.x, b.y, a.z}, sky);
    boxBrush(map, {a.x, a.y, b.z}, {b.x, b.y, b.z + t}, sky);
    // the walkable ground, lanes (including their decks over moats and rivers) and trails:
    // one solid column per triangle. Lanes sit 0.25 m above the ground, an easy step.
    int columns = 0;
    for (const char* walk : {"terrain", "lane", "trail"}) {
        auto it = faces_.find(walk);
        if (it == faces_.end()) continue;
        for (const auto& f : it->second)
            for (size_t k = 1; k + 1 < f.size(); ++k) {
                V3 p0 = toQ(v_[f[0] - 1]), p1 = toQ(v_[f[k] - 1]), p2 = toQ(v_[f[k + 1] - 1]);
                V3 n = cross(p1 - p0, p2 - p0);
                if (len(n) < 1.0f) continue;                      // skip slivers
                if (std::fabs(n.z) < 0.3f * len(n)) continue;     // only floor-like faces (not kerb sides)
                float bottom = std::min({p0.z, p1.z, p2.z}) - 96.0f;
                groundColumn(map, p0, p1, p2, bottom);
                ++columns;
            }
    }
    map << "}\n";
    std::printf("Ground collision: %d column brushes\n", columns);

    for (const std::string& mat : parts) {
        const QMat* q = find(mat);
        map << "{\n\"classname\" \"misc_model\"\n\"model\" \"models/veritas/" << mat << ".obj\"\n"
            << "\"origin\" \"0 0 0\"\n\"spawnflags\" \"" << (q ? (kUseLightmaps ? q->flags : q->flags & ~kLightmapped) : 0) << "\"\n";
        if (kUseLightmaps && q && (q->flags & kLightmapped)) map << "\"_lightmapscale\" \"" << q->lmscale << "\"\n";
        if (kNoShadow.count(mat)) map << "\"_castShadows\" \"0\"\n";
        map << "}\n";
    }

    // Lights: every gas lamp, and every torch and brazier near the ground.
    int lamps = 0, torches = 0;
    for (V3 c : clusters(points("gaslight"), 1.5f)) {
        V3 p = toQ(c);
        std::snprintf(buf, sizeof buf, "{\n\"classname\" \"light\"\n\"origin\" \"%.0f %.0f %.0f\"\n\"light\" \"420\"\n\"_color\" \"1 0.72 0.42\"\n}\n", p.x, p.y, p.z);
        map << buf;
        ++lamps;
    }
    for (V3 c : clusters(points("glow"), 1.0f)) {
        // Torches and braziers near the ground light their surroundings; lit windows higher
        // up on the castles and the floating lanterns glow on their own without a baked light.
        if (c.y - terrainY(c.x, c.z) > 4.5f) continue;
        V3 p = toQ(c);
        std::snprintf(buf, sizeof buf, "{\n\"classname\" \"light\"\n\"origin\" \"%.0f %.0f %.0f\"\n\"light\" \"160\"\n\"_color\" \"1 0.55 0.22\"\n}\n", p.x, p.y, p.z);
        map << buf;
        ++torches;
    }

    // Two teams of five spawn points on the platforms in the base wards, facing the centre.
    for (int team = 0; team < 2; ++team) {
        float sx = team == 0 ? -kLaneR : kLaneR;
        for (int k = 0; k < 5; ++k) {
            float a = 2 * PI * k / 5;
            V3 p = toQ(V3{sx + 4.0f * std::cos(a), 5.25f, 4.0f * std::sin(a)});
            std::snprintf(buf, sizeof buf, "{\n\"classname\" \"info_player_deathmatch\"\n\"origin\" \"%.0f %.0f %.0f\"\n\"angle\" \"%d\"\n\"team\" \"%d\"\n}\n",
                          p.x, p.y, p.z + 32, team == 0 ? 0 : 180, team + 1);
            map << buf;
        }
    }
    V3 s = toQ(V3{-kLaneR, 5.25f, 0});
    std::snprintf(buf, sizeof buf, "{\n\"classname\" \"info_player_start\"\n\"origin\" \"%.0f %.0f %.0f\"\n\"angle\" \"0\"\n}\n", s.x, s.y, s.z + 32);
    map << buf;

    std::printf("Quake export: %zu models, %d gas lamps, %d torches/windows, bounds %.0f..%.0f x %.0f..%.0f x %.0f..%.0f units\n",
                parts.size(), lamps, torches, lo.x, hi.x, lo.y, hi.y, lo.z, hi.z);
    for (const std::string& u : unknown) std::printf("  note: no texture mapping for material '%s' (uses textures/veritas/%s)\n", u.c_str(), u.c_str());
    return true;
}
