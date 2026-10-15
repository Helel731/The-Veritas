// lux_arena.cpp  -  The Lux Arena  (v9 - FTEQW edition: --quake exports the map for the engine)
// Procedurally builds The Lux Arena, the battleground of The Veritas: a floating
// gothic world under a dome of glass, laid out as a 5v5 third-person MOBA map,
// and writes it as Wavefront OBJ + MTL (opens directly in Blender).
//
// Build:  g++ -O2 -std=c++17 lux_arena.cpp -o lux_arena
// Run:    ./lux_arena [options] [output_basename]   -> lux_arena.obj / .mtl
//   --seed N         different random forests, rocks, clouds, galaxies (default 1337)
//   --detail low|medium|high   mesh resolution and object counts (default medium)
//   --quake <gamedir>          write the map for FTEQW/q3map2 instead of OBJ (see quake_export.inc)
// Then in Blender run  setup_blender.py  (Scripting tab) for glass, glow,
// masonry, the shield pulse, lights and camera.
//
// Units are metres, Y is up. The island is 520 m across (radius R = 260).
//
// Map layout
//   Bases      two tall, battle-worn stone castles from different ages of
//              fortification (broken battlements, breaches, rubble, scorch
//              marks), each ringed by a moat, with the spawn platform inside:
//                west - a concentric castle (after Beaumaris, Wales, 1295):
//                       two rings of curtain walls, round towers, twin-towered
//                       gatehouses where the lanes enter
//                east - a bastion fort (after the Castillo de San Marcos,
//                       Florida, 1672-95): a square of thick low walls with
//                       arrowhead bastions, sentry turrets and a bell tower
//   Lanes      three 12 m lanes: the mid lane straight through the central
//              plaza; the north and south lanes on a ring 187 m out. Stone
//              decks carry them over rivers and moats
//   Jungle     a dense forest of five kinds of tree - pines (22-34 m),
//              cypresses, flat-tiered cedars, crimson-leaved oaks and willows
//              by the water - whose crowns start 5-7 m up and whose trunks
//              stand apart, so every Pugil can walk anywhere beneath the
//              canopy, and every part of it is in shadow - a cloak for
//              Vampires. 5 m trails link lanes, plaza, castles and villages,
//              with flanking paths; Victorian gas lamps light some of them
//   Rivers     four wadeable rivers: two from the north lake, two from springs
//              by the south castle, crossing the jungle (stepping-stone fords
//              where trails cross) and leaving through culverts in the rim
//   Castles    seven more from other ages, mirrored west/east:
//                Roman castrum (2nd c.)          north jungle pair
//                Japanese castle (17th c.)       south jungle pair
//                Norman motte and keep (11th c.) north outer pair
//                Kremlin-style fort (15th c.)    south outer pair
//                High Gothic castle (14th c.)    contested, south of the plaza
//   Villages   stone cottages and longhouses beside every castle - the old
//              quarters where the Vampires once kept their human herds
//   Groves     12 shadow groves: the darkest stands of forest
//   Centre     the Dark Obelisk (after the reference picture: a sheer black
//              shaft on a heap of broken stone) rising almost to the glass,
//              the Key of Veritas floating above it in its shield
//
//   Rim        a stone curtain wall: crenellated parapets, buttresses,
//              twenty round watchtowers, torches along the inner face and
//              arched culverts where the rivers leave the arena
//   Sky        Solis (gold) and Luna (silver-blue) circling the glass dome
//              on a shared orbit; the Blender script animates them
//
// Also: the underside with its spires, the glass dome, and the sky with
// planets, galaxies and stars.
// Game rules that are not geometry (the 18 m zap range, the Solis/Luna phases,
// the Vampires' cloak) live in the design document.

#include <algorithm>
#include <cstdint>
#include <cstring>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <functional>
#include <map>
#include <random>
#include <set>
#include <string>
#include <utility>
#include <vector>
#include <cstdlib>
#include <tuple>

