// The Veritas - one-click test scene: menu  Veritas > Set Up Lux Arena Test Scene
//
// 1. Builds a URP material for every material in lux_arena.mtl (colour, glow, glass).
// 2. Imports lux_arena.obj with those materials and checks it is 520 m across.
// 3. Makes a new scene: the arena with colliders (ground, lanes, castles, trunks; the
//    tree crowns on a "Canopy" layer for the Vampire cloak), the sky light, the
//    match clock (Solis/Luna), the Key's 18 m zap zone, a climbable obelisk, warm
//    gas-lamp lights, a stand-in Pugil with an over-the-shoulder camera and the
//    retro look, and an enemy Vampire training dummy hidden in the forest.
// 4. Saves it as Assets/Veritas/Scenes/LuxArena_Test.unity.
// Safe to run again: it rebuilds the materials and the scene from scratch.
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Veritas;

namespace VeritasEditor
{
    public static class ArenaSetup
    {
        const string Root = "Assets/Veritas";
        const string ArenaObj = Root + "/Art/Arena/lux_arena.obj";
        const string ArenaMtl = Root + "/Art/Arena/lux_arena.mtl";
        const string MatDir = Root + "/Art/Materials";
        const string SettingsDir = Root + "/Settings";
        const string ScenePath = Root + "/Scenes/LuxArena_Test.unity";
        const float ArenaDiameter = 520f;
        const float SpawnX = 187.2f;     // the spawn platforms, in each base's ward
        const float SpawnTop = 5.25f;

        // Things you can stand on or bump into.
        static readonly HashSet<string> Solid = new HashSet<string>
        {
            "terrain", "lane", "trail", "stone", "rock", "brick", "plaster", "earth", "obelisk",
            "trunk", "roof", "rooftile", "tile", "iron", "scorch"
        };
        // Tree crowns: solid, and on the Canopy layer so Vampires know they are under cover.
        static readonly HashSet<string> Canopy = new HashSet<string> { "tree", "shadowtree", "leafred", "leafcedar", "willow" };
        static readonly HashSet<string> SolisParts = new HashSet<string> { "solis", "solisrays" };
        static readonly HashSet<string> LunaParts = new HashSet<string> { "luna", "lunadark", "lunahalo" };
        // Extra glow strength, as in the Blender script.
        static readonly Dictionary<string, float> Glow = new Dictionary<string, float>
        {
            { "glow", 3f }, { "path", 2.5f }, { "gaslight", 3f }, { "gold", 1.5f }, { "domerib", 2f }, { "domeweb", 2f },
            { "star", 4f }, { "starwarm", 4f }, { "galaxycore", 4f }, { "crystal", 2.5f }, { "shieldlight", 3f }, { "shielddark", 2f },
            { "solis", 4f }, { "solisrays", 3f }, { "luna", 3f }, { "lunahalo", 2.5f }, { "waterfall", 1.5f }
        };

