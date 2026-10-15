// The Veritas - Vampires merging with the forest's shadows (a Thief-style light gem).
//
// Every tenth of a second the Vampire measures the light on it:
//   - Under the tree canopy it starts in shadow; in the open it is exposed.
//   - Solis brightens the forest a little; Luna deepens its shadows.
//   - Gas lamps, torches and braziers (ConcealLight) expose it when close.
// The result, Concealment (0..1), darkens the Vampire as enemies see it, so in the
// retro-dithered picture a still Vampire under the trees all but disappears.
// Full invisibility vs. "harder to see" is still open in the design doc; this
// version is "harder to see", capped by maxConcealment.
using UnityEngine;

namespace Veritas
{
    [RequireComponent(typeof(PugilStats))]
    public class VampireConcealment : MonoBehaviour
    {
        [Tooltip("Layer(s) of the tree crowns.")]
        public LayerMask canopyMask;
        public float canopyCheckHeight = 60f;
        public float sampleInterval = 0.1f;

        [Range(0f, 1f)] public float maxConcealment = 0.85f;
        [Tooltip("How fast concealment follows the light, per second.")]
        public float fadeSpeed = 3f;
        [Tooltip("At or below this light level the Vampire is fully concealed.")]
        [Range(0f, 1f)] public float darkLevel = 0.12f;
        [Tooltip("At or above this light level the Vampire is fully exposed.")]
        [Range(0f, 1f)] public float exposedLevel = 0.5f;

        [Header("How enemies see it")]
        [Tooltip("Show the effect even if this Vampire is on your own team (for testing).")]
        public bool previewAsEnemy = false;
        [Range(0f, 1f)] public float maxDarken = 0.92f;

        public float Concealment { get; private set; }
        public float LightLevel { get; private set; }
        public bool UnderCanopy { get; private set; }

        static readonly int BaseColorId = Shader.PropertyToID("_BaseColor");
        static readonly int EmissionId = Shader.PropertyToID("_EmissionColor");

        PugilStats stats;
        Renderer[] renderers;
        MaterialPropertyBlock block;
        float nextSample;
        float target;

        void Awake()
        {
            stats = GetComponent<PugilStats>();
            renderers = GetComponentsInChildren<Renderer>();
            block = new MaterialPropertyBlock();
        }

        void Update()
        {
            if (stats.faction != Faction.Vampire)
            {
                target = 0f;
                UnderCanopy = false;
                LightLevel = 0f;
            }
            else if (Time.time >= nextSample)
            {
                nextSample = Time.time + sampleInterval;
                Sample();
            }

            Concealment = Mathf.MoveTowards(Concealment, target, fadeSpeed * Time.deltaTime);
            ApplyLook();
        }

        void Sample()
        {
            Vector3 head = transform.position + Vector3.up * 1.6f;
            UnderCanopy = Physics.Raycast(head, Vector3.up, canopyCheckHeight, canopyMask, QueryTriggerInteraction.Collide);

            var pm = PhaseManager.Instance;
            float s = pm != null ? pm.SolisWeight : 0f;
            float l = pm != null ? pm.LunaWeight : 0f;
            float sky = UnderCanopy ? 0.08f + 0.17f * s - 0.05f * l : 0.6f + 0.3f * s;

            float lamps = 0f;
            for (int i = 0; i < ConcealLight.All.Count; i++) lamps = Mathf.Max(lamps, ConcealLight.All[i].LightAt(head));

            LightLevel = Mathf.Clamp01(1f - (1f - Mathf.Clamp01(sky)) * (1f - lamps));
            target = maxConcealment * Mathf.Clamp01(Mathf.InverseLerp(exposedLevel, darkLevel, LightLevel));
        }

        void ApplyLook()
        {
            bool seenByEnemy = stats.IsEnemyOfLocal || previewAsEnemy;
            float darken = seenByEnemy ? Concealment * maxDarken : 0f;
            foreach (Renderer r in renderers)
            {
                if (r == null || r is LineRenderer) continue;
                if (darken <= 0.001f) { r.SetPropertyBlock(null); continue; }
                Material m = r.sharedMaterial;
                if (m == null) continue;
                r.GetPropertyBlock(block);
                if (m.HasProperty(BaseColorId))
                {
                    Color c = m.GetColor(BaseColorId);
                    block.SetColor(BaseColorId, new Color(c.r * (1f - darken), c.g * (1f - darken), c.b * (1f - darken), c.a));
                }
                if (m.HasProperty(EmissionId)) block.SetColor(EmissionId, m.GetColor(EmissionId) * (1f - darken));
                r.SetPropertyBlock(block);
            }
        }
    }
}