namespace {

constexpr float PI = 3.14159265358979f;
constexpr float R = 260.0f;        // radius of the floating island (m)
constexpr float kL = R / 200.0f;   // layout scale against the hand-designed 400 m plan
constexpr float S = R / 100.0f;    // scale relative to the first, 200 m versions

// ---------------------------------------------------------------- math ----
struct V3 { float x, y, z; };
V3 operator+(V3 a, V3 b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
V3 operator-(V3 a, V3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
V3 operator*(V3 a, float s) { return {a.x * s, a.y * s, a.z * s}; }
float dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
V3 cross(V3 a, V3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
float len(V3 a) { return std::sqrt(dot(a, a)); }
V3 norm(V3 a) { float l = len(a); return l > 1e-6f ? a * (1.0f / l) : V3{0, 0, 0}; }
float mix(float a, float b, float t) { return a + (b - a) * t; }
float smooth(float e0, float e1, float x) {  // works for e0 > e1 too
    float t = std::min(1.0f, std::max(0.0f, (x - e0) / (e1 - e0)));
    return t * t * (3 - 2 * t);
}

float gDetail = 1.0f;          // 0.6 low, 1.0 medium, 1.6 high
unsigned gSeed = 1337;
float gForest = 1.0f;          // forest density (the Quake edition thins it for the old renderer)
std::string gStoneAlias;       // while set, "stone" means this stone (rim, houses, plaza...)
int D(float n) { return std::max(3, (int)std::lround(n * gDetail)); }  // scale a count by detail

struct Rand {
    std::mt19937 g{gSeed};
    float operator()(float a, float b) { return std::uniform_real_distribution<float>(a, b)(g); }
};
Rand* gR = nullptr;     // the scene's random stream (set in main), used for battle damage
bool gWorn = false;     // true while building the battle-worn base castles

// --------------------------------------------------------------- sites ----
struct Site { float x, z, size; };   // a point with a size (or, for houses, a yaw)
enum CastleType { CONCENTRIC, BASTION, GOTHIC, CASTRUM, JAPANESE, NORMAN, KREMLIN };
struct Castle { float x, z, r; CastleType type; };   // r = footprint radius
constexpr float kLaneR = 0.72f * R;   // ring-lane radius = each base's distance from the centre
constexpr float kLaneW = 12.0f;       // lane width
constexpr float kTrailW = 5.0f;       // jungle trail width
constexpr float kRiverW = 6.0f;       // river and moat width
constexpr float kPlazaR = 24.0f;      // central plaza radius
constexpr float kSpawnR = 10.0f;      // spawn platform inside each base castle
constexpr float kBaseZone = 50.0f;    // base castle + moat
constexpr float kMoatR = 47.0f;
constexpr float kLakeX = 0, kLakeZ = -0.45f * R, kLakeR = 18;     // the contested north lake
constexpr float kSouthCastleZ = 0.45f * R;                        // the contested south castle
constexpr float kDomeY0 = 6, kDomeH = 150, kDomeTop = kDomeY0 + kDomeH, kDomeR = R + 4;
constexpr float kObTop = kDomeTop - 18;   // the obelisk's tip, just under the glass
constexpr float kKeyY = kObTop + 2;       // bottom of the floating Key
constexpr int kRimN = 320;                // rim wall segments
std::vector<Castle> gCastles;
std::vector<Site> gHouses;     // size = facing angle
std::vector<Site> gGroves;     // size = radius
std::vector<std::vector<V3>> gLanes, gTrails;   // centre lines on the ground plane
std::vector<std::vector<V3>> gStreams, gMoats;  // centre lines, y = water level

// ---------------------------------------------------------------- noise ----
float hash2(int x, int z) {
    uint32_t h = (uint32_t)x * 374761393u + (uint32_t)z * 668265263u + gSeed * 2246822519u;
    h = (h ^ (h >> 13)) * 1274126177u;
    return (h ^ (h >> 16)) / 4294967295.0f;
}
float vnoise(float x, float z) {  // smooth value noise in [0,1]
    int xi = (int)std::floor(x), zi = (int)std::floor(z);
    float fx = x - xi, fz = z - zi;
    fx = fx * fx * (3 - 2 * fx); fz = fz * fz * (3 - 2 * fz);
    float a = hash2(xi, zi), b = hash2(xi + 1, zi), c = hash2(xi, zi + 1), d = hash2(xi + 1, zi + 1);
    return mix(mix(a, b, fx), mix(c, d, fx), fz);
}
float fbm(float x, float z, int oct) {  // fractal noise in about [-1,1]
    float s = 0, amp = 0.5f, f = 1;
    for (int i = 0; i < oct; ++i) { s += amp * (vnoise(x * f, z * f) * 2 - 1); f *= 2.03f; amp *= 0.5f; }
    return s * 2;
}
// --------------------------------------------------------------- layout ----
V3 polar(float r, float deg, float y = 0) { float a = deg * PI / 180; return {r * std::cos(a), y, r * std::sin(a)}; }

// Smooth curve through control points (Catmull-Rom), sampled about every 2 m.
std::vector<V3> curve(const std::vector<V3>& c) {
    std::vector<V3> out;
    for (size_t i = 0; i + 1 < c.size(); ++i) {
        V3 p0 = c[i ? i - 1 : 0], p1 = c[i], p2 = c[i + 1], p3 = c[std::min(c.size() - 1, i + 2)];
        int n = std::max(2, (int)(std::hypot(p2.x - p1.x, p2.z - p1.z) / 2.0f));
        for (int k = 0; k < n; ++k) {
            float t = (float)k / n, t2 = t * t, t3 = t2 * t;
            out.push_back((p1 * 2 + (p2 - p0) * t + (p0 * 2 - p1 * 5 + p2 * 4 - p3) * t2 +
                           (p1 * 3 - p0 - p2 * 3 + p3) * t3) * 0.5f);
        }
    }
    out.push_back(c.back());
    return out;
}

// Lanes, trails, rivers, castles and groves. One quadrant (south-east, x > 0,
// z > 0) is designed by hand and mirrored into the other three, so the west and
// east teams get identical ground; north and south differ only in which castles
// stand there and where the rivers rise.
void planLayout() {
    // Lanes: the mid lane from each spawn platform to the plaza, and the ring through both bases.
    gLanes.push_back(curve({{-kLaneR + kSpawnR - 1, 0, 0}, {-kPlazaR + 1, 0, 0}}));
    gLanes.push_back(curve({{kPlazaR - 1, 0, 0}, {kLaneR - kSpawnR + 1, 0, 0}}));
    std::vector<V3> ring;
    for (int i = 0; i <= 288; ++i) ring.push_back(polar(kLaneR, i * 1.25f));
    gLanes.push_back(ring);

    // The south-east quadrant, designed at 400 m and scaled out by kL; points tied to
    // a castle (gates, the path through it) stay at fixed distances from its walls.
    auto P = [](float r, float deg, float y = 0) { return polar(r * kL, deg, y); };
    const V3 hub = P(78, 40);                             // inner jungle crossroads
    const V3 jungle = P(112, 32), outer = P(174, 42);
    const V3 jf = norm(V3{-jungle.x, 0, -jungle.z}), js{-jf.z, 0, jf.x};   // toward plaza, sideways
    const V3 of = norm(V3{-outer.x, 0, -outer.z});
    const std::vector<std::vector<V3>> quad = {
        {P(25, 45), P(50, 44), hub},                                                // plaza stairs -> hub
        {P(92, 0), P(86, 18), hub, P(108, 56), polar(kLaneR, 64)},                  // mid lane -> hub -> ring lane
        {hub, P(72, 62), P(62, 80), V3{0, 0, 62 * kL}},                             // hub -> axis trail
        {polar(kLaneR, 16), P(122, 18), P(104, 16), P(86, 18)},                     // ring lane -> mid-lane trail
        {hub, jungle + jf * 22.0f, jungle + jf * 15.0f},                            // hub -> jungle castle front gate
        {polar(kLaneR, 28), P(160, 30), outer + of * 4.0f, P(166, 54), polar(kLaneR, 58)},  // outer loop through a castle
        {P(48, 44), P(46, 24), P(55, 8), P(64, 0)},                                 // stealth flank onto the mid lane
        {P(108, 56), jungle - js * 20.0f, jungle - js * 11.0f},                     // jungle castle side gate
    };
    const float groves[3][3] = {{60, 24, 8}, {118, 76, 7}, {186, 30, 6}};
    const int mir[4][2] = {{1, 1}, {-1, 1}, {1, -1}, {-1, -1}};
    for (const auto& q : mir) {
        auto M = [&](V3 v) { return V3{v.x * q[0], v.y, v.z * q[1]}; };
        for (const auto& t : quad) {
            std::vector<V3> pts;
            for (V3 v : t) pts.push_back(M(v));
            gTrails.push_back(curve(pts));
        }
        bool south = q[1] > 0;
        V3 j = M(jungle), o = M(outer);
        gCastles.push_back({j.x, j.z, 21, south ? JAPANESE : CASTRUM});
        gCastles.push_back({o.x, o.z, 18, south ? KREMLIN : NORMAN});
        for (const auto& g : groves) { V3 w = M(P(g[0], g[1])); gGroves.push_back({w.x, w.z, g[2] * 1.15f}); }
    }
    // Rivers (y = water level, falling toward the rim): two from springs beside the
    // south castle, two from the north lake.
    const V3 lake{kLakeX, 0, kLakeZ}, n1 = P(104, -64, 2.5f);
    const V3 shore = lake + norm(V3{n1.x - lake.x, 0, n1.z - lake.z}) * (kLakeR + 1.0f);
    const std::vector<V3> south = {P(88, 74, 3.4f), P(104, 64, 3.1f), P(122, 60, 2.8f),
                                   polar(kLaneR, 55, 2.5f), P(168, 50, 2.2f), polar(R - 6, 50, 2.0f)};
    const std::vector<V3> north = {V3{shore.x, 2.6f, shore.z}, n1, P(122, -60, 2.4f),
                                   polar(kLaneR, -55, 2.2f), P(168, -50, 2.0f), polar(R - 6, -50, 1.9f)};
    for (float sx : {1.0f, -1.0f}) {
        for (const auto* r : {&south, &north}) {
            std::vector<V3> pts;
            for (V3 v : *r) pts.push_back({v.x * sx, v.y, v.z});
            gStreams.push_back(curve(pts));
        }
    }
    // Moats around both bases.
    for (float sx : {-1.0f, 1.0f}) {
        std::vector<V3> moat;
        for (int i = 0; i <= 120; ++i) moat.push_back(V3{sx * kLaneR, 2.4f, 0} + polar(kMoatR, i * 3.0f));
        gMoats.push_back(moat);
    }
    // Axis trails: plaza -> lake bridge -> north lane, and plaza -> south castle gate.
    gTrails.push_back(curve({{0, 0, -kPlazaR - 1}, {0, 0, -62 * kL}, {0, 0, kLakeZ + kLakeR + 8.0f}}));
    gTrails.push_back(curve({{0, 0, kLakeZ - kLakeR - 8.0f}, {0, 0, -kLaneR}}));
    gTrails.push_back(curve({{0, 0, kPlazaR + 1}, {0, 0, 62 * kL}, {0, 0, kSouthCastleZ - 15.0f}}));
    // The base castles and the contested south castle.
    gCastles.push_back({-kLaneR, 0, 44, CONCENTRIC});
    gCastles.push_back({kLaneR, 0, 44, BASTION});
    gCastles.push_back({0, kSouthCastleZ, 16, GOTHIC});
}

// Distances to the nearest lane / trail / river centre line (and that river's
// water level), precomputed on a 1 m grid so terrain and scenery query it cheaply.
float segT(float x, float z, V3 a, V3 b, float& t) {
    float ax = b.x - a.x, az = b.z - a.z, l2 = ax * ax + az * az;
    t = l2 > 0 ? std::clamp(((x - a.x) * ax + (z - a.z) * az) / l2, 0.0f, 1.0f) : 0.0f;
    return std::hypot(x - a.x - ax * t, z - a.z - az * t);
}
float lineDist(const std::vector<std::vector<V3>>& lines, float x, float z, float* level = nullptr) {
    float d = 1e9f, t;
    for (const auto& L : lines)
        for (size_t i = 0; i + 1 < L.size(); ++i) {
            float e = segT(x, z, L[i], L[i + 1], t);
            if (e < d) { d = e; if (level) *level = mix(L[i].y, L[i + 1].y, t); }
        }
    return d;
}
constexpr int kFieldN = 2 * (int)R + 1;  // samples per side, 1 m apart over [-R, R]
std::vector<float> gLaneField, gTrailField, gRiverField, gLevelField;
void buildField() {
    std::vector<std::vector<V3>> water = gStreams;
    water.insert(water.end(), gMoats.begin(), gMoats.end());
    for (auto* f : {&gLaneField, &gTrailField, &gRiverField, &gLevelField}) f->resize(kFieldN * kFieldN);
    for (int j = 0; j < kFieldN; ++j)
        for (int i = 0; i < kFieldN; ++i) {
            float x = i - R, z = j - R, lvl = 2.4f;
            int k = j * kFieldN + i;
            gLaneField[k] = lineDist(gLanes, x, z);
            gTrailField[k] = lineDist(gTrails, x, z);
            gRiverField[k] = lineDist(water, x, z, &lvl);
            gLevelField[k] = lvl;
        }
}
float sampleField(const std::vector<float>& f, float x, float z) {
    float fx = std::clamp(x + R, 0.0f, kFieldN - 1.001f), fz = std::clamp(z + R, 0.0f, kFieldN - 1.001f);
    int i = (int)fx, j = (int)fz;
    float u = fx - i, v = fz - j;
    const float* r0 = &f[j * kFieldN + i];
    const float* r1 = r0 + kFieldN;
    return mix(mix(r0[0], r0[1], u), mix(r1[0], r1[1], u), v);
}
float laneDist(float x, float z) { return sampleField(gLaneField, x, z); }
float trailDist(float x, float z) { return sampleField(gTrailField, x, z); }
float riverDist(float x, float z) { return sampleField(gRiverField, x, z); }
float riverLevel(float x, float z) { return sampleField(gLevelField, x, z); }
float baseDist(float x, float z) { return std::min(std::hypot(x - kLaneR, z), std::hypot(x + kLaneR, z)); }
float pathClear(float x, float z) { return std::min(laneDist(x, z) - kLaneW / 2, trailDist(x, z) - kTrailW / 2); }

// Gentle, walkable ground everywhere: no cliffs or ridges in the jungle.
// `carve` = false gives the ground as if no river ran there (lane decks use it).
float terrainY(float x, float z, bool carve = true) {
    float r = std::sqrt(x * x + z * z);
    float h = 5.0f + 2.2f * fbm(x * 0.035f, z * 0.035f, 4) + 1.4f * fbm(x * 0.011f + 5, z * 0.011f - 2, 3);
    float laneH = 4.5f + 0.6f * fbm(x * 0.015f + 3, z * 0.015f, 3);
    h = mix(h, laneH, smooth(kLaneW / 2 + 18, kLaneW / 2 + 1, laneDist(x, z)));   // wide, gentle lane shoulders
    h = mix(h, 3.0f, smooth(R - 10, R, r));                            // settle to rim height
    h = mix(h, 4.0f, smooth(kPlazaR + 4, kPlazaR - 4, r));             // central plaza
    h = mix(h, 4.5f, smooth(kBaseZone + 8, kBaseZone - 2, baseDist(x, z)));  // base castles
    float dl = std::hypot(x - kLakeX, z - kLakeZ);
    h = mix(h, 2.0f, smooth(kLakeR + 16, kLakeR, dl));                 // lake basin, gently shelving
    for (const Castle& c : gCastles)
        if (c.type != CONCENTRIC && c.type != BASTION)
            h = mix(h, 5.0f, smooth(c.r + 8, c.r + 1, std::hypot(x - c.x, z - c.z)));
    if (carve) {  // rivers and moats: sloping banks, then a wadeable channel 0.9 m deep
        float d = riverDist(x, z), wl = riverLevel(x, z), hw = kRiverW / 2;
        h = mix(h, std::min(h, wl + 0.6f), smooth(hw + 20, hw + 1.5f, d));
        h = mix(h, wl - 0.9f, smooth(hw + 1.5f, hw - 2.5f, d));
    }
    return h;
}

bool inLake(float x, float z, float margin = 0) {
    return std::hypot(x - kLakeX, z - kLakeZ) < kLakeR + margin;
}

// Keep scenery off lanes, trails, water, the plaza, bases, castles and houses.
// `pad` widens the clearance kept around lanes and trails.
bool blocked(float x, float z, float pad = 0) {
    float r = std::hypot(x, z);
    if (r < kPlazaR + 3 || r > R - 3) return true;
    if (inLake(x, z, 2)) return true;
    if (baseDist(x, z) < kBaseZone + 1) return true;
    if (laneDist(x, z) < kLaneW / 2 + 2.5f + pad) return true;
    if (trailDist(x, z) < kTrailW / 2 + 1.2f + pad) return true;
    if (riverDist(x, z) < kRiverW / 2 + 1.5f) return true;
    for (const Castle& c : gCastles)
        if (std::hypot(x - c.x, z - c.z) < c.r + 2) return true;
    for (const Site& h : gHouses)
        if (std::hypot(x - h.x, z - h.z) < 4.5f) return true;
    return false;
}

float groveAt(float x, float z) {  // 1 inside a shadow grove, fading to 0 just past its edge
    float g = 0;
    for (const Site& s : gGroves) g = std::max(g, smooth(s.size + 3, s.size - 2, std::hypot(x - s.x, z - s.z)));
    return g;
}

// ---------------------------------------------------------------- mesh ----
class Mesh {
public:
    void use(const std::string& m) { mat_ = (m == "stone" && !gStoneAlias.empty()) ? gStoneAlias : m; }
    int vert(V3 p) { v_.push_back(p); c_.push_back({-1, -1, -1}); return (int)v_.size(); }  // 1-based
    int mark() const { return (int)v_.size(); }
    // Assign vertex colours to vertices created since `from` (exported as OBJ "v x y z r g b").
    void colorSince(int from, const std::function<V3(V3)>& fn) {
        for (size_t i = from; i < v_.size(); ++i) c_[i] = fn(v_[i]);
    }
    // Move vertices created since `from` (used to scale the distant sky with the arena).
    void transformSince(int from, const std::function<V3(V3)>& fn) {
        for (size_t i = from; i < v_.size(); ++i) v_[i] = fn(v_[i]);
    }

    // Polygon whose normal points away from `inside` (convex shapes).
    void faceAway(std::vector<int> f, V3 inside) {
        if (dot(normal(f), centroid(f) - inside) < 0) std::reverse(f.begin(), f.end());
        faces_[mat_].push_back(f);
    }
    void faceUp(std::vector<int> f) {
        if (normal(f).y < 0) std::reverse(f.begin(), f.end());
        faces_[mat_].push_back(f);
    }
    void faceDown(std::vector<int> f) {
        if (normal(f).y > 0) std::reverse(f.begin(), f.end());
        faces_[mat_].push_back(f);
    }
    void rawQuad(V3 a, V3 b, V3 c, V3 d) {
        faces_[mat_].push_back({vert(a), vert(b), vert(c), vert(d)});
    }

    // Cylinder / cone / frustum standing on `b`. Radius 0 gives a sharp point.
    void frustum(V3 b, float r0, float r1, float h, int seg, float rot = 0, bool bottomCap = true) {
        V3 mid{b.x, b.y + h * 0.5f, b.z};
        std::vector<int> lo, hi;
        auto ring = [&](float r, float y, std::vector<int>& out) {
            if (r <= 0) { out.push_back(vert({b.x, y, b.z})); return; }
            for (int i = 0; i < seg; ++i) {
                float a = rot + 2 * PI * i / seg;
                out.push_back(vert({b.x + r * std::cos(a), y, b.z + r * std::sin(a)}));
            }
        };
        ring(r0, b.y, lo);
        ring(r1, b.y + h, hi);
        for (int i = 0; i < seg; ++i) {
            int j = (i + 1) % seg;
            if (r0 > 0 && r1 > 0) faceAway({lo[i], lo[j], hi[j], hi[i]}, mid);
            else if (r0 <= 0)     faceAway({lo[0], hi[j], hi[i]}, mid);
            else                  faceAway({lo[i], lo[j], hi[0]}, mid);
        }
        if (r0 > 0 && bottomCap) faceAway(lo, mid);
        if (r1 > 0) faceAway(hi, mid);
    }

    // Cylinder / cone between two arbitrary points (pipes, struts, nacelles).
    void tube(V3 a, V3 b, float r0, float r1, int seg, bool caps = true) {
        V3 ax = b - a;
        float L = len(ax);
        if (L < 1e-4f) return;
        ax = ax * (1.0f / L);
        V3 up = std::fabs(ax.y) > 0.9f ? V3{1, 0, 0} : V3{0, 1, 0};
        V3 u = norm(cross(ax, up)), w = cross(ax, u), mid = (a + b) * 0.5f;
        std::vector<int> lo, hi;
        for (int k = 0; k < seg; ++k) {
            float t = 2 * PI * k / seg;
            V3 d = u * std::cos(t) + w * std::sin(t);
            lo.push_back(vert(a + d * r0));
            if (r1 > 0) hi.push_back(vert(b + d * r1));
        }
        if (r1 <= 0) hi.push_back(vert(b));
        for (int k = 0; k < seg; ++k) {
            int j = (k + 1) % seg;
            if (r1 > 0) faceAway({lo[k], lo[j], hi[j], hi[k]}, mid);
            else        faceAway({lo[k], lo[j], hi[0]}, mid);
        }
        if (caps) { faceAway(lo, mid); if (r1 > 0) faceAway(hi, mid); }
    }

    // Ring (torus) around axis n, centred at c.
    void ring(V3 c, V3 n, float Rm, float rm, int ms = 32, int ns = 6) {
        n = norm(n);
        V3 up = std::fabs(n.y) > 0.9f ? V3{1, 0, 0} : V3{0, 1, 0};
        V3 u = norm(cross(n, up)), w = cross(n, u);
        std::vector<std::vector<int>> g(ms, std::vector<int>(ns));
        std::vector<V3> centers(ms);
        for (int i = 0; i < ms; ++i) {
            float a = 2 * PI * i / ms;
            V3 rd = u * std::cos(a) + w * std::sin(a);
            centers[i] = c + rd * Rm;
            for (int j = 0; j < ns; ++j) {
                float b = 2 * PI * j / ns;
                g[i][j] = vert(centers[i] + rd * (rm * std::cos(b)) + n * (rm * std::sin(b)));
            }
        }
        for (int i = 0; i < ms; ++i)
            for (int j = 0; j < ns; ++j) {
                int i2 = (i + 1) % ms, j2 = (j + 1) % ns;
                faceAway({g[i][j], g[i2][j], g[i2][j2], g[i][j2]}, centers[i]);
            }
    }

    // Box centred at c, rotated by `yaw` around Y. Local X = (cos yaw, 0, -sin yaw),
    // local Z = (sin yaw, 0, cos yaw).
    void box(V3 c, V3 s, float yaw = 0) {
        float cy = std::cos(yaw), sy = std::sin(yaw);
        int id[8];
        for (int i = 0; i < 8; ++i) {
            float lx = (i & 1 ? 0.5f : -0.5f) * s.x;
            float ly = (i & 2 ? 0.5f : -0.5f) * s.y;
            float lz = (i & 4 ? 0.5f : -0.5f) * s.z;
            id[i] = vert({c.x + lx * cy + lz * sy, c.y + ly, c.z - lx * sy + lz * cy});
        }
        boxFaces(id, c);
    }

    // Slanted bar from a to b (flying buttresses, arch ribs, parapets, rays).
    void beam(V3 a, V3 b, float w, float h) {
        V3 d = b - a;
        float L = len(d);
        if (L < 1e-4f) return;
        V3 ex = d * (1.0f / L);
        V3 up = std::fabs(ex.y) > 0.99f ? V3{1, 0, 0} : V3{0, 1, 0};
        V3 ez = norm(cross(ex, up)), ey = cross(ez, ex);
        int id[8];
        for (int i = 0; i < 8; ++i)
            id[i] = vert(a + ex * ((i & 1) ? L : 0) + ey * ((i & 2) ? h * 0.5f : -h * 0.5f) +
                         ez * ((i & 4) ? w * 0.5f : -w * 0.5f));
        boxFaces(id, (a + b) * 0.5f);
    }

    // Gable / pointed cap: footprint s.x by s.z, height s.y, ridge along local Z.
    void prism(V3 c, V3 s, float yaw = 0) {
        float cy = std::cos(yaw), sy = std::sin(yaw);
        auto P = [&](float lx, float ly, float lz) {
            return vert({c.x + lx * cy + lz * sy, c.y + ly, c.z - lx * sy + lz * cy});
        };
        float hx = s.x / 2, hy = s.y / 2, hz = s.z / 2;
        int a0 = P(-hx, -hy, -hz), a1 = P(hx, -hy, -hz), a2 = P(hx, -hy, hz), a3 = P(-hx, -hy, hz);
        int r0 = P(0, hy, -hz), r1 = P(0, hy, hz);
        faceAway({a0, a1, a2, a3}, c);
        faceAway({a0, a1, r0}, c);
        faceAway({a3, a2, r1}, c);
        faceAway({a0, a3, r1, r0}, c);
        faceAway({a1, a2, r1, r0}, c);
    }

    // Ring (torus). vertical=false: lies flat in XZ; vertical=true: in the XY plane.
    void torus(V3 c, float Rm, float rm, bool vertical, int ms = 48, int ns = 8) {
        std::vector<std::vector<int>> g(ms, std::vector<int>(ns));
        std::vector<V3> centers(ms);
        for (int i = 0; i < ms; ++i) {
            float u = 2 * PI * i / ms, cu = std::cos(u), su = std::sin(u);
            centers[i] = vertical ? V3{c.x + Rm * cu, c.y + Rm * su, c.z}
                                  : V3{c.x + Rm * cu, c.y, c.z + Rm * su};
            for (int j = 0; j < ns; ++j) {
                float v = 2 * PI * j / ns;
                float rho = Rm + rm * std::cos(v), h = rm * std::sin(v);
                g[i][j] = vertical ? vert({c.x + rho * cu, c.y + rho * su, c.z + h})
                                   : vert({c.x + rho * cu, c.y + h, c.z + rho * su});
            }
        }
        for (int i = 0; i < ms; ++i)
            for (int j = 0; j < ns; ++j) {
                int i2 = (i + 1) % ms, j2 = (j + 1) % ns;
                faceAway({g[i][j], g[i2][j], g[i2][j2], g[i][j2]}, centers[i]);
            }
    }

    // UV sphere with optional random jitter (asteroids) and vertical squash `sy` (clouds, mist).
    void sphere(V3 c, float r, int lat, int lon, float jit, Rand& U, float sy = 1.0f) {
        auto rr = [&] { return r * (1 + jit * U(-1, 1)); };
        int top = vert({c.x, c.y + rr() * sy, c.z});
        std::vector<std::vector<int>> g;
        for (int i = 1; i < lat; ++i) {
            float p = PI * i / lat;
            std::vector<int> row;
            for (int j = 0; j < lon; ++j) {
                float t = 2 * PI * j / lon, q = rr();
                row.push_back(vert({c.x + q * std::sin(p) * std::cos(t), c.y + q * std::cos(p) * sy,
                                    c.z + q * std::sin(p) * std::sin(t)}));
            }
            g.push_back(row);
        }
        int bot = vert({c.x, c.y - rr() * sy, c.z});
        for (int j = 0; j < lon; ++j) {
            int j2 = (j + 1) % lon;
            faceAway({top, g[0][j2], g[0][j]}, c);
            faceAway({bot, g.back()[j], g.back()[j2]}, c);
        }
        for (size_t i = 0; i + 1 < g.size(); ++i)
            for (int j = 0; j < lon; ++j) {
                int j2 = (j + 1) % lon;
                faceAway({g[i][j], g[i + 1][j], g[i + 1][j2], g[i][j2]}, c);
            }
    }

    // Polar grid: fn(a, theta) with a in [0,1] from centre to rim.
    // orient: +1 normals up, -1 normals down, 0 normals away from `ref`, 2 normals toward `ref`.
    void grid(int nr, int ns, const std::function<V3(float, float)>& fn, int orient, V3 ref = {0, 0, 0}) {
        int c = vert(fn(0, 0));
        std::vector<std::vector<int>> ring(nr, std::vector<int>(ns));
        for (int i = 0; i < nr; ++i)
            for (int j = 0; j < ns; ++j)
                ring[i][j] = vert(fn((i + 1) / (float)nr, 2 * PI * j / ns));
        auto emit = [&](std::vector<int> f) {
            if (orient == 2) { faceAway(f, ref); std::reverse(faces_[mat_].back().begin(), faces_[mat_].back().end()); }
            else if (orient > 0) faceUp(f); else if (orient < 0) faceDown(f); else faceAway(f, ref);
        };
        for (int j = 0; j < ns; ++j) emit({c, ring[0][j], ring[0][(j + 1) % ns]});
        for (int i = 0; i + 1 < nr; ++i)
            for (int j = 0; j < ns; ++j) {
                int j2 = (j + 1) % ns;
                emit({ring[i][j], ring[i + 1][j], ring[i + 1][j2], ring[i][j2]});
            }
    }

    bool save(const std::string& base) const;
    bool saveQuake(const std::string& gamedir) const;
    size_t vertexCount() const { return v_.size(); }
    size_t faceCount() const { size_t n = 0; for (auto& kv : faces_) n += kv.second.size(); return n; }

private:
    void boxFaces(const int* id, V3 c) {
        static const int F[6][4] = {{0, 1, 3, 2}, {4, 5, 7, 6}, {0, 1, 5, 4},
                                    {2, 3, 7, 6}, {0, 2, 6, 4}, {1, 3, 7, 5}};
        for (auto& f : F) faceAway({id[f[0]], id[f[1]], id[f[2]], id[f[3]]}, c);
    }
    V3 normal(const std::vector<int>& f) const {  // Newell's method
        V3 n{0, 0, 0};
        for (size_t i = 0; i < f.size(); ++i) {
            V3 a = v_[f[i] - 1], b = v_[f[(i + 1) % f.size()] - 1];
            n.x += (a.y - b.y) * (a.z + b.z);
            n.y += (a.z - b.z) * (a.x + b.x);
            n.z += (a.x - b.x) * (a.y + b.y);
        }
        return n;
    }
    V3 centroid(const std::vector<int>& f) const {
        V3 c{0, 0, 0};
        for (int i : f) { c.x += v_[i - 1].x; c.y += v_[i - 1].y; c.z += v_[i - 1].z; }
        float k = 1.0f / f.size();
        return {c.x * k, c.y * k, c.z * k};
    }

    std::vector<V3> v_, c_;
    std::map<std::string, std::vector<std::vector<int>>> faces_;
    std::string mat_ = "stone";
};

struct Material { const char* name; float kd[3]; float ke[3]; float alpha; };
const Material kMaterials[] = {
    {"terrain",    {0.45f, 0.04f, 0.04f}, {0.03f, 0.0f, 0.0f},   1.0f},
    {"rock",       {0.07f, 0.06f, 0.08f}, {0, 0, 0},             1.0f},
    {"rimstone",   {0.12f, 0.11f, 0.14f}, {0, 0, 0},             1.0f},   // the rim wall
    {"housestone", {0.15f, 0.12f, 0.12f}, {0, 0, 0},             1.0f},   // village houses
    {"plazastone", {0.14f, 0.12f, 0.15f}, {0, 0, 0},             1.0f},   // plaza, spawns, bridges
    {"stone",      {0.13f, 0.11f, 0.16f}, {0, 0, 0},             1.0f},
    {"obelisk",    {0.04f, 0.04f, 0.06f}, {0.0f, 0.0f, 0.02f},   1.0f},
    {"tree",       {0.02f, 0.05f, 0.04f}, {0, 0, 0},             1.0f},
    {"glow",       {1.0f, 0.55f, 0.15f},  {1.0f, 0.55f, 0.15f},  1.0f},
    {"path",       {0.95f, 0.22f, 0.04f}, {1.0f, 0.25f, 0.04f},  1.0f},   // glowing roads / rivers
    {"gold",       {0.95f, 0.70f, 0.20f}, {0.8f, 0.55f, 0.1f},   1.0f},
    {"dome",       {0.85f, 0.92f, 1.0f},  {0.0f, 0.01f, 0.03f},  0.10f},  // clear glass (see save)
    {"glassframe", {0.14f, 0.18f, 0.28f}, {0.05f, 0.09f, 0.20f}, 1.0f},   // fine frame between panes
    {"domerib",    {0.4f, 0.55f, 1.0f},   {0.3f, 0.45f, 1.0f},   1.0f},
    {"domeweb",    {0.6f, 0.35f, 1.0f},   {0.5f, 0.25f, 1.0f},   1.0f},
    {"lake",       {0.08f, 0.13f, 0.30f}, {0.01f, 0.02f, 0.06f}, 1.0f},
    {"cloud",      {0.30f, 0.29f, 0.40f}, {0.05f, 0.05f, 0.09f}, 0.9f},
    {"mist",       {0.70f, 0.65f, 0.75f}, {0.08f, 0.06f, 0.10f}, 0.18f},
    {"waterfall",  {0.50f, 0.40f, 1.0f},  {0.50f, 0.35f, 1.0f},  0.7f},
    {"planet",     {0.10f, 0.10f, 0.14f}, {0, 0, 0},             1.0f},
    {"moon",       {0.30f, 0.20f, 0.15f}, {0.10f, 0.05f, 0.02f}, 1.0f},
    {"atmo",       {0.35f, 0.25f, 0.80f}, {0.25f, 0.15f, 0.70f}, 0.12f},
    {"asteroid",   {0.15f, 0.13f, 0.12f}, {0, 0, 0},             1.0f},
    {"trunk",      {0.07f, 0.045f, 0.035f}, {0, 0, 0},           1.0f},
    {"banner",     {0.40f, 0.02f, 0.04f}, {0.06f, 0.0f, 0.01f},  1.0f},
    {"crystal",    {0.60f, 0.30f, 1.0f},  {0.50f, 0.20f, 1.0f},  1.0f},
    {"planetring", {0.45f, 0.38f, 0.32f}, {0.05f, 0.04f, 0.03f}, 0.8f},
    {"shieldlight", {1.0f, 0.92f, 0.70f}, {1.0f, 0.88f, 0.60f}, 0.25f},  // light matter
    {"shielddark",  {0.12f, 0.02f, 0.20f}, {0.20f, 0.04f, 0.40f}, 0.45f},  // dark matter
    {"lane",       {0.11f, 0.09f, 0.12f}, {0.01f, 0.0f, 0.01f},  1.0f},   // paved lanes
    {"trail",      {0.17f, 0.05f, 0.04f}, {0.02f, 0.0f, 0.0f},   1.0f},   // jungle trails
    {"shadowtree", {0.015f, 0.01f, 0.03f}, {0, 0, 0},            1.0f},   // shadow-grove pines
    {"shadowmist", {0.06f, 0.02f, 0.10f}, {0.03f, 0.0f, 0.06f},  0.35f},  // where Vampires vanish
    {"brick",      {0.30f, 0.08f, 0.06f}, {0, 0, 0},             1.0f},   // Kremlin-style red brick
    {"tile",       {0.40f, 0.15f, 0.09f}, {0, 0, 0},             1.0f},   // terracotta roof tiles
    {"roof",       {0.10f, 0.11f, 0.14f}, {0, 0, 0},             1.0f},   // slate and dark tile roofs
    {"rooftile",   {0.08f, 0.22f, 0.16f}, {0, 0, 0},             1.0f},   // green tented roofs
    {"plaster",    {0.62f, 0.60f, 0.56f}, {0, 0, 0},             1.0f},   // Japanese white walls
    {"earth",      {0.20f, 0.10f, 0.07f}, {0, 0, 0},             1.0f},   // the Norman motte
    {"iron",       {0.04f, 0.04f, 0.045f}, {0, 0, 0},            1.0f},   // Victorian lamp posts
    {"gaslight",   {1.0f, 0.78f, 0.45f},  {1.0f, 0.72f, 0.38f},  1.0f},   // their warm glass
    {"scorch",     {0.02f, 0.015f, 0.015f}, {0, 0, 0},           1.0f},   // soot on battered walls
    {"leafred",    {0.20f, 0.02f, 0.03f}, {0.01f, 0.0f, 0.0f},   1.0f},   // crimson oaks
    {"leafcedar",  {0.03f, 0.07f, 0.06f}, {0, 0, 0},             1.0f},   // blue-black cedars
    {"willow",     {0.05f, 0.09f, 0.04f}, {0, 0, 0},             1.0f},
    {"solis",      {1.0f, 0.78f, 0.30f},  {1.0f, 0.70f, 0.25f},  1.0f},   // Solis, the gold sphere
    {"solisrays",  {1.0f, 0.85f, 0.45f},  {1.0f, 0.80f, 0.40f},  1.0f},
    {"luna",       {0.70f, 0.80f, 1.0f},  {0.55f, 0.65f, 1.0f},  1.0f},   // Luna, the silver-blue sphere
    {"lunadark",   {0.25f, 0.30f, 0.45f}, {0.10f, 0.12f, 0.25f}, 1.0f},
    {"lunahalo",   {0.60f, 0.70f, 1.0f},  {0.45f, 0.55f, 1.0f},  1.0f},
    {"orbit",      {0.85f, 0.80f, 0.70f}, {0.50f, 0.45f, 0.40f}, 0.6f},   // their shared path
    {"star",       {1, 1, 1},             {1, 1, 1},             1.0f},
    {"starwarm",   {1.0f, 0.8f, 0.55f},   {1.0f, 0.8f, 0.55f},   1.0f},
    {"galaxyA",    {0.95f, 0.40f, 0.80f}, {0.85f, 0.35f, 0.75f}, 1.0f},
    {"galaxyB",    {0.70f, 0.78f, 1.0f},  {0.60f, 0.70f, 1.0f},  1.0f},
    {"galaxycore", {1.0f, 0.90f, 0.75f},  {1.0f, 0.90f, 0.70f},  1.0f},
    {"nebula",     {0.55f, 0.20f, 0.65f}, {0.40f, 0.12f, 0.50f}, 0.12f},
};

bool Mesh::save(const std::string& base) const {
    size_t p = base.find_last_of("/\\");
    std::string name = (p == std::string::npos) ? base : base.substr(p + 1);

    std::ofstream mtl(base + ".mtl");
    if (!mtl) return false;
    for (const Material& m : kMaterials) {
        mtl << "newmtl " << m.name << "\nKd " << m.kd[0] << ' ' << m.kd[1] << ' ' << m.kd[2]
            << "\nKe " << m.ke[0] << ' ' << m.ke[1] << ' ' << m.ke[2] << "\nd " << m.alpha
            << (std::strcmp(m.name, "dome") ? "\nillum 2\n\n" : "\nNs 900\nNi 1.45\nillum 6\n\n");
    }

    static const std::set<std::string> kSmooth = {"terrain", "dome", "planet", "moon", "atmo",
                                                  "cloud", "mist", "nebula", "lake",
                                                  "shieldlight", "shielddark", "shadowmist",
                                                  "solis", "luna", "leafred", "willow"};
    // Area-weighted vertex normals for smooth groups.
    std::vector<V3> vn(v_.size(), {0, 0, 0});
    for (const auto& kv : faces_)
        if (kSmooth.count(kv.first))
            for (const auto& f : kv.second) {
                V3 n = normal(f);
                for (int i : f) vn[i - 1] = vn[i - 1] + n;
            }

    std::ofstream obj(base + ".obj");
    if (!obj) return false;
    obj << "# The Lux Arena v8 - generated by lux_arena.cpp\nmtllib " << name << ".mtl\n";
    std::vector<int> vid(v_.size(), 0), nid(v_.size(), 0);
    int nv = 0, nn = 0;
    char buf[160];
    for (const auto& kv : faces_) {
        bool sm = kSmooth.count(kv.first) > 0;
        obj << "o " << kv.first << '\n';
        for (const auto& f : kv.second)  // emit this object's vertices first
            for (int i : f) {
                if (vid[i - 1]) continue;
                const V3& p = v_[i - 1];
                const V3& c = c_[i - 1];
                if (c.x >= 0) std::snprintf(buf, sizeof buf, "v %.4f %.4f %.4f %.3f %.3f %.3f\n", p.x, p.y, p.z, c.x, c.y, c.z);
                else          std::snprintf(buf, sizeof buf, "v %.4f %.4f %.4f\n", p.x, p.y, p.z);
                obj << buf;
                vid[i - 1] = ++nv;
                if (sm) {
                    V3 n = norm(vn[i - 1]);
                    std::snprintf(buf, sizeof buf, "vn %.4f %.4f %.4f\n", n.x, n.y, n.z);
                    obj << buf;
                    nid[i - 1] = ++nn;
                }
            }
        obj << "usemtl " << kv.first << "\ns " << (sm ? "1" : "off") << '\n';
        for (const auto& f : kv.second) {
            obj << 'f';
            for (int i : f) {
                if (sm) obj << ' ' << vid[i - 1] << "//" << nid[i - 1];
                else    obj << ' ' << vid[i - 1];
            }
            obj << '\n';
        }
    }
    return true;
}


// ----------------------------------------------------- shared helpers ----
// Pointed-arch ("lancet") window: slab + gable cap. `base` = bottom centre,
// `yaw` uses the same convention as Mesh::box (local Z = depth, outwards).
void lancet(Mesh& m, V3 base, float w, float h, float yaw) {
    m.box({base.x, base.y + h / 2, base.z}, {w, h, 0.3f}, yaw);
    m.prism({base.x, base.y + h + w * 0.45f, base.z}, {w, w * 0.9f, 0.3f}, yaw);
}

// Where ribbons are left out: under the lake, the plaza and the base platforms.
bool skipRibbon(float x, float z) {
    return inLake(x, z, 1) || std::hypot(x, z) < kPlazaR - 0.5f || baseDist(x, z) < kSpawnR - 0.5f;
}

// Flat ribbon that hugs the terrain (lanes, trails, glowing edges), shifted sideways by `off`.
// It is sampled every ~3 m across its width so no hump of ground pokes through it.
void ribbon(Mesh& m, const std::vector<V3>& p, float w, float lift, float off = 0, bool carve = true) {
    const int cols = std::max(1, (int)std::ceil(w / 3.0f));
    std::vector<std::vector<int>> row(p.size());
    std::vector<V3> c;
    for (size_t i = 0; i < p.size(); ++i) {
        V3 t = (i + 1 < p.size() ? p[i + 1] : p[i]) - (i > 0 ? p[i - 1] : p[i]);
        float l = std::hypot(t.x, t.z);
        if (l < 1e-4f) l = 1;
        float nx = -t.z / l, nz = t.x / l;
        float cx = p[i].x + nx * off, cz = p[i].z + nz * off;
        for (int k = 0; k <= cols; ++k) {
            float o = w * ((float)k / cols - 0.5f), x = cx + nx * o, z = cz + nz * o;
            row[i].push_back(m.vert({x, terrainY(x, z, carve) + lift, z}));
        }
        c.push_back({cx, 0, cz});
    }
    for (size_t i = 0; i + 1 < p.size(); ++i) {
        float mx = (c[i].x + c[i + 1].x) / 2, mz = (c[i].z + c[i + 1].z) / 2;
        if (skipRibbon(mx, mz)) continue;
        for (int k = 0; k < cols; ++k)
            m.faceUp({row[i][k], row[i + 1][k], row[i + 1][k + 1], row[i][k + 1]});
    }
}

// Flat water surface along a river or moat centre line (y = water level).
void waterRibbon(Mesh& m, const std::vector<V3>& p, float w) {
    std::vector<int> a, b;
    for (size_t i = 0; i < p.size(); ++i) {
        V3 t = (i + 1 < p.size() ? p[i + 1] : p[i]) - (i > 0 ? p[i - 1] : p[i]);
        float l = std::hypot(t.x, t.z);
        if (l < 1e-4f) l = 1;
        float nx = -t.z / l * w / 2, nz = t.x / l * w / 2;
        a.push_back(m.vert({p[i].x + nx, p[i].y, p[i].z + nz}));
        b.push_back(m.vert({p[i].x - nx, p[i].y, p[i].z - nz}));
    }
    for (size_t i = 0; i + 1 < p.size(); ++i) {
        float mx = (p[i].x + p[i + 1].x) / 2, mz = (p[i].z + p[i + 1].z) / 2;
        if (inLake(mx, mz, -1) || std::hypot(mx, mz) > R - 1.5f) continue;
        m.faceUp({a[i], a[i + 1], b[i + 1], b[i]});
    }
}

// ------------------------------------------------------------- builders ----
void buildTerrain(Mesh& m) {
    m.use("terrain");
    int first = m.mark();
    m.grid(D(75 * S), D(200 * S), [](float a, float th) {
        float r = a * R, x = r * std::cos(th), z = r * std::sin(th);
        return V3{x, terrainY(x, z), z};
    }, +1);
    m.colorSince(first, [](V3 p) {  // crimson ground; the forest floor darkens into shadow
        float ember = 0.5f + 0.5f * fbm(p.x * 0.12f, p.z * 0.12f, 3);
        V3 c{mix(0.42f, 0.72f, ember), mix(0.03f, 0.07f, ember), mix(0.03f, 0.05f, ember)};
        c = c * (1 - 0.55f * smooth(3, 14, pathClear(p.x, p.z)));                    // under the canopy
        c = c * (1 - 0.6f * groveAt(p.x, p.z));                                      // deepest in the groves
        c = c * (1 - 0.35f * smooth(kRiverW / 2 + 6, kRiverW / 2, riverDist(p.x, p.z)));  // wet banks
        float rim = smooth(R - 8, R, std::hypot(p.x, p.z));
        return c * (1 - 0.5f * rim);
    });

    m.use("lake");
    m.frustum({kLakeX, 2.3f, kLakeZ}, kLakeR + 1, kLakeR + 1, 0.3f, 72);
}

// ---- rivers and moats: water, spring pools, fords, culverts and waterfalls ----
void buildWater(Mesh& m) {
    m.use("lake");
    for (const auto& L : gStreams) waterRibbon(m, L, kRiverW - 0.6f);
    for (const auto& L : gMoats) waterRibbon(m, L, kRiverW - 0.6f);
    for (const auto& L : gStreams) {
        V3 a = L.front(), e = L.back();
        if (!inLake(a.x, a.z, 4)) {  // a spring pool where the river rises
            m.use("lake");
            m.frustum({a.x, a.y - 0.3f, a.z}, 4.5f, 4.5f, 0.3f, 24);
            m.use("rock");
            for (int k = 0; k < 9; ++k) {
                float t = k * 2 * PI / 9;
                m.box({a.x + 5.2f * std::cos(t), a.y + 0.1f, a.z + 5.2f * std::sin(t)}, {1.4f, 0.9f, 1.1f}, t);
            }
        }
        // culvert hatch where the river slips under the rim wall, and its waterfall outside
        float th = std::atan2(e.z, e.x), c = std::cos(th), sn = std::sin(th), yaw = std::atan2(-c, -sn);
        V3 tan{-sn, 0, c}, w = V3{c, 0, sn} * (R - 2.0f);
        m.use("stone");   // a round-arched culvert mouth in the rim wall
        for (int sg : {-1, 1}) m.box(w + tan * (sg * (kRiverW / 2 + 0.8f)) + V3{0, 2.6f, 0}, {1.6f, 5.2f, 1.8f}, yaw);
        for (int k = 0; k < 9; ++k) {  // voussoirs of the arch
            float a = PI * k / 8, ax = (kRiverW / 2 + 0.8f) * std::cos(a), ay = 5.2f + 2.4f * std::sin(a);
            m.box(w + tan * ax + V3{0, ay, 0}, {1.3f, 1.1f, 1.9f}, yaw);
        }
        m.use("iron");    // grate across the water
        for (int k = -3; k <= 3; ++k) m.box(w + tan * (k * 0.85f) + V3{0, 3.6f, 0} + V3{c, 0, sn} * 0.6f, {0.14f, 6.0f, 0.14f}, yaw);
        for (float y : {1.8f, 4.6f}) m.box(w + V3{0, y, 0} + V3{c, 0, sn} * 0.6f, {kRiverW + 0.4f, 0.16f, 0.16f}, yaw);
        m.use("waterfall");
        m.box({(R + 1.6f) * c, -28 * S, (R + 1.6f) * sn}, {kRiverW - 1.0f, 56 * S, 0.6f}, yaw);
    }
    // stepping stones where trails ford a river
    m.use("rock");
    for (const auto& T : gTrails)
        for (size_t i = 1; i + 1 < T.size(); i += 1) {
            if (riverDist(T[i].x, T[i].z) > kRiverW / 2 - 0.5f) continue;
            V3 d = norm(T[i + 1] - T[i - 1]), sd{-d.z, 0, d.x};
            float lvl = riverLevel(T[i].x, T[i].z), yaw = std::atan2(-d.z, d.x);
            for (int k = -1; k <= 1; ++k) m.box(T[i] + sd * (k * 1.5f) + V3{0, lvl + 0.1f, 0}, {1.0f, 0.5f, 1.1f}, yaw);
        }
}

// ---- lanes and jungle trails ----
void buildLanes(Mesh& m) {
    for (const auto& L : gLanes) {
        m.use("lane");
        ribbon(m, L, kLaneW, 0.25f, 0, false);   // lanes run level over rivers and moats (on decks)
        m.use("path");  // glowing edges
        for (int sgn : {-1, 1}) ribbon(m, L, 0.6f, 0.29f, sgn * (kLaneW / 2 - 0.4f), false);
        float run = 12;  // lamp posts about every 24 m along both edges
        for (size_t i = 1; i < L.size(); ++i) {
            run += len(L[i] - L[i - 1]);
            if (run < 24) continue;
            run = 0;
            V3 t = norm(L[i] - L[i - 1]);
            for (int sgn : {-1, 1}) {
                float off = sgn * (kLaneW / 2 + 1.2f), x = L[i].x - t.z * off, z = L[i].z + t.x * off;
                if (skipRibbon(x, z) || baseDist(x, z) < kBaseZone + 1 || std::hypot(x, z) < kPlazaR + 1 ||
                    riverDist(x, z) < kRiverW / 2 + 2) continue;
                float g = terrainY(x, z);
                m.use("stone");
                m.box({x, g + 1.6f, z}, {0.45f, 3.6f, 0.45f});
                m.use("glow");
                m.box({x, g + 3.7f, z}, {0.6f, 0.8f, 0.6f});
                m.use("gold");
                m.frustum({x, g + 4.1f, z}, 0.5f, 0, 0.6f, 4);
            }
        }
        // stone decks with parapets where a lane crosses a river or moat
        for (size_t i = 0; i < L.size();) {
            if (riverDist(L[i].x, L[i].z) > kRiverW / 2 + 3) { ++i; continue; }
            size_t j = i;
            while (j + 1 < L.size() && riverDist(L[j + 1].x, L[j + 1].z) <= kRiverW / 2 + 3) ++j;
            V3 a = L[i > 0 ? i - 1 : i], b = L[std::min(L.size() - 1, j + 1)];
            float ya = terrainY(a.x, a.z, false), yb = terrainY(b.x, b.z, false);
            V3 d = norm(b - a), sd{-d.z, 0, d.x};
            m.use("stone");
            m.beam({a.x, ya - 0.4f, a.z}, {b.x, yb - 0.4f, b.z}, kLaneW + 1.0f, 1.2f);
            for (int sg : {-1, 1}) {
                V3 o = sd * (sg * (kLaneW / 2 + 0.5f));
                m.beam(a + o + V3{0, ya + 0.85f, 0}, b + o + V3{0, yb + 0.85f, 0}, 0.5f, 1.2f);
            }
            i = j + 1;
        }
    }
    for (const auto& T : gTrails) {
        m.use("trail");
        ribbon(m, T, kTrailW, 0.3f);
        m.use("path");  // a thin ember line down the middle
        ribbon(m, T, 0.35f, 0.34f);
    }
}

// ---- team bases: a spawn platform for each team, its castle behind ----
// ---- spawn platforms in the inner ward of each base castle ----
void buildSpawns(Mesh& m) {
    for (int sgn : {-1, 1}) {
        V3 c{sgn * kLaneR, 0, 0};
        m.use("stone");
        m.frustum({c.x, 3.6f, c.z}, kSpawnR, kSpawnR - 0.8f, 1.6f, 48);   // top at y = 5.2
        m.use("glow");
        m.torus({c.x, 5.25f, c.z}, kSpawnR - 1.5f, 0.25f, false, 48, 6);
        m.torus({c.x, 5.25f, c.z}, 4.0f, 0.2f, false, 32, 6);
        for (int k = 0; k < 12; ++k) {
            float a = k * PI / 6;
            V3 d{std::cos(a), 0, std::sin(a)};
            m.beam(c + d * 4.3f + V3{0, 5.25f, 0}, c + d * (kSpawnR - 1.8f) + V3{0, 5.25f, 0}, 0.25f, 0.1f);
        }
    }
}

void buildUnderside(Mesh& m, Rand& U) {
    m.use("rock");
    m.grid(40, 256, [](float a, float th) {
        float r = a * R;
        float y = -2 - 18 * S * (1 - a * a) + 1.2f * std::sin(th * 9 + a * 14);
        return V3{r * std::cos(th), y, r * std::sin(th)};
    }, -1);

    const float rings[] = {0.97f, 0.9f, 0.8f, 0.7f, 0.58f, 0.45f, 0.3f, 0.15f};
    for (float f : rings) {
        int n = std::max(3, (int)(2 * PI * f * R / 8.0f));
        float surf = -2 - 18 * S * (1 - f * f);
        for (int i = 0; i < n; ++i) {
            float th = 2 * PI * (i + U(-0.3f, 0.3f)) / n;
            float rho = f * R * U(0.96f, 1.0f);
            float l = U(12, 36) * S * (f > 0.9f ? 1.3f : 1.0f);
            m.frustum({rho * std::cos(th), surf - l, rho * std::sin(th)}, 0, l * 0.1f + 1.2f,
                      l + 2, 6, U(0, 1));
        }
    }
    m.frustum({0, -92 * S, 0}, 0, 12 * S, 72 * S, 8);  // giant central spike

    // Floating debris under and around the island.
    for (int i = 0; i < 50; ++i) {
        float th = U(0, 2 * PI), r = U(25, 145) * S;
        bool outer = r > R + 18;
        float y = outer ? U(-20, 25) * S : U(-135, -45) * S;
        m.sphere({r * std::cos(th), y, r * std::sin(th)}, U(1.5f, 5.0f), 6, 9, 0.4f, U);
    }

    // Glowing waterfalls spilling off the rim.
    m.use("waterfall");
    for (int i = 0; i < 12; ++i) {
        float th = U(0, 2 * PI), c = std::cos(th), s = std::sin(th);
        m.box({(R + 1.4f) * c, -30 * S, (R + 1.4f) * s}, {1.1f, 52 * S, 0.5f}, std::atan2(-c, -s));
    }
}

// A dome of clear glass: an outer and an inner surface (so the glass has real
// thickness and refracts), a fine frame between the panes, a glowing base ring.
V3 domePt(float a, float th, float k) {
    float phi = a * PI / 2, rr = kDomeR * std::sin(phi) * k;
    return V3{rr * std::cos(th), kDomeY0 + kDomeH * std::cos(phi) * k, rr * std::sin(th)};
}

void buildDome(Mesh& m, Rand& U) {
    const V3 inside{0, kDomeY0 + 1, 0};
    m.use("dome");
    m.grid(D(40), D(160), [](float a, float th) { return domePt(a, th, 1.0f); }, 0, inside);    // outer surface
    m.grid(D(40), D(160), [](float a, float th) { return domePt(a, th, 0.995f); }, 2, inside);  // inner surface

    m.use("domerib");
    m.torus({0, kDomeY0, 0}, kDomeR - 0.4f, 0.9f, false, 192, 8);  // glowing base ring seals the glass edge
    m.use("glassframe");
    const float K = 1.002f;
    for (int k = 0; k < 16; ++k) {  // meridians
        float th = 2 * PI * k / 16, w = 0.0025f;
        for (int i = 0; i < 32; ++i) {
            float a0 = i / 32.0f, a1 = (i + 1) / 32.0f;
            m.faceAway({m.vert(domePt(a0, th - w, K)), m.vert(domePt(a0, th + w, K)),
                        m.vert(domePt(a1, th + w, K)), m.vert(domePt(a1, th - w, K))}, inside);
        }
    }
    for (float a : {0.2f, 0.4f, 0.6f, 0.8f}) {  // parallels
        for (int j = 0; j < 128; ++j) {
            float t0 = 2 * PI * j / 128, t1 = 2 * PI * (j + 1) / 128;
            m.faceAway({m.vert(domePt(a - 0.002f, t0, K)), m.vert(domePt(a + 0.002f, t0, K)),
                        m.vert(domePt(a + 0.002f, t1, K)), m.vert(domePt(a - 0.002f, t1, K))}, inside);
        }
    }

    // Constellation web: glowing lines linking random nodes across the glass.
    m.use("domeweb");
    std::vector<std::pair<float, float>> nodes;
    for (int i = 0; i < 90; ++i) nodes.push_back({U(0.05f, 0.95f), U(0, 2 * PI)});
    auto strip = [&](std::pair<float, float> A, std::pair<float, float> B) {
        const int N = 16;
        int pl = 0, pr = 0;
        V3 PA = domePt(A.first, A.second, 1.0f), PB = domePt(B.first, B.second, 1.0f);
        auto at = [&](float t) {
            V3 q = PA * (1 - t) + PB * t;
            float th = std::atan2(q.z, q.x), a = std::asin(std::min(1.0f, std::hypot(q.x, q.z) / kDomeR)) * 2 / PI;
            return domePt(a, th, 1.006f);
        };
        for (int k = 0; k <= N; ++k) {
            float t = (float)k / N;
            V3 p = at(t);
            V3 tan = norm(at(std::min(1.0f, t + 0.02f)) - at(std::max(0.0f, t - 0.02f)));
            V3 n = norm(p - V3{0, kDomeY0 - 10, 0});
            V3 sd = norm(cross(tan, n)) * 0.35f;
            int l = m.vert(p + sd), r = m.vert(p - sd);
            if (k > 0) m.faceAway({pl, l, r, pr}, inside);
            pl = l; pr = r;
        }
    };
    std::set<std::pair<int, int>> done;
    for (int i = 0; i < (int)nodes.size(); ++i) {
        V3 pi = domePt(nodes[i].first, nodes[i].second, 1.0f);
        std::vector<std::pair<float, int>> d;
        for (int j = 0; j < (int)nodes.size(); ++j)
            if (j != i) d.push_back({len(pi - domePt(nodes[j].first, nodes[j].second, 1.0f)), j});
        std::sort(d.begin(), d.end());
        for (int k = 0; k < 2; ++k) {
            int j = d[k].second;
            if (done.insert({std::min(i, j), std::max(i, j)}).second) strip(nodes[i], nodes[j]);
        }
    }

    // Cloud banks along the far horizon, high above the north lane.
    m.use("cloud");
    for (int k = 0; k < 30; ++k) {
        float th = U(PI * 0.95f, PI * 2.05f), r = U(74, 95) * S, y = U(42, 80);
        int n = (int)U(4, 7.99f);
        float cx = r * std::cos(th), cz = r * std::sin(th);
        m.sphere({cx, y, cz}, U(9, 13), 10, 18, 0.06f, U, 0.22f);           // flat base layer
        for (int i = 0; i < n; ++i) {                                      // rounded puffs on top
            float pr = U(3.0f, 6.0f);
            m.sphere({cx + U(-8, 8), y + pr * 0.45f, cz + U(-8, 8)}, pr, 10, 16, 0.08f, U, 0.75f);
        }
    }
}

// ---- the plaza, the Dark Obelisk and the Key ----
// The obelisk follows the reference picture: a sheer, square, jet-black shaft with
// a sharp pyramidion, rising from a heap of broken stone. It climbs almost to the
// glass. Its masonry courses (every 4 m) stand slightly proud: they are the
// ledges Pugiles climb by.
constexpr float kPS = kPlazaR / 19.0f;   // plaza scale against the first design
constexpr float kObBase = 9.0f, kObNeck = 4.2f, kObCap = 13.0f;   // half-widths (m), pyramidion height

void buildObeliskAndKey(Mesh& m, Rand& U) {
    m.use("stone");  // the plaza platform
    m.frustum({0, 3.5f, 0}, kPlazaR, kPlazaR - 2, 1.5f, 72);
    for (int k = 0; k < 8; ++k) {  // ring of pillars with pointed caps, between the stairways
        float a = PI / 8 + k * PI / 4, px = 15.5f * kPS * std::cos(a), pz = 15.5f * kPS * std::sin(a);
        m.box({px, 7.75f, pz}, {1.3f, 5.5f, 1.3f}, -a);
        m.frustum({px, 10.5f, pz}, 1.1f, 0, 3.0f, 4, PI / 4 - a);
    }
    m.use("glow");
    m.torus({0, 5.2f, 0}, 15.0f * kPS, 0.35f, false, 72, 6);
    m.torus({0, 5.2f, 0}, 17.6f * kPS, 0.25f, false, 72, 6);
    for (int k = 0; k < 16; ++k) {  // sigil spokes
        float a = k * PI / 8;
        m.beam({13.2f * kPS * std::cos(a), 5.25f, 13.2f * kPS * std::sin(a)},
               {17.4f * kPS * std::cos(a), 5.25f, 17.4f * kPS * std::sin(a)}, 0.4f, 0.15f);
    }

    // The heap of broken stone at the obelisk's foot.
    m.use("rock");
    m.frustum({0, 4.6f, 0}, 15.0f, 10.5f, 1.6f, 24, 0.3f);
    for (int k = 0; k < D(90); ++k) {
        float a = U(0, 2 * PI), d = U(kObBase * 1.05f, 15.5f), sz = U(0.6f, 2.0f) * (1.3f - (d - kObBase) / 15.0f);
        m.sphere({d * std::cos(a), 5.6f + U(-0.3f, 1.4f) * (15.5f - d) / 6, d * std::sin(a)}, std::max(0.4f, sz), 5, 7, 0.35f, U, 0.7f);
    }

    // The shaft: square, tapering, with slightly proud masonry courses every 4 m.
    const float y0 = 5.0f, y1 = kObTop - kObCap, R2 = std::sqrt(2.0f);
    auto half = [&](float y) { return mix(kObBase, kObNeck, (y - y0) / (y1 - y0)); };
    m.use("obelisk");
    m.frustum({0, y0, 0}, kObBase * R2, kObNeck * R2, y1 - y0, 4, PI / 4);
    m.frustum({0, y1, 0}, kObNeck * R2, 0, kObCap, 4, PI / 4);     // pyramidion
    for (float y = y0 + 4; y < y1 - 1; y += 4)
        m.frustum({0, y, 0}, (half(y) + 0.22f) * R2, (half(y + 0.4f) + 0.22f) * R2, 0.4f, 4, PI / 4);

    // The Key of Veritas, floating just above the tip.
    const float k0 = kKeyY;
    m.use("gold");
    m.frustum({0, k0, 0}, 0.3f, 0.3f, 7.0f, 8);
    m.torus({0, k0 + 8.0f, 0}, 1.3f, 0.24f, true, 32, 8);
    m.box({0, k0 + 8.0f, 0}, {0.2f, 2.4f, 0.2f});
    m.box({0, k0 + 8.0f, 0}, {2.4f, 0.2f, 0.2f});
    for (int i = 0; i < 3; ++i) m.box({0.8f, k0 + 0.8f + i * 1.1f, 0}, {1.2f, 0.5f, 0.25f});
    m.torus({0, k0 + 8.0f, 0}, 0.6f, 0.08f, true, 16, 4);  // small inner ring
    m.frustum({0, k0 + 9.4f, 0}, 0.2f, 0, 1.0f, 6);        // finial

    // Star flare on top of the glass dome.
    const float ft = kDomeTop + 0.8f;
    m.use("starwarm");
    m.beam({-14, ft, 0}, {14, ft, 0}, 0.35f, 0.35f);
    m.beam({0, ft, -14}, {0, ft, 14}, 0.35f, 0.35f);
    m.beam({-8, ft, -8}, {8, ft, 8}, 0.3f, 0.3f);
    m.beam({-8, ft, 8}, {8, ft, -8}, 0.3f, 0.3f);
    m.frustum({0, kDomeTop + 0.2f, 0}, 0.7f, 0, 2.8f, 4);
}

void castle(Mesh& m, const Site& st) {
    const float s = st.size, x = st.x, z = st.z, y = 5.0f;
    m.use("stone");
    m.box({x, y + 3 * s, z}, {14 * s, 6 * s, 9 * s});                          // main hall
    m.prism({x, y + 6 * s + 1.4f * s, z}, {9.6f * s, 2.8f * s, 14.4f * s}, PI / 2);  // gabled roof
    for (int sx : {-1, 1})
        for (int sz : {-1, 1}) {  // corner towers
            float tx = x + sx * 7 * s, tz = z + sz * 4.5f * s;
            m.frustum({tx, y, tz}, 1.6f * s, 1.3f * s, 13 * s, 8);
            m.frustum({tx, y + 13 * s, tz}, 1.9f * s, 0, 7 * s, 8);
        }
    m.frustum({x, y + 6 * s, z}, 3.2f * s, 2.6f * s, 18 * s, 8);  // central keep
    m.frustum({x, y + 24 * s, z}, 3.4f * s, 0, 22 * s, 8);        // keep spire
    for (int k = 0; k < 4; ++k) {                                  // needle spires
        float a = PI / 4 + k * PI / 2, d = 5.2f * s;
        float nx = x + d * std::cos(a) * 0.6f, nz = z + d * std::sin(a) * 0.6f;
        m.frustum({nx, y + 6 * s, nz}, 0.8f * s, 0.6f * s, 14 * s, 6);
        m.frustum({nx, y + 20 * s, nz}, 0.9f * s, 0, 9 * s, 6);
    }
    // Flying buttresses along both long sides.
    for (int side : {-1, 1})
        for (float bx : {-4.1f, -1.4f, 1.4f, 4.1f}) {
            float wx = x + bx * s;
            m.beam({wx, y + 5.5f * s, z + side * 4.4f * s}, {wx, y + 0.6f * s, z + side * 8.2f * s}, 0.6f * s, 0.6f * s);
            m.box({wx, y + 2.6f * s, z + side * 8.2f * s}, {0.9f * s, 5.2f * s, 0.9f * s});
            m.frustum({wx, y + 5.2f * s, z + side * 8.2f * s}, 0.6f * s, 0, 2.2f * s, 4, PI / 4);
        }
    m.use("glow");
    for (int side : {-1, 1}) {
        for (int i = 0; i < 5; ++i) {
            if (i == 2) continue;  // centre slot is the rose window
            float wx = x - 5.5f * s + i * 2.75f * s;
            lancet(m, {wx, y + 1.4f * s, z + side * 4.6f * s}, 0.9f * s, 2.4f * s, 0);
        }
        float rz = z + side * 4.7f * s, ry = y + 4.2f * s;  // rose window
        m.torus({x, ry, rz}, 0.9f * s, 0.12f * s, true, 24, 5);
        m.beam({x - 0.9f * s, ry, rz}, {x + 0.9f * s, ry, rz}, 0.1f * s, 0.1f * s);
        m.beam({x, ry - 0.9f * s, rz}, {x, ry + 0.9f * s, rz}, 0.1f * s, 0.1f * s);
        lancet(m, {x, y + 10 * s, z + side * 3.05f * s}, 0.9f * s, 4.0f * s, 0);          // keep, front/back
        lancet(m, {x + side * 3.05f * s, y + 10 * s, z}, 0.9f * s, 4.0f * s, PI / 2);      // keep, sides
        for (int sz : {-1, 1}) {                                                          // tower slits
            float tx = x + side * 7 * s, tz = z + sz * 4.5f * s;
            lancet(m, {tx, y + 8 * s, tz + sz * 1.4f * s}, 0.6f * s, 2.2f * s, 0);
        }
    }
}

void bridge(Mesh& m, float x0, float z0, float x1, float z1, float y) {
    float dx = x1 - x0, dz = z1 - z0, L = std::sqrt(dx * dx + dz * dz), yaw = std::atan2(-dz, dx);
    V3 dir{dx / L, 0, dz / L}, side{-dz / L, 0, dx / L};
    m.use("stone");
    m.box({(x0 + x1) / 2, y, (z0 + z1) / 2}, {L, 1.4f, 3.4f}, yaw);          // deck
    for (int sgn : {-1, 1})                                                    // parapets
        m.beam({x0 + side.x * 1.6f * sgn, y + 1.1f, z0 + side.z * 1.6f * sgn},
               {x1 + side.x * 1.6f * sgn, y + 1.1f, z1 + side.z * 1.6f * sgn}, 0.3f, 0.8f);
    int n = std::max(2, (int)(L / 5));
    float span = L / n;
    for (int k = 0; k <= n; ++k) {  // pillars at span boundaries, arches between them
        float t = (float)k / n, px = mix(x0, x1, t), pz = mix(z0, z1, t);
        float g = terrainY(px, pz), h = y - 0.7f - g;
        if (h > 0.5f) m.box({px, g + h / 2, pz}, {1.6f, h, 2.6f}, yaw);
        if (k < n) {
            float springY = std::max(g + 0.5f, y - 3.2f);
            if (springY < y - 1.0f) {  // arch ribs: half-ellipse made of 7 beams
                V3 prev{};
                for (int q = 0; q <= 7; ++q) {
                    float u = (float)q / 7;
                    V3 c{px + dir.x * span * u, springY + (y - 0.7f - springY) * std::sin(PI * u),
                         pz + dir.z * span * u};
                    if (q > 0) m.beam(prev, c, 2.4f, 0.5f);
                    prev = c;
                }
            }
            m.use("glow");  // lamp on each parapet post
            for (int sgn : {-1, 1})
                m.box({px + side.x * 1.6f * sgn, y + 1.9f, pz + side.z * 1.6f * sgn}, {0.35f, 0.5f, 0.35f});
            m.use("stone");
        }
    }
}







// A tall pine whose lowest boughs start 5-6 m up, so anyone can walk beneath it.
void pine(Mesh& m, float x, float z, float h, float rad, const char* leaf = "tree") {
    float y = terrainY(x, z) - 0.2f, clear = 4.2f + 0.08f * h, crown = h - clear;
    m.use("trunk");
    m.frustum({x, y - 0.3f, z}, 0.3f + rad * 0.07f, 0.12f, h * 0.75f, 6);
    m.use(leaf);
    for (int k = 0; k < 4; ++k)
        m.frustum({x, y + clear + crown * 0.2f * k, z}, rad * (1 - 0.2f * k), 0, crown * 0.42f, 7, k * 0.5f);
}

// A tall, narrow cypress: a flame-shaped spire of foliage from 5 m up.
void cypress(Mesh& m, float x, float z, float h, const char* leaf = "tree") {
    float y = terrainY(x, z) - 0.2f, clear = 5.0f, rad = 1.4f + h * 0.03f, f = h - clear;
    m.use("trunk");
    m.frustum({x, y - 0.3f, z}, 0.32f, 0.12f, h * 0.6f, 6);
    m.use(leaf);
    m.frustum({x, y + clear, z}, rad * 0.5f, rad, f * 0.35f, 8);
    m.frustum({x, y + clear + f * 0.35f, z}, rad, 0, f * 0.65f, 8);
}

// A cedar: broad, flat tiers of blue-black foliage on a stout trunk, from 6.5 m up.
void cedar(Mesh& m, float x, float z, float h, float rad) {
    float y = terrainY(x, z) - 0.2f, clear = 6.5f;
    m.use("trunk");
    m.frustum({x, y - 0.3f, z}, 0.55f, 0.2f, h * 0.85f, 7);
    m.use("leafcedar");
    for (int k = 0; k < 4; ++k) {
        float ty = y + clear + (h - clear - 2.5f) * k / 3.5f, rr = rad * (1 - 0.18f * k);
        m.frustum({x, ty, z}, rr, rr * 0.7f, 0.9f, 9, k * 0.6f);
    }
    m.frustum({x, y + h - 2.6f, z}, rad * 0.25f, 0, 2.6f, 6);
}

// A broadleaf oak with a crown of crimson leaves, branching from 6 m up.
void oak(Mesh& m, float x, float z, float h, Rand& U) {
    float y = terrainY(x, z) - 0.2f, cr = h * 0.17f;
    V3 fork{x, y + h * 0.45f, z};
    m.use("trunk");
    m.frustum({x, y - 0.3f, z}, 0.6f, 0.35f, h * 0.48f, 7);
    std::vector<V3> crowns{{x, y + h * 0.78f, z}};
    float a0 = U(0, 2 * PI);
    for (int k = 0; k < 3; ++k) {
        float a = a0 + k * 2 * PI / 3;
        V3 c{x + std::cos(a) * h * 0.2f, y + h * U(0.6f, 0.68f), z + std::sin(a) * h * 0.2f};
        m.use("trunk");
        m.tube(fork, c, 0.32f, 0.15f, 5, false);
        crowns.push_back(c);
    }
    m.use("leafred");
    for (V3 c : crowns) m.sphere(c, cr * U(0.9f, 1.15f), 3, 7, 0.15f, U, 0.72f);
}

// A willow by the water: a drooping dome with long hanging strands.
void willow(Mesh& m, float x, float z, float h, Rand& U) {
    float y = terrainY(x, z) - 0.2f, cr = h * 0.3f;
    V3 top{x, y + h * 0.72f, z};
    m.use("trunk");
    m.frustum({x, y - 0.3f, z}, 0.5f, 0.3f, h * 0.65f, 6);
    m.use("willow");
    m.sphere(top, cr, 4, 9, 0.12f, U, 0.55f);
    for (int k = 0; k < 14; ++k) {  // strands end 3.5 m above the ground
        float a = k * 2 * PI / 14 + U(-0.1f, 0.1f);
        V3 e{x + std::cos(a) * cr * 0.95f, y + h * 0.66f, z + std::sin(a) * cr * 0.95f};
        m.beam(e, {e.x + std::cos(a) * 0.4f, y + 3.5f + U(0, 1.0f), e.z + std::sin(a) * 0.4f}, 0.35f, 0.2f);
    }
}

// The shadow forest. Trunks stand at least 3.8 m apart (3.4 m in the groves) and
// the canopy starts 5-6 m up, so every Pugil can move anywhere through it; the
// trees are 14-26 m tall, so the whole forest lies in their shadow.
struct TrunkGrid {
    std::map<std::pair<int, int>, std::vector<V3>> cells;
    std::pair<int, int> key(float x, float z) const { return {(int)std::floor(x / 5), (int)std::floor(z / 5)}; }
    bool clear(float x, float z, float gap) const {
        auto k = key(x, z);
        for (int i = -1; i <= 1; ++i)
            for (int j = -1; j <= 1; ++j) {
                auto it = cells.find({k.first + i, k.second + j});
                if (it == cells.end()) continue;
                for (V3 p : it->second)
                    if (std::hypot(p.x - x, p.z - z) < gap) return false;
            }
        return true;
    }
    void add(float x, float z) { cells[key(x, z)].push_back({x, 0, z}); }
};
TrunkGrid gTrunks;

void buildForestAndRocks(Mesh& m, Rand& U) {
    for (const Site& g : gGroves)  // the groves first: the tallest, darkest pines and cypresses
        for (int k = 0; k < D(60); ++k) {
            float a = U(0, 2 * PI), d = std::sqrt(U(0, 1)) * g.size, x = g.x + d * std::cos(a), z = g.z + d * std::sin(a);
            if (blocked(x, z) || !gTrunks.clear(x, z, 3.6f)) continue;
            gTrunks.add(x, z);
            if (k % 3) pine(m, x, z, U(30, 38), U(3.2f, 4.0f), "shadowtree");
            else       cypress(m, x, z, U(26, 32), "shadowtree");
        }
    // The rest of the forest: the kind of tree changes from stand to stand.
    for (int placed = 0, want = D(7000 * gForest), tries = 0; placed < want && tries < want * 25; ++tries) {
        float r = std::sqrt(U(0, 1)) * (R - 4), th = U(0, 2 * PI);
        float x = r * std::cos(th), z = r * std::sin(th);
        if (blocked(x, z)) continue;
        float stand = fbm(x * 0.012f + 31, z * 0.012f - 17, 2);
        bool wet = riverDist(x, z) < kRiverW / 2 + 10 && U(0, 1) < 0.6f;
        int kind = wet ? 4 : r > kLaneR + 10 ? (stand > 0.05f ? 2 : 0) : stand > 0.3f ? 3 : stand < -0.35f ? 1 : (U(0, 1) < 0.15f ? 1 : 0);
        float gap = kind == 2 || kind == 3 ? 4.8f : kind == 4 ? 4.6f : 3.8f;
        if (!gTrunks.clear(x, z, gap)) continue;
        gTrunks.add(x, z);
        if (groveAt(x, z) > 0.5f) pine(m, x, z, U(30, 38), U(3.2f, 4.0f), "shadowtree");
        else switch (kind) {
            case 0: pine(m, x, z, U(22, 34), U(3.4f, 4.6f)); break;
            case 1: cypress(m, x, z, U(20, 30)); break;
            case 2: cedar(m, x, z, U(18, 26), U(4.5f, 6.0f)); break;
            case 3: oak(m, x, z, U(18, 26), U); break;
            default: willow(m, x, z, U(14, 19), U); break;
        }
        ++placed;
    }
    m.use("shadowmist");
    for (const Site& g : gGroves)
        m.sphere({g.x, terrainY(g.x, g.z) + 2.0f, g.z}, g.size + 3, 10, 18, 0.1f, U, 0.22f);
    m.use("mist");  // low drifting mist between the trunks
    for (int placed = 0, want = D(80), tries = 0; placed < want && tries < 8000; ++tries) {
        float r = std::sqrt(U(0, 1)) * (R - 12), th = U(0, 2 * PI);
        float x = r * std::cos(th), z = r * std::sin(th);
        if (blocked(x, z)) continue;
        m.sphere({x, terrainY(x, z) + 2.2f, z}, U(6, 11), 8, 14, 0.12f, U, 0.14f);
        ++placed;
    }
}

void galaxy(Mesh& m, V3 c, float rad, float tiltX, float tiltZ, int arms, const char* armMat, Rand& U) {
    auto rot = [&](V3 p) {
        float cx = std::cos(tiltX), sx = std::sin(tiltX);
        V3 q{p.x, p.y * cx - p.z * sx, p.y * sx + p.z * cx};
        float cz = std::cos(tiltZ), sz = std::sin(tiltZ);
        return V3{q.x * cz - q.y * sz, q.x * sz + q.y * cz, q.z} + c;
    };
    for (int k = 0; k < arms; ++k)
        for (int i = 0; i < D(1500); ++i) {
            float t = std::pow(U(0, 1), 1.4f), r = rad * t;
            float a = k * 2 * PI / arms + t * 4.2f + U(-0.45f, 0.45f) * (1.2f - t);
            float s = U(1.4f, 4.6f) * (rad / 90.0f) * (1.3f - t * 0.6f);
            V3 p{r * std::cos(a), U(-1, 1) * rad * 0.02f * (1 - t), r * std::sin(a)};
            m.use(U(0, 1) < 0.22f ? "star" : armMat);
            m.rawQuad(rot(p + V3{-s, 0, -s}), rot(p + V3{s, 0, -s}), rot(p + V3{s, 0, s}), rot(p + V3{-s, 0, s}));
        }
    m.use("galaxycore");
    m.sphere(c, rad * 0.14f, 8, 12, 0.1f, U, 0.6f);
}

void buildSpace(Mesh& m, Rand& U) {
    m.use("planet");
    m.sphere({-250, -90, 60}, 38, 24, 48, 0, U);
    m.use("atmo");
    m.sphere({-250, -90, 60}, 40, 16, 32, 0, U);
    m.use("moon");
    m.sphere({-260, 110, -110}, 10, 16, 32, 0, U);
    m.use("planet");
    m.sphere({255, 80, -120}, 13, 16, 32, 0, U);
    m.use("asteroid");
    for (int i = 0; i < 14; ++i) {
        float a = U(0, 2 * PI), d = U(200, 300);
        if (std::cos(a) < 0.3f && std::cos(a) > -0.3f) continue;  // keep the view clear
        m.sphere({d * std::cos(a), U(-150, 120), d * std::sin(a) * 0.5f}, U(3, 9), 8, 12, 0.35f, U);
    }
    m.use("star");
    for (int i = 0; i < D(500); ++i) {
        float th = U(0, 2 * PI), c = U(-1, 1), s = std::sqrt(1 - c * c);
        m.use(U(0, 1) < 0.25f ? "starwarm" : "star");
        m.box({700 * s * std::cos(th), 700 * c, 700 * s * std::sin(th)}, {2.5f, 2.5f, 2.5f}, th);
    }
    // Spiral galaxies and nebulae far behind the island.
    galaxy(m, {-340, 120, -550}, 110, 1.2f, 0.3f, 2, "galaxyA", U);
    galaxy(m, {330, 150, -500}, 100, 1.15f, -0.5f, 3, "galaxyB", U);
    m.use("nebula");
    m.sphere({-300, 90, -560}, 90, 10, 16, 0.25f, U, 0.5f);
    m.sphere({290, 130, -520}, 80, 10, 16, 0.25f, U, 0.5f);
    m.sphere({-120, -140, -480}, 70, 10, 16, 0.25f, U, 0.5f);
}

// ===================================================== v4 detail pass ====
// Every builder above produces the main shapes; the functions below add a
// second layer of detail on top of them.

// Merlons (battlement teeth) along the segment a -> b at height y.
void merlons(Mesh& m, V3 a, V3 b, float y, float size, float depth) {
    float dx = b.x - a.x, dz = b.z - a.z, L = std::hypot(dx, dz), yaw = std::atan2(-dz, dx);
    int n = std::max(1, (int)(L / (size * 2.0f)));
    for (int i = 0; i < n; ++i) {
        float t = (i + 0.5f) / n;
        m.box({mix(a.x, b.x, t), y + size * 0.5f, mix(a.z, b.z, t)}, {size, size, depth}, yaw);
    }
}

// Straight wall from a to b, bottom at `base`, height h, thickness t.
void wallSeg(Mesh& m, V3 a, V3 b, float base, float h, float t) {
    float dx = b.x - a.x, dz = b.z - a.z, L = std::hypot(dx, dz);
    m.box({(a.x + b.x) / 2, base + h / 2, (a.z + b.z) / 2}, {L, h, t}, std::atan2(-dz, dx));
}

void finial(Mesh& m, V3 tip, float s) {  // gold needle + ring on a spire tip
    m.use("gold");
    m.beam(tip, tip + V3{0, 2.5f * s, 0}, 0.15f * s, 0.15f * s);
    m.torus(tip + V3{0, 1.0f * s, 0}, 0.35f * s, 0.08f * s, false, 10, 4);
}

// ---- castles: curtain wall, gatehouse, corner towers, banners, dormers ----
void castleDetails(Mesh& m, const Site& st) {
    const float s = st.size, x = st.x, z = st.z, y = 5.0f;
    const float W = 11 * s, H = 4.5f * s, T = 1.2f * s, base = y - 3, top = base + 3 + H;
    V3 c[4] = {{x - W, 0, z - W}, {x + W, 0, z - W}, {x + W, 0, z + W}, {x - W, 0, z + W}};

    int gateSide = 0;  // the side whose midpoint is closest to the central plaza
    float best = 1e9f;
    for (int i = 0; i < 4; ++i) {
        V3 mid = (c[i] + c[(i + 1) % 4]) * 0.5f;
        float d = std::hypot(mid.x, mid.z);
        if (d < best) { best = d; gateSide = i; }
    }
    for (int i = 0; i < 4; ++i) {
        V3 a = c[i], b = c[(i + 1) % 4];
        V3 dir = norm(b - a), mid = (a + b) * 0.5f;
        m.use("stone");
        if (i != gateSide) {
            wallSeg(m, a, b, base, 3 + H, T);
            merlons(m, a, b, top, 0.7f * s, T * 0.9f);
            continue;
        }
        V3 g0 = mid - dir * (1.8f * s), g1 = mid + dir * (1.8f * s);
        wallSeg(m, a, g0, base, 3 + H, T);
        wallSeg(m, g1, b, base, 3 + H, T);
        merlons(m, a, g0, top, 0.7f * s, T * 0.9f);
        merlons(m, g1, b, top, 0.7f * s, T * 0.9f);
        float yaw = std::atan2(-dir.z, dir.x);
        for (int sgn : {-1, 1}) {  // gatehouse towers
            V3 p = mid + dir * (2.7f * s * sgn);
            m.use("stone");
            m.box({p.x, base + (3 + H + 2.5f * s) / 2, p.z}, {1.9f * s, 3 + H + 2.5f * s, 1.9f * s}, yaw);
            m.frustum({p.x, top + 2.5f * s, p.z}, 1.5f * s, 0, 4.0f * s, 4, PI / 4 - yaw);
            finial(m, {p.x, top + 6.5f * s, p.z}, s);
        }
        m.use("stone");  // lintel over the gate
        wallSeg(m, g0, g1, y + 3.2f * s, H + 2 - 3.2f * s + 1.0f * s, T * 1.1f);
        merlons(m, g0, g1, std::max(top, y + 3.2f * s + H + 2 - 3.2f * s + 1.0f * s), 0.7f * s, T);
        m.use("glow");  // lit doorway
        m.box({mid.x, y + 1.5f * s, mid.z}, {3.4f * s, 3.0f * s, 0.25f * s}, yaw);
    }
    for (int i = 0; i < 4; ++i) {  // round corner towers
        m.use("stone");
        m.frustum({c[i].x, base, c[i].z}, 1.8f * s, 1.5f * s, 3 + H + 3 * s, 10);
        m.torus({c[i].x, top + 3 * s, c[i].z}, 1.75f * s, 0.25f * s, false, 16, 4);
        m.frustum({c[i].x, top + 3 * s, c[i].z}, 2.0f * s, 0, 5.0f * s, 10);
        finial(m, {c[i].x, top + 8 * s, c[i].z}, s);
        m.use("glow");
        V3 out = norm(c[i] - V3{x, 0, z});
        lancet(m, {c[i].x + out.x * 1.62f * s, top, c[i].z + out.z * 1.62f * s}, 0.5f * s, 1.6f * s,
               std::atan2(out.x, out.z));
    }

    // Keep: carved bands, spire finial, hanging banners.
    m.use("stone");
    for (float yy : {12.0f, 18.0f, 23.5f}) {
        float r = 3.2f - 0.6f * (yy - 6) / 18;
        m.torus({x, y + yy * s, z}, (r + 0.1f) * s, 0.22f * s, false, 24, 5);
    }
    finial(m, {x, y + 46 * s, z}, s * 1.4f);
    for (int k = 0; k < 4; ++k) {
        float a = PI / 4 + k * PI / 2, d = 5.2f * s * 0.6f;
        finial(m, {x + d * std::cos(a), y + 29 * s, z + d * std::sin(a)}, s * 0.8f);
    }
    for (int side : {-1, 1}) {
        m.use("banner");
        m.box({x, y + 15 * s, z + side * 3.0f * s}, {1.3f * s, 5.0f * s, 0.12f * s});
        m.prism({x, y + 12.2f * s, z + side * 3.0f * s}, {1.3f * s, 0.8f * s, 0.12f * s}, 0);
        m.use("gold");
        m.beam({x - 0.9f * s, y + 17.6f * s, z + side * 3.05f * s}, {x + 0.9f * s, y + 17.6f * s, z + side * 3.05f * s},
               0.12f * s, 0.12f * s);
    }

    // Dormers on the hall roof, with glowing windows.
    for (float dx : {-4.6f, 4.6f})
        for (int sz : {-1, 1}) {
            V3 p{x + dx * s, y + 6.9f * s, z + sz * 2.3f * s};
            m.use("stone");
            m.box(p, {1.3f * s, 1.5f * s, 1.3f * s});
            m.prism(p + V3{0, 1.15f * s, 0}, {1.5f * s, 0.8f * s, 1.5f * s}, 0);
            m.use("glow");
            m.box(p + V3{0, -0.1f * s, sz * 0.67f * s}, {0.5f * s, 0.8f * s, 0.05f * s});
        }
}

// ---- bridges: a gate tower over the middle of each span ----
void bridgeTower(Mesh& m, float x0, float z0, float x1, float z1, float y) {
    float dx = x1 - x0, dz = z1 - z0, yaw = std::atan2(-dz, dx);
    V3 c{(x0 + x1) / 2, 0, (z0 + z1) / 2}, side = norm(V3{-dz, 0, dx});
    m.use("stone");
    for (int sgn : {-1, 1}) {  // piers either side of the deck
        V3 p = c + side * (2.4f * sgn);
        m.box({p.x, y + 3.5f, p.z}, {2.4f, 7.0f, 1.4f}, yaw);
    }
    m.box({c.x, y + 7.5f, c.z}, {2.6f, 2.0f, 6.2f}, yaw);   // chamber over the deck
    merlons(m, c - side * 3.0f, c + side * 3.0f, y + 8.5f, 0.6f, 2.4f);
    m.frustum({c.x, y + 8.5f, c.z}, 2.2f, 0, 6.0f, 4, PI / 4 - yaw);
    finial(m, {c.x, y + 14.5f, c.z}, 1.0f);
    m.use("glow");
    for (int sgn : {-1, 1}) {
        V3 d = norm(V3{dx, 0, dz}) * (1.32f * sgn);
        lancet(m, {c.x + d.x, y + 6.8f, c.z + d.z}, 0.6f, 1.0f, std::atan2(d.x, d.z));
    }
}

// ---- rim wall: string courses, merlons, gateways, torches, hanging lanterns ----

// ---- underside: rock strata ridges, glowing crystal clusters ----
void buildUndersideDetails(Mesh& m, Rand& U) {
    auto surf = [](float a) { return -2 - 18 * S * (1 - a * a); };
    m.use("rock");
    for (float a : {0.35f, 0.55f, 0.75f, 0.9f})
        m.torus({0, surf(a) - 0.3f, 0}, a * R, 1.3f * S, false, D(192), 6);
    m.use("crystal");
    for (int i = 0; i < D(80); ++i) {
        float a = std::sqrt(U(0.02f, 0.95f)), th = U(0, 2 * PI);
        V3 p{a * R * std::cos(th), surf(a) + 0.5f, a * R * std::sin(th)};
        int n = (int)U(3, 6.99f);
        for (int k = 0; k < n; ++k) {
            float l = U(3, 9), w = U(0.4f, 0.9f);
            m.beam(p, p + V3{U(-3, 3), -l, U(-3, 3)}, w, w);
        }
    }
}

// ---- dome: secondary ribs, crown, floating lanterns ----
void buildDomeDetails(Mesh& m, Rand& U) {
    const V3 inside{0, kDomeY0 + 1, 0};
    m.use("glassframe");  // finer secondary frame between the meridians
    for (int k = 0; k < 16; ++k) {
        float th = 2 * PI * (k + 0.5f) / 16, w = 0.0015f;
        for (int i = 4; i < 32; ++i) {  // stop short of the apex so the crown stays clean
            float a0 = i / 32.0f, a1 = (i + 1) / 32.0f;
            m.faceAway({m.vert(domePt(a0, th - w, 1.002f)), m.vert(domePt(a0, th + w, 1.002f)),
                        m.vert(domePt(a1, th + w, 1.002f)), m.vert(domePt(a1, th - w, 1.002f))}, inside);
        }
    }
    m.use("domerib");  // glowing crown rings resting on top of the glass
    m.torus({0, kDomeTop + 0.35f, 0}, 6.0f, 0.4f, false, 32, 6);
    m.torus({0, kDomeTop + 0.05f, 0}, 11.0f, 0.3f, false, 48, 6);
    for (int i = 0; i < D(80); ++i) {  // floating lanterns
        float r = U(14, 85) * S, th = U(0, 2 * PI), yy = U(35, 120);
        V3 p{r * std::cos(th), yy, r * std::sin(th)};
        m.use("glow");
        m.box(p, {0.6f, 0.8f, 0.6f}, th);
        m.use("gold");
        m.frustum(p + V3{0, 0.4f, 0}, 0.45f, 0, 0.5f, 4, th);
    }
}

// ---- plaza, obelisk and key ----
void buildPlazaDetails(Mesh& m) {
    m.use("stone");
    for (int k = 0; k < 8; ++k) {  // eight stairways: lanes, axis trails and jungle trails arrive here
        float a = k * PI / 4, c = std::cos(a), s = std::sin(a), yaw = -a;
        for (int st = 0; st < 4; ++st) {
            float d = 17.6f * kPS + st * 1.2f, topY = 5.0f - st * 0.4f;
            m.box({d * c, (topY + 2) / 2, d * s}, {1.3f, topY - 2, 5.0f}, yaw);
        }
    }
    for (int k = 0; k < 8; ++k) {  // braziers on the pillars
        float a = PI / 8 + k * PI / 4, px = 15.5f * kPS * std::cos(a), pz = 15.5f * kPS * std::sin(a);
        m.use("gold");
        m.torus({px, 13.6f, pz}, 0.6f, 0.1f, false, 12, 4);
        m.use("glow");
        m.frustum({px, 13.5f, pz}, 0.5f, 0, 1.4f, 6);
    }
    m.use("gold");  // orbiting rings and motes around the Key
    m.torus({0, kKeyY + 4.5f, 0}, 4.0f, 0.12f, false, 48, 5);
    m.torus({0, kKeyY + 4.5f, 0}, 4.6f, 0.1f, true, 48, 5);
    for (int k = 0; k < 12; ++k) {
        float a = k * PI / 6;
        m.box({7.4f * std::cos(a), kKeyY + 5.2f + 1.5f * std::sin(a * 3), 7.4f * std::sin(a)}, {0.3f, 0.3f, 0.3f}, a);
    }
}

// ---- villages: wells, lantern posts, fences ----


// ---- wilds: dead trees, boulders, ridge crystals ----
void buildWilds(Mesh& m, Rand& U) {
    for (int placed = 0, want = D(100); placed < want;) {
        float r = U(30, R - 8), th = U(0, 2 * PI), x = r * std::cos(th), z = r * std::sin(th);
        if (blocked(x, z) || !gTrunks.clear(x, z, 3.8f)) continue;
        gTrunks.add(x, z);
        float g = terrainY(x, z), h = U(5, 10);
        V3 b{x, g - 0.3f, z}, t{x + U(-1, 1), g + h, z + U(-1, 1)};
        m.use("trunk");
        m.beam(b, t, 0.45f, 0.45f);
        int nb = (int)U(3, 5.99f);
        for (int k = 0; k < nb; ++k) {
            float f = U(0.6f, 0.95f), a = U(0, 2 * PI), l = U(1.5f, 3.5f);  // branches above head height
            V3 p = b + (t - b) * f;
            m.beam(p, p + V3{l * std::cos(a), l * U(0.3f, 0.9f), l * std::sin(a)}, 0.2f, 0.2f);
        }
        ++placed;
    }
    m.use("rock");
    for (int placed = 0, want = D(260); placed < want;) {
        float r = U(22, R - 5), th = U(0, 2 * PI), x = r * std::cos(th), z = r * std::sin(th);
        if (blocked(x, z)) continue;
        m.sphere({x, terrainY(x, z), z}, U(0.6f, 1.8f), 5, 8, 0.35f, U, 0.7f);
        ++placed;
    }
    m.use("crystal");
    for (int placed = 0, want = D(50), tries = 0; placed < want && tries < 20000; ++tries) {
        float r = U(32, R - 16), th = U(0, 2 * PI), x = r * std::cos(th), z = r * std::sin(th);
        if (blocked(x, z) || pathClear(x, z) < 10 || !gTrunks.clear(x, z, 3.0f)) continue;
        V3 p{x, terrainY(x, z) - 0.3f, z};
        for (int k = 0, n = (int)U(3, 5.99f); k < n; ++k) {
            float w = U(0.3f, 0.6f);
            m.beam(p, p + V3{U(-1.2f, 1.2f), U(1.5f, 4.0f), U(-1.2f, 1.2f)}, w, w);
        }
        ++placed;
    }
}

// ---- space: planet ring, moon craters, comet, asteroid belt, flare stars ----
void buildSpaceDetails(Mesh& m, Rand& U) {
    V3 pc{-250, -90, 60};
    auto tilt = [&](V3 p) {  // tilt the ring plane
        float cx = std::cos(0.35f), sx = std::sin(0.35f), cz = std::cos(0.25f), sz = std::sin(0.25f);
        V3 q{p.x, p.y * cx - p.z * sx, p.y * sx + p.z * cx};
        return V3{q.x * cz - q.y * sz, q.x * sz + q.y * cz, q.z} + pc;
    };
    m.use("planetring");
    const float bands[3][2] = {{48, 56}, {57.5f, 66}, {67, 72}};
    for (auto& b : bands)
        for (int i = 0; i < D(96); ++i) {
            float a0 = 2 * PI * i / D(96), a1 = 2 * PI * (i + 1) / D(96);
            m.rawQuad(tilt({b[0] * std::cos(a0), 0, b[0] * std::sin(a0)}), tilt({b[1] * std::cos(a0), 0, b[1] * std::sin(a0)}),
                      tilt({b[1] * std::cos(a1), 0, b[1] * std::sin(a1)}), tilt({b[0] * std::cos(a1), 0, b[0] * std::sin(a1)}));
        }
    m.use("planet");  // craters on the moon
    V3 mc{-260, 110, -110};
    for (int i = 0; i < D(10); ++i) {
        float th = U(0, 2 * PI), cph = U(-1, 1), sph = std::sqrt(1 - cph * cph);
        V3 d{sph * std::cos(th), cph, sph * std::sin(th)};
        m.sphere(mc + d * 9.6f, U(1.0f, 2.4f), 6, 10, 0.1f, U, 0.6f);
    }
    // Comet with a two-layer tail.
    V3 head{170, 150, -280}, tdir = norm(V3{1, 0.35f, -0.4f});
    m.use("galaxycore");
    m.sphere(head, 2.2f, 8, 12, 0.15f, U);
    for (int k = 0; k < 14; ++k) {
        V3 p0 = head + tdir * (k * 9.0f), p1 = head + tdir * ((k + 1) * 9.0f);
        float w0 = 1.5f + k * 1.1f, w1 = w0 + 1.1f;
        V3 up{0, 1, 0}, sd = norm(cross(tdir, up));
        m.use(k < 6 ? "galaxyB" : "nebula");
        m.rawQuad(p0 + up * w0, p1 + up * w1, p1 - up * w1, p0 - up * w0);
        m.rawQuad(p0 + sd * w0, p1 + sd * w1, p1 - sd * w1, p0 - sd * w0);
    }
    m.use("asteroid");  // belt behind the island
    for (int i = 0; i < D(70); ++i) {
        float a = U(PI * 1.05f, PI * 1.95f), r = U(150, 195);
        m.sphere({r * std::cos(a), -30 + 25 * std::sin(a * 2) + U(-6, 6), r * std::sin(a)}, U(1.0f, 3.5f), 6, 9, 0.4f, U);
    }
    for (int i = 0; i < D(25); ++i) {  // bright flare stars
        float th = U(0, 2 * PI), c = U(-0.3f, 1), s = std::sqrt(1 - c * c);
        V3 p{650 * s * std::cos(th), 650 * c, 650 * s * std::sin(th)};
        float l = U(6, 14);
        m.use(U(0, 1) < 0.5f ? "star" : "starwarm");
        m.beam(p - V3{l, 0, 0}, p + V3{l, 0, 0}, 1.0f, 1.0f);
        m.beam(p - V3{0, l, 0}, p + V3{0, l, 0}, 1.0f, 1.0f);
    }
}


// ---- the Key's shield: a sphere of light and dark matter around the Key ----
// The Key is 10.4 m tall, so the shield (radius 6) sits just outside it.
void buildKeyShield(Mesh& m, Rand& U) {
    const V3 c{0, kKeyY + 5.2f, 0};
    const float r = 6.0f;
    m.use("shielddark");
    m.sphere(c, r - 0.35f, 24, 40, 0, U);   // dark inner shell
    m.use("shieldlight");
    m.sphere(c, r, 28, 48, 0, U);           // light outer shell
    m.torus(c, r + 0.05f, 0.07f, false, 64, 4);  // equator seam
    // Energy arcs crawling over the surface, alternating light and dark.
    for (int k = 0; k < 14; ++k) {
        m.use(k % 2 ? "shielddark" : "shieldlight");
        float th = U(0, 2 * PI), ph = U(0.3f, PI - 0.3f);
        float dth = U(-1.2f, 1.2f), dph = U(-0.8f, 0.8f);
        V3 prev{};
        for (int i = 0; i <= 8; ++i) {
            float t = i / 8.0f;
            float a = th + dth * t + U(-0.12f, 0.12f), b = std::min(PI - 0.1f, std::max(0.1f, ph + dph * t + U(-0.12f, 0.12f)));
            V3 p = c + V3{std::sin(b) * std::cos(a), std::cos(b), std::sin(b) * std::sin(a)} * (r + 0.12f);
            if (i > 0) m.beam(prev, p, 0.09f, 0.09f);
            prev = p;
        }
    }
}


// ---- Solis and Luna, circling the glass dome on a shared orbit ----
constexpr float kOrbitR = R + 10, kOrbitY = 105;
void buildSolisLuna(Mesh& m, Rand& U) {
    m.use("orbit");
    m.torus({0, kOrbitY, 0}, kOrbitR, 0.35f, false, D(480), 5);
    V3 sp = polar(kOrbitR, 30, kOrbitY), lp = polar(kOrbitR, 210, kOrbitY);
    m.use("solis");
    m.sphere(sp, 11, 16, 28, 0, U);
    m.use("solisrays");  // a corona of rays and a halo ring
    for (int k = 0; k < 16; ++k) {
        float a = k * 2 * PI / 16, l = k % 2 ? 6.0f : 9.0f;
        V3 d{std::cos(a), std::sin(a), 0};
        V3 dd = V3{d.x * 0.7f, d.y, d.x * 0.7f};
        m.beam(sp + norm(dd) * 12.0f, sp + norm(dd) * (12.0f + l), 0.6f, 0.6f);
    }
    m.ring(sp, {0, 1, 0}, 15.0f, 0.4f, 40, 5);
    m.use("luna");
    m.sphere(lp, 10, 16, 28, 0, U);
    m.use("lunadark");  // maria and craters
    for (int k = 0; k < 9; ++k) {
        float th = U(0, 2 * PI), cph = U(-0.9f, 0.9f), sph = std::sqrt(1 - cph * cph);
        V3 d{sph * std::cos(th), cph, sph * std::sin(th)};
        m.sphere(lp + d * 9.4f, U(1.2f, 2.6f), 5, 9, 0.1f, U, 0.5f);
    }
    m.use("lunahalo");
    m.ring(lp, {0, 1, 0}, 13.5f, 0.3f, 40, 5);
    m.ring(lp, {1, 0, 0}, 12.5f, 0.2f, 40, 5);
}

// =================================================== castles of seven ages ====
// Every castle is built in a local frame: u runs toward the plaza, v sideways.
struct Frame {
    V3 c, f, s;
    V3 at(float u, float v, float y = 0) const { return {c.x + f.x * u + s.x * v, y, c.z + f.z * u + s.z * v}; }
    float yaw() const { return std::atan2(-f.z, f.x); }   // Mesh::box yaw whose local X runs along f
    float ang() const { return std::atan2(f.z, f.x); }    // polar angle of f (frustum rotation)
};
Frame frameOf(const Castle& c) {
    V3 f = norm(V3{-c.x, 0, -c.z});
    return {{c.x, 0, c.z}, f, {-f.z, 0, f.x}};
}

// Rubble: a heap of fallen blocks around p.
void rubble(Mesh& m, V3 p, float spread, int n, float g) {
    Rand& U = *gR;
    m.use("rock");
    for (int k = 0; k < n; ++k) {
        float a = U(0, 2 * PI), d = U(0, spread);
        m.box({p.x + d * std::cos(a), g + U(0.0f, 0.6f), p.z + d * std::sin(a)}, {U(0.6f, 1.6f), U(0.5f, 1.1f), U(0.6f, 1.6f)}, U(0, PI));
    }
}

// A battle-worn stretch of wall: a battered, uneven top, missing merlons, the odd
// breach with rubble spilled on both sides, and soot where fire licked the stone.
void wornWall(Mesh& m, V3 a, V3 b, float g, float h, float t, float mer, const char* mat) {
    Rand& U = *gR;
    const float L = len(b - a);
    const int n = std::max(1, (int)(L / 2.6f));
    const V3 d = norm(b - a), o{-d.z, 0, d.x};
    const float yaw = std::atan2(-d.z, d.x);
    for (int i = 0; i < n; ++i) {
        V3 p0 = a + (b - a) * ((float)i / n), p1 = a + (b - a) * ((float)(i + 1) / n), mid = (p0 + p1) * 0.5f;
        float r = U(0, 1), hh = h;
        if (r < 0.07f) hh = h * U(0.4f, 0.6f);          // a breach
        else if (r < 0.38f) hh = h - U(0.6f, 3.2f);     // battered top
        m.use(mat);
        wallSeg(m, p0, p1, g - 2.5f, hh + 2.5f, t);
        if (mer > 0 && hh > h - 0.1f && U(0, 1) > 0.35f) merlons(m, p0, p1, g + hh, mer, t * 0.9f);
        if (hh < h * 0.65f)
            for (int sg : {-1, 1}) rubble(m, mid + o * (sg * (t / 2 + 2.0f)), 2.2f, 7, g);
        if (U(0, 1) < 0.3f) {
            m.use("scorch");
            float sg = U(0, 1) < 0.5f ? -1.0f : 1.0f, sh = U(2.0f, std::max(2.5f, hh - 1));
            m.box(mid + o * (sg * (t / 2 + 0.05f)) + V3{0, g + U(0.5f, std::max(0.6f, hh - sh)) + sh / 2, 0}, {L / n * U(0.6f, 1.0f), sh, 0.08f}, yaw);
        }
    }
}

// Curtain wall along a closed polygon. Wherever a lane or trail crosses it (or at a
// forced gate point) a gap is left and `gate(a, b)` builds the gatehouse there.
void curtain(Mesh& m, const std::vector<V3>& poly, float g, float h, float t, float mer,
             const std::vector<V3>& forced, const std::function<void(V3, V3)>& gate, const char* mat = "stone") {
    struct Smp { V3 p; bool gap; int edge; };
    std::vector<Smp> S;
    const int n = (int)poly.size();
    for (int e = 0; e < n; ++e) {
        V3 a = poly[e], b = poly[(e + 1) % n];
        int k = std::max(1, (int)(len(b - a) / 0.5f));
        for (int i = 0; i < k; ++i) {
            V3 p = a + (b - a) * ((float)i / k);
            bool gap = pathClear(p.x, p.z) < 1.5f;
            for (V3 q : forced) gap = gap || std::hypot(p.x - q.x, p.z - q.z) < 3.0f;
            S.push_back({p, gap, e});
        }
    }
    const int N = (int)S.size();
    int start = 0;
    while (start < N && S[start].gap) ++start;
    if (start == N) return;
    auto at = [&](int j) -> const Smp& { return S[(start + j) % N]; };
    for (int j = 0; j < N;) {
        if (at(j).gap) {
            int k = j;
            while (k < N && at(k).gap) ++k;
            gate(at(j).p, at(k).p);
            j = k;
            continue;
        }
        int k = j;
        while (k + 1 < N && !at(k + 1).gap && at(k + 1).edge == at(j).edge) ++k;
        V3 a = at(j).p, b = at(k + 1).p;
        m.use(mat);
        if (gWorn) wornWall(m, a, b, g, h, t, mer, mat);
        else {
            wallSeg(m, a, b, g - 2.5f, h + 2.5f, t);
            if (mer > 0) merlons(m, a, b, g + h, mer, t * 0.9f);
        }
        j = k + 1;
    }
}

// Round tower; cap 0 = crenellated, 1 = conical roof, 2 = tall tented roof.
void roundTower(Mesh& m, V3 p, float r, float g, float h, int cap, const char* mat = "stone") {
    bool broken = false;
    if (gWorn) {  // battle damage: some tops shot away, crenels missing, soot, rubble below
        Rand& U = *gR;
        if (U(0, 1) < 0.35f) { h -= U(2.0f, 5.0f); broken = true; cap = 0; }
        m.use("scorch");
        float a = U(0, 2 * PI);
        m.box({p.x + (r + 0.04f) * std::cos(a), g + h * 0.5f, p.z + (r + 0.04f) * std::sin(a)}, {0.08f, h * 0.5f, r * 0.9f}, -a);
        if (broken) rubble(m, {p.x + (r + 2) * std::cos(a + 1), 0, p.z + (r + 2) * std::sin(a + 1)}, 2.5f, 8, g);
    }
    m.use(mat);
    m.frustum({p.x, g - 2.5f, p.z}, r * 1.08f, r, h + 2.5f, 14);
    float top = g + h;
    if (broken) {  // a jagged, broken crown
        Rand& U = *gR;
        for (int k = 0; k < 7; ++k) {
            float a = k * 2 * PI / 7 + U(-0.2f, 0.2f), hh = U(0.3f, 2.4f);
            m.box({p.x + (r - 0.5f) * std::cos(a), top + hh / 2, p.z + (r - 0.5f) * std::sin(a)}, {1.0f, hh, 1.6f}, -a);
        }
        return;
    }
    if (cap == 0) {
        for (int k = 0; k < 10; ++k) {
            if (gWorn && (*gR)(0, 1) < 0.35f) continue;
            float a = k * 2 * PI / 10;
            m.box({p.x + (r - 0.35f) * std::cos(a), top + 0.55f, p.z + (r - 0.35f) * std::sin(a)}, {0.6f, 1.1f, 0.9f}, -a);
        }
    } else if (cap == 1) {
        m.use("roof");
        m.frustum({p.x, top, p.z}, r * 1.15f, 0, r * 2.2f, 14);
    } else {
        m.use("rooftile");
        m.frustum({p.x, top, p.z}, r * 1.1f, 0, r * 3.2f, 8);
        finial(m, {p.x, top + r * 3.2f, p.z}, 0.8f);
    }
}

void squareTower(Mesh& m, V3 p, float half, float g, float h, float yaw, int cap, const char* mat = "stone") {
    m.use(mat);
    m.box({p.x, g - 2.5f + (h + 2.5f) / 2, p.z}, {2 * half, h + 2.5f, 2 * half}, yaw);
    if (cap == 0) {
        V3 a{std::cos(yaw), 0, -std::sin(yaw)}, b{std::sin(yaw), 0, std::cos(yaw)};
        for (int sg : {-1, 1}) {
            merlons(m, p + a * (half - 0.3f) * sg + b * -half, p + a * (half - 0.3f) * sg + b * half, g + h, 0.6f, 0.5f);
            merlons(m, p + b * (half - 0.3f) * sg + a * -half, p + b * (half - 0.3f) * sg + a * half, g + h, 0.6f, 0.5f);
        }
    } else {
        m.use(cap == 1 ? "roof" : "rooftile");
        m.frustum({p.x, g + h, p.z}, half * 1.55f, 0, half * (cap == 1 ? 2.0f : 3.4f), 4, PI / 4 - yaw);
        if (cap == 2) finial(m, {p.x, g + h + half * 3.4f, p.z}, 0.8f);
    }
}

void glowSlit(Mesh& m, V3 p, V3 out, float y, float w, float h) {  // a lit window facing `out`
    m.use("glow");
    lancet(m, {p.x + out.x * 0.05f, y, p.z + out.z * 0.05f}, w, h, std::atan2(out.x, out.z));
}


// ---- the rim: a stone curtain wall around the whole arena ----
// Ashlar wall 13 m deep from footing to wall-walk, a battered plinth on the outer
// face, a moulded string course, crenellated parapets on both edges, buttresses
// every 4 segments, a round watchtower every 16 (alternating crenellated tops and
// conical slate roofs), and iron-bracketed torches along the inner face. Where a
// river slips under the wall it passes through a stone arch with an iron grate.
bool nearCulvert(float th, float tol) {
    for (const auto& L2 : gStreams) {
        float e = std::atan2(L2.back().z, L2.back().x);
        if (std::fabs(std::remainder(th - e, 2 * PI)) < tol) return true;
    }
    return false;
}

void buildRimWall(Mesh& m, Rand& U) {
    const int N = kRimN;
    const float L = 2 * PI * (R + 0.5f) / N * 1.03f;
    auto at = [](float th, float r, float y) { return V3{r * std::cos(th), y, r * std::sin(th)}; };
    for (int i = 0; i < N; ++i) {
        float th = 2 * PI * i / N, th0 = 2 * PI * (i - 0.5f) / N, th1 = 2 * PI * (i + 0.5f) / N;
        float c = std::cos(th), s = std::sin(th), yaw = std::atan2(-c, -s);  // long axis tangent
        m.use("stone");
        m.box(at(th, R + 0.5f, 0.5f), {L, 13.0f, 3.2f}, yaw);                   // the wall, -6 .. 7
        m.box(at(th, R + 2.4f, -3.0f), {L, 6.0f, 1.2f}, yaw);                   // battered plinth
        m.box(at(th, R + 2.0f, 0.2f), {L, 0.6f, 0.6f}, yaw);                    // plinth cap
        m.use("rock");
        m.box(at(th, R + 0.5f, 4.6f), {L, 0.45f, 3.9f}, yaw);                   // string course
        m.box(at(th, R + 0.5f, 7.15f), {L, 0.3f, 3.5f}, yaw);                   // wall-walk coping
        m.use("stone");
        merlons(m, at(th0, R + 1.75f, 0), at(th1, R + 1.75f, 0), 7.3f, 1.0f, 0.7f);   // outer parapet
        merlons(m, at(th0, R - 0.75f, 0), at(th1, R - 0.75f, 0), 7.3f, 0.7f, 0.5f);   // low inner parapet
        if (i % 4 == 2 && !nearCulvert(th, 0.05f)) {                              // buttress, stepped top
            m.box(at(th, R + 3.4f, -1.0f), {1.8f, 12.0f, 1.6f}, yaw);
            m.box(at(th, R + 2.9f, 5.6f), {1.8f, 1.4f, 1.0f}, yaw);
        }
        if (i % 8 == 4) {  // spires of rock hanging under the rim
            m.use("rock");
            m.frustum(at(th, R + 0.5f, -45), 0, 2.6f, 42, 6);
        }
        if (i % 8 == 0 && !nearCulvert(th, 0.04f)) {  // torch on the inner face
            V3 p = at(th, R - 1.35f, 3.6f), in{-c, 0, -s};
            m.use("iron");
            m.beam(at(th, R - 1.1f, 3.3f), p + in * 0.25f, 0.12f, 0.12f);
            m.frustum(p + in * 0.25f, 0.12f, 0.28f, 0.5f, 6);
            m.use("glow");
            m.frustum(p + in * 0.25f + V3{0, 0.5f, 0}, 0.22f, 0, 0.7f, 6);
        }
    }
    // watchtowers every 16 segments (about 82 m apart), set half outside the wall
    const int towers = N / 16;
    for (int k = 0; k < towers; ++k) {
        float th = 2 * PI * (k + 0.5f) / towers;
        if (nearCulvert(th, 0.06f)) th += 0.08f;
        V3 p = at(th, R + 3.0f, 0);
        roundTower(m, p, 4.2f, -6.0f, 18.5f, k % 2);     // footing at -6, top at 12.5
        m.use("rock");
        m.torus({p.x, 7.3f, p.z}, 4.35f, 0.25f, false, 20, 4);   // string course carried round
        for (int j = 0; j < 4; ++j) {                    // arrow slits facing outward and along the wall
            float a = th + (j - 1.5f) * 0.55f;
            V3 out{std::cos(a), 0, std::sin(a)};
            glowSlit(m, p + out * 4.15f, out, 9.5f, 0.25f, 1.6f);
        }
    }
}

// ---- West base: concentric castle (after Beaumaris, Wales, begun 1295) ----
void buildConcentric(Mesh& m, const Castle& c) {
    Frame F = frameOf(c);
    const float g = 4.5f;
    std::vector<V3> outer, inner;
    for (int k = 0; k < 8; ++k) {  // outer curtain: an octagon whose flat faces meet the lanes
        float a = PI / 8 + k * PI / 4;
        outer.push_back(F.at(38 * std::cos(a), 38 * std::sin(a)));
    }
    curtain(m, outer, g, 11, 2.6f, 0.9f, {}, [&](V3 a, V3 b) {   // outer gate: twin round towers
        roundTower(m, a, 3.4f, g, 16, 0);
        roundTower(m, b, 3.4f, g, 16, 0);
        m.use("stone");
        m.beam(a + V3{0, g + 13.5f, 0}, b + V3{0, g + 13.5f, 0}, 3.2f, 3.0f);
    });
    for (V3 v : outer) roundTower(m, v, 3.6f, g, 16, 0);
    for (int sv : {-1, 1}) for (int su : {-1, 1}) inner.push_back(F.at(20.0f * su * sv, 20.0f * sv));
    curtain(m, inner, g, 19, 3.2f, 1.2f, {}, [&](V3 a, V3 b) {  // great twin-towered gatehouses
        roundTower(m, a, 4.6f, g, 25, 0);
        roundTower(m, b, 4.6f, g, 25, 0);
        m.use("stone");
        m.beam(a + V3{0, g + 20.0f, 0}, b + V3{0, g + 20.0f, 0}, 8.0f, 8.0f);
        V3 d = norm(b - a), o{d.z, 0, -d.x};
        for (int sg : {-1, 1}) glowSlit(m, (a + b) * 0.5f + o * (sg * 4.05f), o * (float)sg, g + 18, 1.0f, 2.4f);
    });
    for (V3 v : inner) {
        roundTower(m, v, 5.5f, g, 27, 0);
        V3 out = norm(v - F.c);
        glowSlit(m, v + out * 5.55f, out, g + 16, 0.9f, 2.8f);
    }
    V3 back = F.at(-20, 0);  // D-tower on the rim side, the only side without a gate
    roundTower(m, back, 4.4f, g, 24, 0);
    m.use("stone");  // great hall against the rim-side wall
    m.box(F.at(-15, 0, g + 5.0f), {6, 10, 22}, F.yaw());
    m.use("roof");
    m.prism(F.at(-15, 0, g + 11.2f), {7, 2.6f, 23}, F.yaw());
    for (int k = -2; k <= 2; ++k) glowSlit(m, F.at(-11.95f, k * 4.0f), F.f, g + 3.0f, 1.0f, 3.2f);
    rubble(m, F.at(10, 30), 4, 10, g);   // siege debris in the outer ward
    rubble(m, F.at(-28, -18), 4, 10, g);
}

// ---- East base: bastion fort (after the Castillo de San Marcos, Florida, 1672-95) ----
void buildBastionFort(Mesh& m, const Castle& c) {
    Frame F = frameOf(c);
    const float g = 4.5f, h = 18;
    std::vector<V3> star;
    std::vector<V3> salients;
    for (int cu : {-1, 1})
        for (int cv : {-1, 1}) {  // an arrowhead bastion at each corner of the square
            float pts[5][2] = {{h, h - 7}, {h + 5, h - 7}, {h + 10, h + 10}, {h - 7, h + 5}, {h - 7, h}};
            for (auto& q : pts) star.push_back(F.at(cu * q[0], cv * q[1]));
            salients.push_back(F.at(cu * (h + 10), cv * (h + 10)));
        }
    std::sort(star.begin(), star.end(), [&](V3 a, V3 b) {  // the outline is star-shaped about its centre
        return std::atan2(a.z - F.c.z, a.x - F.c.x) < std::atan2(b.z - F.c.z, b.x - F.c.x);
    });
    curtain(m, star, g, 14, 5.0f, 1.1f, {}, [&](V3 a, V3 b) {  // gate: massive piers and a lintel
        squareTower(m, a, 2.0f, g, 17, std::atan2(-(b - a).z, (b - a).x), 0);
        squareTower(m, b, 2.0f, g, 17, std::atan2(-(b - a).z, (b - a).x), 0);
        m.use("stone");
        m.beam(a + V3{0, g + 14.0f, 0}, b + V3{0, g + 14.0f, 0}, 5.2f, 3.0f);
    });
    for (V3 p : salients) {  // garitas: round sentry turrets on every bastion point
        V3 in = norm(F.c - p);
        V3 q = p + in * 2.2f;
        if ((*gR)(0, 1) < 0.25f) { rubble(m, p - in * 3.0f, 2.5f, 8, g); continue; }   // one shot away
        m.use("stone");
        m.frustum({q.x, g + 14, q.z}, 1.4f, 1.4f, 3.4f, 12);
        m.frustum({q.x, g + 17.4f, q.z}, 1.6f, 0, 1.8f, 12);   // domed cap
    }
    m.use("stone");  // chapel and bell tower against the rim-side curtain
    m.box(F.at(-13, 0, g + 4.5f), {6, 9, 14}, F.yaw());
    m.use("tile");
    m.prism(F.at(-13, 0, g + 10.1f), {7, 2.4f, 15}, F.yaw());
    squareTower(m, F.at(-13, 9.5f), 2.1f, g, 26, F.yaw(), 1);
    for (int k = -1; k <= 1; ++k) glowSlit(m, F.at(-9.95f, k * 4.0f), F.f, g + 2.4f, 1.0f, 3.0f);
    rubble(m, F.at(8, 13), 3, 9, g);   // fallen masonry in the parade ground
    rubble(m, F.at(6, -14), 3, 9, g);
}

// ---- Roman castrum (2nd century): a playing-card fort with four gates ----
void buildCastrum(Mesh& m, const Castle& c) {
    Frame F = frameOf(c);
    const float g = 5.0f, hu = 17, hv = 13, rc = 4;
    std::vector<V3> poly;
    const float cs[4][2] = {{1, 1}, {-1, 1}, {-1, -1}, {1, -1}};
    for (int k = 0; k < 4; ++k)
        for (int i = 0; i <= 4; ++i) {  // rounded corners
            float a = (k * 90.0f + i * 22.5f) * PI / 180;
            poly.push_back(F.at(cs[k][0] * (hu - rc) + rc * std::cos(a), cs[k][1] * (hv - rc) + rc * std::sin(a)));
        }
    std::vector<V3> gates = {F.at(hu, 0), F.at(-hu, 0), F.at(0, hv), F.at(0, -hv)};
    curtain(m, poly, g, 5, 1.4f, 0.7f, gates, [&](V3 a, V3 b) {
        float yaw = std::atan2(-(b - a).z, (b - a).x);
        squareTower(m, a, 1.6f, g, 8, yaw, 0);
        squareTower(m, b, 1.6f, g, 8, yaw, 0);
        m.use("stone");
        m.beam(a + V3{0, g + 6.0f, 0}, b + V3{0, g + 6.0f, 0}, 1.8f, 1.6f);
    });
    for (int su : {-1, 1})  // interval towers along the long sides
        for (int sv : {-1, 1}) squareTower(m, F.at(su * 8.5f, sv * (hv - 1.0f)), 1.5f, g, 7, F.yaw(), 0);
    // principia (headquarters) around a courtyard, at the crossing of the two roads
    m.use("stone");
    for (int sg : {-1, 1}) {
        m.box(F.at(sg * 4.0f, 0, g + 2), {1.6f, 4, 9}, F.yaw());
        m.box(F.at(0, sg * 4.0f, g + 2), {9, 4, 1.6f}, F.yaw());
    }
    m.use("tile");
    m.prism(F.at(-4.0f, 0, g + 4.6f), {2.4f, 1.2f, 10}, F.yaw());
    // barracks blocks in the four quarters
    for (int su : {-1, 1})
        for (int sv : {-1, 1}) {
            m.use("stone");
            m.box(F.at(su * 11.0f, sv * 7.0f, g + 1.5f), {9, 3, 4}, F.yaw());
            m.use("tile");
            m.prism(F.at(su * 11.0f, sv * 7.0f, g + 3.6f), {4.6f, 1.2f, 9.6f}, F.yaw() + PI / 2);
            glowSlit(m, F.at(su * 11.0f, sv * 4.95f), F.s * (float)-sv, g + 0.6f, 0.6f, 1.2f);
        }
}

// ---- Japanese castle (17th century, after Himeji): a tiered keep on a battered stone base ----
void buildJapanese(Mesh& m, const Castle& c) {
    Frame F = frameOf(c);
    const float g = 5.0f, R2 = std::sqrt(2.0f), rot = F.ang() + PI / 4;
    std::vector<V3> sq;
    for (int sv : {-1, 1}) for (int su : {-1, 1}) sq.push_back(F.at(14.0f * su * sv, 14.0f * sv));
    curtain(m, sq, g, 3.5f, 1.6f, 0, {F.at(14, 0)}, [&](V3 a, V3 b) {  // gate with a roofed gate tower
        float yaw = std::atan2(-(b - a).z, (b - a).x);
        squareTower(m, a, 1.5f, g, 5, yaw, 1);
        squareTower(m, b, 1.5f, g, 5, yaw, 1);
        m.use("plaster");
        m.beam(a + V3{0, g + 4.4f, 0}, b + V3{0, g + 4.4f, 0}, 3.0f, 2.2f);
    });
    m.use("roof");  // tiled coping along the walls
    for (size_t i = 0; i < sq.size(); ++i) {
        V3 a = sq[i], b = sq[(i + 1) % sq.size()];
        V3 d = norm(b - a);
        if (pathClear(((a + b) * 0.5f).x, ((a + b) * 0.5f).z) < 1.5f) continue;
        m.prism((a + b) * 0.5f + V3{0, g + 3.9f, 0}, {2.2f, 0.8f, len(b - a) * 0.97f}, std::atan2(-d.z, d.x) + PI / 2);
    }
    // ishigaki: the battered stone base
    V3 k = F.at(-2, 0);
    m.use("stone");
    m.frustum({k.x, g - 1, k.z}, 9.5f * R2, 7.5f * R2, 8, 4, rot);
    // the tenshu: five tiers of white walls under flared roofs
    float y = g + 7;
    for (int t = 0; t < 5; ++t) {
        float half = 6.4f - 1.05f * t, ht = t == 0 ? 4.2f : 3.2f;
        m.use("plaster");
        m.frustum({k.x, y, k.z}, half * R2, half * R2, ht, 4, rot);
        m.use("roof");
        m.frustum({k.x, y + ht, k.z}, (half + 1.7f) * R2, (half - 0.2f) * R2, 1.1f, 4, rot);
        for (int sg : {-1, 1})  // lit windows
            glowSlit(m, k + F.f * (sg * (half + 0.05f)) + V3{0, 0, 0}, F.f * (float)sg, y + ht * 0.35f, 0.9f, 1.0f);
        if (t == 1 || t == 3)  // chidori gables
            for (int sg : {-1, 1}) m.prism(k + F.f * (sg * half) + V3{0, y + ht + 1.3f, 0}, {2.6f, 1.6f, 4.0f}, F.yaw() + PI / 2);
        y += ht + 1.1f;
    }
    m.use("roof");
    m.frustum({k.x, y, k.z}, 2.6f * R2, 0, 2.6f, 4, rot);
    m.use("gold");  // shachihoko on the ridge
    for (int sg : {-1, 1}) m.box(k + F.s * (sg * 1.4f) + V3{0, y + 1.6f, 0}, {0.4f, 1.0f, 0.4f}, F.yaw());
    // two-tier corner turrets (yagura) at the rear corners
    for (int sv : {-1, 1}) {
        V3 q = F.at(-11.5f, sv * 11.5f);
        m.use("plaster");
        m.frustum({q.x, g - 0.5f, q.z}, 2.6f * R2, 2.6f * R2, 5.5f, 4, rot);
        m.use("roof");
        m.frustum({q.x, g + 5, q.z}, 3.6f * R2, 0.6f * R2, 2.6f, 4, rot);
    }
}

// ---- Norman motte and keep (11th century): a stone keep on an earth mound, with a bailey ----
void buildNorman(Mesh& m, const Castle& c) {
    Frame F = frameOf(c);
    const float g = 5.0f;
    std::vector<V3> bailey;
    for (int k = 0; k < 28; ++k) {  // oval bailey wall toward the plaza
        float a = k * 2 * PI / 28;
        bailey.push_back(F.at(4 + 12 * std::cos(a), 15 * std::sin(a)));
    }
    curtain(m, bailey, g, 5, 1.3f, 0.7f, {}, [&](V3 a, V3 b) {
        float yaw = std::atan2(-(b - a).z, (b - a).x);
        squareTower(m, a, 1.4f, g, 7.5f, yaw, 0);
        squareTower(m, b, 1.4f, g, 7.5f, yaw, 0);
        m.use("stone");
        m.beam(a + V3{0, g + 5.8f, 0}, b + V3{0, g + 5.8f, 0}, 1.6f, 1.6f);
    });
    // the motte at the back, and the square keep on top (after Castle Rising, c. 1138)
    V3 mt = F.at(-8, 0);
    m.use("earth");
    m.frustum({mt.x, g - 1, mt.z}, 8.5f, 4.8f, 8, 20);
    const float top = g + 7;
    squareTower(m, mt, 3.8f, top, 13, F.yaw(), 0);
    for (int su : {-1, 1})
        for (int sv : {-1, 1}) squareTower(m, mt + F.f * (su * 3.6f) + F.s * (sv * 3.6f), 1.0f, top, 15, F.yaw(), 0);
    for (int sg : {-1, 1}) {
        glowSlit(m, mt + F.f * (sg * 3.85f), F.f * (float)sg, top + 6, 0.8f, 2.0f);
        glowSlit(m, mt + F.s * (sg * 3.85f), F.s * (float)sg, top + 8, 0.8f, 2.0f);
    }
    // a timber stair up the motte from the bailey
    m.use("trunk");
    m.beam(F.at(10.5f, 0, g + 0.2f), F.at(-3.5f, 0, top + 0.2f), 2.4f, 0.4f);
    // hall in the bailey
    m.use("stone");
    m.box(F.at(12, 0, g + 2), {4.5f, 4, 9}, F.yaw());
    m.use("roof");
    m.prism(F.at(12, 0, g + 4.9f), {5.2f, 1.8f, 9.6f}, F.yaw());
}

// ---- Kremlin-style fort (late 15th century): red brick, tented towers, a cathedral ----
void buildKremlin(Mesh& m, const Castle& c) {
    Frame F = frameOf(c);
    const float g = 5.0f;
    std::vector<V3> tri = {F.at(17, 0), F.at(-8.5f, -14.7f), F.at(-8.5f, 14.7f)};
    curtain(m, tri, g, 8, 2.0f, 0, {}, [&](V3 a, V3 b) {  // a tall gate tower spans each gateway
        V3 mid = (a + b) * 0.5f;
        float yaw = std::atan2(-(b - a).z, (b - a).x), side = len(b - a) + 2.4f;
        squareTower(m, a, 1.2f, g, 8, yaw, 0, "brick");
        squareTower(m, b, 1.2f, g, 8, yaw, 0, "brick");
        m.use("brick");
        m.box(mid + V3{0, g + 12.5f, 0}, {side, 9, side}, yaw);
        m.frustum(mid + V3{0, g + 17, 0}, side * 0.5f, side * 0.42f, 4, 8, PI / 8);
        m.use("rooftile");
        m.frustum(mid + V3{0, g + 21, 0}, side * 0.45f, 0, side * 1.4f, 8, PI / 8);
        finial(m, mid + V3{0, g + 21 + side * 1.4f, 0}, 1.0f);
        m.use("glow");
        m.box(mid + V3{0, g + 13, 0}, {side + 0.1f, 1.6f, 1.0f}, yaw);   // lit clock-face band
    }, "brick");
    for (size_t i = 0; i < tri.size(); ++i) {  // swallowtail merlons
        V3 a = tri[i], b = tri[(i + 1) % tri.size()];
        int n = (int)(len(b - a) / 1.6f);
        for (int k = 0; k < n; ++k) {
            V3 p = a + (b - a) * ((k + 0.5f) / n);
            if (pathClear(p.x, p.z) < 2.5f) continue;
            V3 d = norm(b - a);
            float yaw = std::atan2(-d.z, d.x);
            m.use("brick");
            for (int sg : {-1, 1}) m.prism(p + d * (sg * 0.3f) + V3{0, g + 8.6f, 0}, {0.5f, 1.2f, 1.6f}, yaw);
        }
    }
    for (V3 v : tri) roundTower(m, v, 3.0f, g, 13, 2, "brick");
    // cathedral with five gilded onion domes (after the Cathedral of the Dormition)
    V3 k = F.at(-3, 0);
    m.use("plaster");
    m.box(k + V3{0, g + 4, 0}, {8, 8, 9}, F.yaw());
    const float dp[5][2] = {{0, 0}, {2.4f, 2.6f}, {2.4f, -2.6f}, {-2.4f, 2.6f}, {-2.4f, -2.6f}};
    for (auto& d : dp) {
        V3 q = k + F.f * d[0] + F.s * d[1];
        float big = d[0] == 0 ? 1.3f : 1.0f;
        m.use("plaster");
        m.frustum({q.x, g + 8, q.z}, 1.0f * big, 1.0f * big, 2.2f * big, 12);
        m.use("gold");
        m.frustum({q.x, g + 8 + 2.2f * big, q.z}, 1.0f * big, 1.5f * big, 0.9f * big, 12);
        m.frustum({q.x, g + 8 + 3.1f * big, q.z}, 1.5f * big, 0, 2.0f * big, 12);
        finial(m, {q.x, g + 8 + 5.1f * big, q.z}, 0.7f);
    }
}

// ---- Victorian gas lamps along some of the trails ----
// A cast-iron post with a fluted column, a ladder bar and a glass lantern.
void victorianLamp(Mesh& m, V3 p, float yaw) {
    float g = terrainY(p.x, p.z);
    m.use("iron");
    m.frustum({p.x, g - 0.3f, p.z}, 0.4f, 0.3f, 0.8f, 8);       // plinth
    m.frustum({p.x, g + 0.5f, p.z}, 0.16f, 0.11f, 3.4f, 8);      // fluted column
    m.torus({p.x, g + 1.2f, p.z}, 0.17f, 0.05f, false, 10, 4);
    m.torus({p.x, g + 3.85f, p.z}, 0.15f, 0.05f, false, 10, 4);
    V3 ax{std::cos(yaw), 0, -std::sin(yaw)};
    m.beam(p + ax * -0.55f + V3{0, g + 3.7f, 0}, p + ax * 0.55f + V3{0, g + 3.7f, 0}, 0.06f, 0.06f);   // ladder bar
    m.frustum({p.x, g + 3.9f, p.z}, 0.22f, 0.32f, 0.16f, 4, PI / 4 - yaw);
    m.use("gaslight");
    m.box({p.x, g + 4.45f, p.z}, {0.44f, 0.78f, 0.44f}, yaw);
    m.use("iron");
    m.frustum({p.x, g + 4.84f, p.z}, 0.38f, 0.04f, 0.5f, 4, PI / 4 - yaw);
    m.frustum({p.x, g + 5.3f, p.z}, 0.05f, 0, 0.3f, 6);
}

void buildLamps(Mesh& m) {
    for (size_t t = 0; t < gTrails.size(); ++t) {
        // lit: the plaza approaches, the axis paths, castle gates and the axis trails;
        // the stealth flanks and outer ambush loops stay dark
        int k = (int)t % 8;
        bool lit = t >= 32 || k == 0 || k == 2 || k == 4 || k == 7;
        if (!lit) continue;
        const auto& T = gTrails[t];
        float run = 8;
        int side = 1;
        for (size_t i = 1; i + 1 < T.size(); ++i) {
            run += len(T[i] - T[i - 1]);
            if (run < 16) continue;
            V3 d = norm(T[i + 1] - T[i - 1]);
            float off = side * (kTrailW / 2 + 1.0f);
            V3 q{T[i].x - d.z * off, 0, T[i].z + d.x * off};
            bool bad = laneDist(q.x, q.z) < kLaneW / 2 + 2 || riverDist(q.x, q.z) < kRiverW / 2 + 2 ||
                       inLake(q.x, q.z, 2) || std::hypot(q.x, q.z) < kPlazaR + 2;
            for (const Castle& c : gCastles) bad = bad || std::hypot(q.x - c.x, q.z - c.z) < c.r + 1;
            if (bad) continue;
            victorianLamp(m, q, std::atan2(-d.z, d.x));
            run = 0;
            side = -side;
        }
    }
}

// ---- villages: the old human quarters beside each castle ----
void planVillages(Rand& U) {
    for (const Castle& c : gCastles) {
        if (c.type == CONCENTRIC || c.type == BASTION) continue;
        int placed = 0;
        for (int t = 0; t < 800 && placed < 7; ++t) {
            float a = U(0, 2 * PI), d = c.r + U(6, 22), x = c.x + d * std::cos(a), z = c.z + d * std::sin(a);
            if (blocked(x, z, 1.5f)) continue;
            bool ok = true;
            for (const Site& h : gHouses) ok = ok && std::hypot(x - h.x, z - h.z) > 8.5f;
            if (!ok) continue;
            gHouses.push_back({x, z, std::atan2(c.z - z, c.x - x)});
            ++placed;
        }
    }
}

void buildVillages(Mesh& m) {
    for (size_t i = 0; i < gHouses.size(); ++i) {
        const Site& h = gHouses[i];
        float g = terrainY(h.x, h.z), yaw = -h.size;
        V3 dir{std::cos(h.size), 0, std::sin(h.size)}, side{-dir.z, 0, dir.x};
        bool longhouse = i % 3 == 0;
        float L = longhouse ? 8.5f : 4.6f, W = 4.0f, Ht = longhouse ? 2.8f : 3.2f;
        m.use("stone");
        m.box({h.x, g + Ht / 2 - 0.3f, h.z}, {W, Ht + 0.6f, L}, yaw);
        m.use("roof");
        m.prism({h.x, g + Ht + 0.9f, h.z}, {W + 0.8f, 2.0f, L + 0.6f}, yaw);
        m.use("stone");  // chimney
        V3 ch = V3{h.x, 0, h.z} + side * (L * 0.3f);
        m.box({ch.x, g + Ht + 1.5f, ch.z}, {0.7f, 2.0f, 0.7f}, yaw);
        m.use("glow");  // lit door and window facing the castle
        V3 d = V3{h.x, 0, h.z} + dir * (W / 2 + 0.05f);
        m.box({d.x, g + 0.9f, d.z}, {0.1f, 1.8f, 0.9f}, yaw);
        V3 w = d + side * (L * 0.28f);
        m.box({w.x, g + 1.6f, w.z}, {0.1f, 0.7f, 0.6f}, yaw);
    }
}

void buildCastles(Mesh& m) {
    for (const Castle& c : gCastles) {
        switch (c.type) {
            case CONCENTRIC: gWorn = true; buildConcentric(m, c); gWorn = false; break;
            case BASTION:    gWorn = true; buildBastionFort(m, c); gWorn = false; break;
            case CASTRUM:    buildCastrum(m, c); break;
            case JAPANESE:   buildJapanese(m, c); break;
            case NORMAN:     buildNorman(m, c); break;
            case KREMLIN:    buildKremlin(m, c); break;
            case GOTHIC: {
                Site st{c.x, c.z, 1.1f};
                castle(m, st);
                castleDetails(m, st);
                break;
            }
        }
    }
}

}  // namespace

#include "quake_export.inc"   // the FTEQW / Quake 3 export (needs the whole generator above it)

int main(int argc, char** argv) {
    std::string base = "lux_arena";
    std::string quakeDir;
    for (int i = 1; i < argc; ++i) {
        if (!std::strcmp(argv[i], "--seed") && i + 1 < argc) gSeed = (unsigned)std::strtoul(argv[++i], nullptr, 10);
        else if (!std::strcmp(argv[i], "--detail") && i + 1 < argc) {
            std::string d = argv[++i];
            gDetail = d == "low" ? 0.6f : d == "high" ? 1.6f : 1.0f;
        } else if (!std::strcmp(argv[i], "--quake") && i + 1 < argc) {
            quakeDir = argv[++i];
            gForest = 0.3f;
        } else if (!std::strcmp(argv[i], "--help")) {
            std::printf("usage: %s [--seed N] [--detail low|medium|high] [--quake gamedir] [output_basename]\n", argv[0]);
            return 0;
        } else base = argv[i];
    }
    Rand U;
    Mesh m;
    gR = &U;

    planLayout();
    buildField();
    planVillages(U);

    buildTerrain(m);
    gStoneAlias = "rimstone";   // culverts in the rim wall
    buildWater(m);
    gStoneAlias = "plazastone";
    buildLanes(m);
    buildSpawns(m);
    gStoneAlias = "";
    buildUnderside(m, U);
    gStoneAlias = "rimstone";
    buildRimWall(m, U);
    gStoneAlias = "";
    buildDome(m, U);
    gStoneAlias = "plazastone";
    buildObeliskAndKey(m, U);
    gStoneAlias = "";
    buildCastles(m);
    const float bz0 = kLakeZ + kLakeR + 8.0f, bz1 = kLakeZ - kLakeR - 8.0f;  // bridge over the north lake
    gStoneAlias = "plazastone";
    bridge(m, 0, bz0, 0, bz1, 4.4f);
    bridgeTower(m, 0, bz0, 0, bz1, 4.4f);
    gStoneAlias = "housestone";
    buildVillages(m);
    gStoneAlias = "";
    buildLamps(m);
    buildForestAndRocks(m, U);
    if (quakeDir.empty()) buildSolisLuna(m, U);   // Solis and Luna come later in the Quake edition

    // detail pass
    buildUndersideDetails(m, U);
    buildDomeDetails(m, U);
    gStoneAlias = "plazastone";
    buildPlazaDetails(m);
    gStoneAlias = "";
    buildWilds(m, U);
    buildKeyShield(m, U);

    // The sky scales with the arena so the planets and galaxies keep their distance.
    if (!quakeDir.empty()) {   // the Quake edition draws the far sky with a shader
        if (!m.saveQuake(quakeDir)) {
            std::fprintf(stderr, "Could not write the map into %s\n", quakeDir.c_str());
            return 1;
        }
        std::printf("Wrote %s/maps/luxarena.map  (%zu vertices, %zu faces before export)\n", quakeDir.c_str(), m.vertexCount(), m.faceCount());
        return 0;
    }
    int sky = m.mark();
    buildSpace(m, U);
    buildSpaceDetails(m, U);
    m.transformSince(sky, [](V3 p) { return p * S; });

    if (!m.save(base)) {
        std::fprintf(stderr, "Could not write %s.obj / .mtl\n", base.c_str());
        return 1;
    }
    std::printf("Wrote %s.obj  (%zu vertices, %zu faces)\n", base.c_str(), m.vertexCount(), m.faceCount());
    return 0;
}