        [MenuItem("Veritas/Set Up Lux Arena Test Scene")]
        public static void SetUp()
        {
            if (!File.Exists(ArenaObj) || !File.Exists(ArenaMtl))
            {
                EditorUtility.DisplayDialog("The Veritas", "Put lux_arena.obj and lux_arena.mtl in " + Root + "/Art/Arena first.", "OK");
                return;
            }
            if (Shader.Find("Universal Render Pipeline/Lit") == null)
            {
                EditorUtility.DisplayDialog("The Veritas", "This project isn't using URP. Create the project from the Universal 3D template.", "OK");
                return;
            }
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;

            try
            {
                Progress("Building materials", 0.05f);
                Dictionary<string, Material> mats = BuildMaterials();

                Progress("Importing the arena (a large model; this can take a minute)", 0.2f);
                ConfigureImporter(mats);
                int canopyLayer = EnsureLayer("Canopy");
                if (canopyLayer < 0) throw new System.Exception("No free layer for \"Canopy\". Free one in Project Settings > Tags and Layers.");

                var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                GameObject arena = InstantiateArena();

                float d = MeasureDiameter(arena, mats);
                if (d > 1f && Mathf.Abs(d - ArenaDiameter) / ArenaDiameter > 0.05f)
                {
                    Progress("Fixing the arena's scale", 0.35f);
                    var imp = (ModelImporter)AssetImporter.GetAtPath(ArenaObj);
                    imp.globalScale *= ArenaDiameter / d;
                    imp.SaveAndReimport();
                    Object.DestroyImmediate(arena);
                    arena = InstantiateArena();
                }

                Progress("Adding colliders", 0.45f);
                var byMat = PrepareArena(arena, mats, canopyLayer);
                Physics.SyncTransforms();

                Progress("Lighting and match systems", 0.65f);
                RenderSettings.skybox = null;
                RenderSettings.fog = false;
                RenderSettings.ambientMode = AmbientMode.Flat;

                var skyGo = new GameObject("Sky Light");
                var sky = skyGo.AddComponent<Light>();
                sky.type = LightType.Directional;
                sky.shadows = LightShadows.Soft;
                sky.shadowStrength = 0.9f;
                skyGo.transform.rotation = Quaternion.Euler(70f, 30f, 0f);

                var match = new GameObject("Match");
                var phases = match.AddComponent<PhaseManager>();
                phases.skyLight = sky;
                phases.tuning = LoadOrCreate<PhaseTuning>(SettingsDir + "/PhaseTuning.asset");
                var orbit = match.AddComponent<SolisLunaOrbit>();
                orbit.solisRenderers = Collect(byMat, SolisParts);
                orbit.lunaRenderers = Collect(byMat, LunaParts);

                // The Key's shield and its 18 m zap zone.
                Renderer[] shieldLight = Collect(byMat, new HashSet<string> { "shieldlight" });
                Renderer[] shieldDark = Collect(byMat, new HashSet<string> { "shielddark" });
                var keyGo = new GameObject("Key of Veritas (18 m zap zone)");
                keyGo.transform.position = shieldLight.Length > 0 ? BoundsOf(shieldLight).center : new Vector3(0f, 140f, 0f);
                var zone = keyGo.AddComponent<KeyShieldZone>();
                zone.lightMatter = shieldLight;
                zone.darkMatter = shieldDark;
                zone.boltMaterial = UnlitMaterial("ZapBolt", new Color(0.92f, 0.86f, 1f));

                // The Dark Obelisk can be climbed.
                Renderer[] obelisk = Collect(byMat, new HashSet<string> { "obelisk" });
                if (obelisk.Length > 0)
                {
                    Bounds ob = BoundsOf(obelisk);
                    var climbGo = new GameObject("Obelisk Climb");
                    climbGo.transform.position = ob.center;
                    climbGo.AddComponent<ClimbVolume>().size = ob.size + new Vector3(3f, 0f, 3f);
                }

                Progress("Gas lamps and torches", 0.75f);
                AddLights(byMat);

                Progress("The test Pugil", 0.85f);
                Material angel = LitMaterial("Pugil_Angel", new Color(1f, 0.9f, 0.62f), new Color(0.35f, 0.3f, 0.15f));
                Material demon = LitMaterial("Pugil_Demon", new Color(0.75f, 0.08f, 0.06f), new Color(0.3f, 0.02f, 0.0f));
                Material vampire = LitMaterial("Pugil_Vampire", new Color(0.42f, 0.2f, 0.7f), new Color(0.08f, 0.02f, 0.15f));
                Material visor = LitMaterial("Pugil_Visor", Color.white, new Color(0.9f, 0.9f, 1f));

                Vector3 spawn0 = FindSpawn(-SpawnX, canopyLayer);
                Vector3 spawn1 = FindSpawn(SpawnX, canopyLayer);
                GameObject player = MakePugil("Pugil (You)", "Test Pugil", Faction.Vampire, 0, spawn0, angel, demon, vampire, visor, canopyLayer);
                player.AddComponent<ThirdPersonController>();

                var camGo = new GameObject("Main Camera");
                camGo.tag = "MainCamera";
                var cam = camGo.AddComponent<Camera>();
                cam.nearClipPlane = 0.1f;
                cam.farClipPlane = 8000f;
                cam.clearFlags = CameraClearFlags.SolidColor;
                cam.backgroundColor = new Color(0.01f, 0.006f, 0.02f);
                cam.depth = -1;
                camGo.AddComponent<AudioListener>();
                camGo.transform.position = spawn0 + new Vector3(0f, 3f, -5f);
                var follow = camGo.AddComponent<OverShoulderCamera>();
                follow.target = player.transform;
                follow.collisionMask = ~((1 << canopyLayer) | (1 << 2));
                var retro = camGo.AddComponent<RetroScreen>();
                retro.screenMaterial = ScreenMaterial();
                player.GetComponent<ThirdPersonController>().cameraTransform = camGo.transform;

                var hud = match.AddComponent<DebugHUD>();
                hud.player = player.GetComponent<PugilStats>();
                hud.retro = retro;

                // An enemy Vampire standing still under the trees, to test the cloak.
                if (FindForestSpot(spawn0, canopyLayer, out Vector3 spot))
                {
                    var dummy = MakePugil("Training Dummy (enemy Vampire)", "Training Dummy", Faction.Vampire, 1, spot, angel, demon, vampire, visor, canopyLayer);
                    dummy.transform.rotation = Quaternion.LookRotation(Flat(spawn0 - spot));
                }
                else Debug.LogWarning("The Veritas: no forest spot found for the training dummy.");

                Progress("Saving the scene", 0.95f);
                Directory.CreateDirectory(Path.GetDirectoryName(ScenePath));
                EditorSceneManager.SaveScene(scene, ScenePath);
                Selection.activeGameObject = player;
                EditorUtility.ClearProgressBar();
                EditorUtility.DisplayDialog("The Veritas",
                    "The Lux Arena test scene is ready (" + ScenePath + ").\n\nPress Play. WASD to move, mouse to look, F1-F4 and [ ] for test controls.", "Play on");
            }
            catch (System.Exception e)
            {
                EditorUtility.ClearProgressBar();
                Debug.LogException(e);
                EditorUtility.DisplayDialog("The Veritas", "Setup stopped: " + e.Message + "\n\nSee the Console for details.", "OK");
            }
        }

        static void Progress(string what, float f)
        {
            EditorUtility.DisplayProgressBar("The Veritas", what, f);
        }

        // ---------- materials ----------

        static Dictionary<string, Material> BuildMaterials()
        {
            Directory.CreateDirectory(MatDir);
            var result = new Dictionary<string, Material>();
            string name = null;
            Color kd = Color.gray, ke = Color.black;
            float alpha = 1f;

            void Flush()
            {
                if (name == null) return;
                result[name] = ArenaMaterial(name, kd, ke, alpha);
            }

            foreach (string raw in File.ReadAllLines(ArenaMtl))
            {
                string[] p = raw.Trim().Split((char[])null, System.StringSplitOptions.RemoveEmptyEntries);
                if (p.Length == 0) continue;
                switch (p[0])
                {
                    case "newmtl":
                        Flush();
                        name = p.Length > 1 ? p[1] : "unnamed";
                        kd = Color.gray; ke = Color.black; alpha = 1f;
                        break;
                    case "Kd": kd = ParseColor(p); break;
                    case "Ke": ke = ParseColor(p); break;
                    case "d": alpha = p.Length > 1 ? ParseFloat(p[1]) : 1f; break;
                }
            }
            Flush();
            AssetDatabase.SaveAssets();
            return result;
        }

        static Color ParseColor(string[] p)
        {
            return p.Length < 4 ? Color.black : new Color(ParseFloat(p[1]), ParseFloat(p[2]), ParseFloat(p[3]));
        }

        static float ParseFloat(string s)
        {
            return float.Parse(s, NumberStyles.Float, CultureInfo.InvariantCulture);
        }

        static Material GetOrCreateMaterial(string assetName, Shader shader, out bool isNew)
        {
            string path = MatDir + "/" + assetName + ".mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            isNew = m == null;
            if (isNew)
            {
                Directory.CreateDirectory(MatDir);
                m = new Material(shader) { name = assetName };
                AssetDatabase.CreateAsset(m, path);
            }
            else m.shader = shader;
            return m;
        }

        static Material ArenaMaterial(string name, Color kd, Color ke, float alpha)
        {
            var m = GetOrCreateMaterial(name, Shader.Find("Universal Render Pipeline/Lit"), out _);
            var baseColor = new Color(kd.r, kd.g, kd.b, alpha);
            m.SetColor("_BaseColor", baseColor);
            m.SetColor("_Color", baseColor);
            m.SetFloat("_Metallic", name == "iron" || name == "gold" ? 0.7f : 0f);
            m.SetFloat("_Smoothness", name == "dome" ? 0.95f : name == "lake" ? 0.8f : 0.12f);
            SetEmission(m, ke * (Glow.TryGetValue(name, out float g) ? g : 1.5f));
            if (alpha < 0.99f) MakeTransparent(m); else MakeOpaque(m);
            EditorUtility.SetDirty(m);
            return m;
        }

        static Material LitMaterial(string name, Color baseColor, Color emission)
        {
            var m = GetOrCreateMaterial(name, Shader.Find("Universal Render Pipeline/Lit"), out _);
            m.SetColor("_BaseColor", baseColor);
            m.SetColor("_Color", baseColor);
            m.SetFloat("_Smoothness", 0.2f);
            SetEmission(m, emission);
            MakeOpaque(m);
            EditorUtility.SetDirty(m);
            return m;
        }

        static Material UnlitMaterial(string name, Color c)
        {
            var m = GetOrCreateMaterial(name, Shader.Find("Universal Render Pipeline/Unlit"), out _);
            m.SetColor("_BaseColor", c);
            EditorUtility.SetDirty(m);
            return m;
        }

        static Material ScreenMaterial()
        {
            Shader sh = Shader.Find("Veritas/RetroScreen");
            if (sh == null) return null;
            var m = GetOrCreateMaterial("RetroScreen", sh, out _);
            EditorUtility.SetDirty(m);
            return m;
        }

        static void SetEmission(Material m, Color e)
        {
            if (e.maxColorComponent > 0.001f)
            {
                m.EnableKeyword("_EMISSION");
                m.SetColor("_EmissionColor", e);
                m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None;
            }
            else
            {
                m.DisableKeyword("_EMISSION");
                m.SetColor("_EmissionColor", Color.black);
            }
        }

        static void MakeTransparent(Material m)
        {
            m.SetFloat("_Surface", 1f);
            m.SetFloat("_Blend", 0f);
            m.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
            m.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
            m.SetFloat("_SrcBlendAlpha", (float)BlendMode.One);
            m.SetFloat("_DstBlendAlpha", (float)BlendMode.OneMinusSrcAlpha);
            m.SetFloat("_ZWrite", 0f);
            m.SetOverrideTag("RenderType", "Transparent");
            m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            m.renderQueue = (int)RenderQueue.Transparent;
            m.SetShaderPassEnabled("ShadowCaster", false);
            m.SetShaderPassEnabled("DepthOnly", false);
        }

        static void MakeOpaque(Material m)
        {
            m.SetFloat("_Surface", 0f);
            m.SetFloat("_SrcBlend", (float)BlendMode.One);
            m.SetFloat("_DstBlend", (float)BlendMode.Zero);
            m.SetFloat("_SrcBlendAlpha", (float)BlendMode.One);
            m.SetFloat("_DstBlendAlpha", (float)BlendMode.Zero);
            m.SetFloat("_ZWrite", 1f);
            m.SetOverrideTag("RenderType", "Opaque");
            m.DisableKeyword("_SURFACE_TYPE_TRANSPARENT");
            m.renderQueue = -1;
            m.SetShaderPassEnabled("ShadowCaster", true);
            m.SetShaderPassEnabled("DepthOnly", true);
        }

        static T LoadOrCreate<T>(string path) where T : ScriptableObject
        {
            var a = AssetDatabase.LoadAssetAtPath<T>(path);
            if (a != null) return a;
            Directory.CreateDirectory(Path.GetDirectoryName(path));
            a = ScriptableObject.CreateInstance<T>();
            AssetDatabase.CreateAsset(a, path);
            return a;
        }

        // ---------- the arena ----------

        static void ConfigureImporter(Dictionary<string, Material> mats)
        {
            var imp = AssetImporter.GetAtPath(ArenaObj) as ModelImporter;
            if (imp == null) throw new System.Exception("Unity did not import " + ArenaObj + " as a model.");
            imp.importAnimation = false;
            imp.importCameras = false;
            imp.importLights = false;
            imp.addCollider = false;
            imp.isReadable = true;                              // lamps are found from the mesh
            imp.indexFormat = ModelImporterIndexFormat.UInt32;  // some parts have far more than 65k vertices
            imp.importNormals = ModelImporterNormals.Import;
            imp.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
            imp.materialLocation = ModelImporterMaterialLocation.InPrefab;
            foreach (var kv in mats)
                imp.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), kv.Key), kv.Value);
            imp.SaveAndReimport();
        }

        static GameObject InstantiateArena()
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(ArenaObj);
            var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
            go.name = "The Lux Arena";
            go.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity);
            return go;
        }

        static string Clean(string n)
        {
            if (string.IsNullOrEmpty(n)) return "";
            int i = n.IndexOf(" (", System.StringComparison.Ordinal);
            return i >= 0 ? n.Substring(0, i) : n;
        }

        static float MeasureDiameter(GameObject arena, Dictionary<string, Material> mats)
        {
            foreach (var r in arena.GetComponentsInChildren<Renderer>(true))
                if (r.sharedMaterial != null && Clean(r.sharedMaterial.name) == "terrain")
                    return Mathf.Max(r.bounds.size.x, r.bounds.size.z);
            return 0f;
        }

        // Assigns our materials, adds colliders, sets shadows; returns renderers grouped by material name.
        static Dictionary<string, List<Renderer>> PrepareArena(GameObject arena, Dictionary<string, Material> mats, int canopyLayer)
        {
            var byMat = new Dictionary<string, List<Renderer>>();
            foreach (var r in arena.GetComponentsInChildren<MeshRenderer>(true))
            {
                Material[] shared = r.sharedMaterials;
                for (int i = 0; i < shared.Length; i++)
                    if (shared[i] != null && mats.TryGetValue(Clean(shared[i].name), out Material m)) shared[i] = m;
                r.sharedMaterials = shared;
                if (shared.Length == 0 || shared[0] == null) continue;

                string key = Clean(shared[0].name);
                if (!byMat.TryGetValue(key, out var list)) byMat[key] = list = new List<Renderer>();
                list.Add(r);

                bool glows = shared[0].IsKeywordEnabled("_EMISSION");
                bool seeThrough = shared[0].renderQueue >= (int)RenderQueue.Transparent;
                r.shadowCastingMode = glows || seeThrough ? ShadowCastingMode.Off : ShadowCastingMode.On;

                var mf = r.GetComponent<MeshFilter>();
                if (mf == null || mf.sharedMesh == null) continue;
                if (Solid.Contains(key) || Canopy.Contains(key))
                {
                    var mc = r.gameObject.GetComponent<MeshCollider>();
                    if (mc == null) mc = r.gameObject.AddComponent<MeshCollider>();
                    mc.sharedMesh = mf.sharedMesh;
                }
                if (Canopy.Contains(key)) r.gameObject.layer = canopyLayer;
            }
            return byMat;
        }

        static Renderer[] Collect(Dictionary<string, List<Renderer>> byMat, HashSet<string> names)
        {
            var list = new List<Renderer>();
            foreach (string n in names)
                if (byMat.TryGetValue(n, out var rs)) list.AddRange(rs);
            return list.ToArray();
        }

        static Bounds BoundsOf(Renderer[] rs)
        {
            Bounds b = rs[0].bounds;
            for (int i = 1; i < rs.Length; i++) b.Encapsulate(rs[i].bounds);
            return b;
        }

        // ---------- lamps and torches ----------

        static void AddLights(Dictionary<string, List<Renderer>> byMat)
        {
            // Victorian gas lamps: a real warm light each, and they expose Vampires.
            var lamps = new GameObject("Gas Lamps");
            if (byMat.TryGetValue("gaslight", out var glass))
                foreach (Vector3 c in Clusters(glass, 1.5f))
                {
                    var g = new GameObject("Gas Lamp");
                    g.transform.SetParent(lamps.transform, false);
                    g.transform.position = c;
                    var l = g.AddComponent<Light>();
                    l.type = LightType.Point;
                    l.color = new Color(1f, 0.72f, 0.4f);
                    l.range = 14f;
                    l.intensity = 3f;
                    l.shadows = LightShadows.None;
                    g.AddComponent<ConcealLight>().radius = 10f;
                }

            // Torches, braziers, lit windows: no light of their own (for speed), but they still expose Vampires nearby.
            var glows = new GameObject("Torch And Window Glow");
            if (byMat.TryGetValue("glow", out var flames))
                foreach (Vector3 c in Clusters(flames, 1.0f))
                {
                    if (c.y > 40f) continue;   // floating lanterns high in the air
                    var g = new GameObject("Glow");
                    g.transform.SetParent(glows.transform, false);
                    g.transform.position = c;
                    var cl = g.AddComponent<ConcealLight>();
                    cl.radius = 6f;
                    cl.strength = 0.8f;
                }
        }

        // Groups a mesh's vertices into separate blobs (one per lamp) and returns their centres.
        static List<Vector3> Clusters(List<Renderer> rs, float cell)
        {
            var sum = new Dictionary<Vector3Int, Vector3>();
            var count = new Dictionary<Vector3Int, int>();
            foreach (var r in rs)
            {
                var mf = r.GetComponent<MeshFilter>();
                if (mf == null || mf.sharedMesh == null) continue;
                Vector3[] verts = mf.sharedMesh.vertices;
                Transform t = r.transform;
                foreach (Vector3 v in verts)
                {
                    Vector3 p = t.TransformPoint(v);
                    var k = Vector3Int.FloorToInt(p / cell);
                    sum[k] = (sum.TryGetValue(k, out Vector3 s) ? s : Vector3.zero) + p;
                    count[k] = (count.TryGetValue(k, out int n) ? n : 0) + 1;
                }
            }
            var result = new List<Vector3>();
            var seen = new HashSet<Vector3Int>();
            var queue = new Queue<Vector3Int>();
            foreach (var start in sum.Keys)
            {
                if (!seen.Add(start)) continue;
                Vector3 total = Vector3.zero;
                int n = 0;
                queue.Enqueue(start);
                while (queue.Count > 0)
                {
                    var k = queue.Dequeue();
                    total += sum[k];
                    n += count[k];
                    for (int dx = -1; dx <= 1; dx++)
                        for (int dy = -1; dy <= 1; dy++)
                            for (int dz = -1; dz <= 1; dz++)
                            {
                                var nk = new Vector3Int(k.x + dx, k.y + dy, k.z + dz);
                                if (sum.ContainsKey(nk) && seen.Add(nk)) queue.Enqueue(nk);
                            }
                }
                if (n > 0) result.Add(total / n);
            }
            return result;
        }

        // ---------- Pugiles ----------

        static Vector3 FindSpawn(float x, int canopyLayer)
        {
            int mask = ~((1 << canopyLayer) | (1 << 2));
            if (Physics.Raycast(new Vector3(x, 30f, 0f), Vector3.down, out RaycastHit hit, 60f, mask, QueryTriggerInteraction.Ignore) &&
                hit.point.y > 3f && hit.point.y < 8f)
                return hit.point + Vector3.up * 0.05f;
            return new Vector3(x, SpawnTop, 0f);
        }

        static Vector3 Flat(Vector3 v)
        {
            v.y = 0f;
            return v.sqrMagnitude > 0.0001f ? v.normalized : Vector3.forward;
        }

        static GameObject MakePugil(string objectName, string pugilName, Faction faction, int team, Vector3 at,
                                    Material angel, Material demon, Material vampire, Material visor, int canopyLayer)
        {
            var go = new GameObject(objectName);
            go.transform.SetPositionAndRotation(at, Quaternion.LookRotation(Flat(-at)));   // face the centre

            var cc = go.AddComponent<CharacterController>();
            cc.height = 2f;
            cc.radius = 0.45f;
            cc.center = new Vector3(0f, 1f, 0f);
            cc.slopeLimit = 45f;
            cc.stepOffset = 0.5f;

            go.AddComponent<Health>();
            var stats = go.AddComponent<PugilStats>();
            stats.pugilName = pugilName;
            stats.faction = faction;
            stats.team = team;
            stats.spawnPoint = at;
            stats.angelMaterial = angel;
            stats.demonMaterial = demon;
            stats.vampireMaterial = vampire;

            // Placeholder body: a capsule with a glowing visor so you can see which way it faces.
            var body = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            body.name = "Body (placeholder)";
            Object.DestroyImmediate(body.GetComponent<Collider>());
            body.transform.SetParent(go.transform, false);
            body.transform.localPosition = new Vector3(0f, 1f, 0f);
            stats.body = body.GetComponent<Renderer>();
            stats.body.sharedMaterial = faction == Faction.Angel ? angel : faction == Faction.Demon ? demon : vampire;

            var eye = GameObject.CreatePrimitive(PrimitiveType.Cube);
            eye.name = "Visor";
            Object.DestroyImmediate(eye.GetComponent<Collider>());
            eye.transform.SetParent(go.transform, false);
            eye.transform.localPosition = new Vector3(0f, 1.55f, 0.38f);
            eye.transform.localScale = new Vector3(0.5f, 0.12f, 0.15f);
            eye.GetComponent<Renderer>().sharedMaterial = visor;

            var vc = go.AddComponent<VampireConcealment>();
            vc.canopyMask = 1 << canopyLayer;
            return go;
        }

        static bool FindForestSpot(Vector3 near, int canopyLayer, out Vector3 spot)
        {
            spot = Vector3.zero;
            var rnd = new System.Random(7);
            int groundMask = ~((1 << canopyLayer) | (1 << 2));
            float best = float.MaxValue;
            for (int i = 0; i < 800; i++)
            {
                float a = (float)(rnd.NextDouble() * Mathf.PI * 2.0);
                float r = Mathf.Lerp(30f, 110f, (float)rnd.NextDouble());
                Vector3 p = near + new Vector3(Mathf.Cos(a) * r, 0f, Mathf.Sin(a) * r);
                if (!Physics.Raycast(new Vector3(p.x, 200f, p.z), Vector3.down, out RaycastHit hit, 400f, groundMask, QueryTriggerInteraction.Ignore))
                    continue;
                var hr = hit.collider.GetComponent<Renderer>();
                if (hr == null || hr.sharedMaterial == null || Clean(hr.sharedMaterial.name) != "terrain") continue;
                if (!Physics.Raycast(hit.point + Vector3.up * 1.6f, Vector3.up, 60f, 1 << canopyLayer, QueryTriggerInteraction.Collide))
                    continue;
                float dist = (hit.point - near).sqrMagnitude;
                if (dist < best) { best = dist; spot = hit.point; }
            }
            return best < float.MaxValue;
        }

        // ---------- layers ----------

        static int EnsureLayer(string layerName)
        {
            Object[] tm = AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset");
            if (tm == null || tm.Length == 0) return -1;
            var so = new SerializedObject(tm[0]);
            SerializedProperty layers = so.FindProperty("layers");
            for (int i = 0; i < layers.arraySize; i++)
                if (layers.GetArrayElementAtIndex(i).stringValue == layerName) return i;
            for (int i = 8; i < layers.arraySize; i++)
            {
                SerializedProperty sp = layers.GetArrayElementAtIndex(i);
                if (string.IsNullOrEmpty(sp.stringValue))
                {
                    sp.stringValue = layerName;
                    so.ApplyModifiedProperties();
                    return i;
                }
            }
            return -1;
        }
    }
}
