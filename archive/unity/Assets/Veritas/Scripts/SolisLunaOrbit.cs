// The Veritas - Solis and Luna circling the outside of the glass dome.
//
// The arena model already contains both spheres on their shared orbit. This script
// turns them around the arena's centre and sets how brightly each one glows from
// the PhaseManager: both dim while the spell holds, then the active one shines.
using UnityEngine;

namespace Veritas
{
    public class SolisLunaOrbit : MonoBehaviour
    {
        public static SolisLunaOrbit Instance { get; private set; }

        [Tooltip("Renderers of Solis (sphere and rays).")]
        public Renderer[] solisRenderers;
        [Tooltip("Renderers of Luna (sphere, dark side and halo).")]
        public Renderer[] lunaRenderers;
        [Tooltip("Seconds for one full orbit around the dome.")]
        public float orbitSeconds = 300f;
        [Tooltip("Glow while dim (the spell) and when shining.")]
        public float dimGlow = 0.06f, litGlow = 1.6f;

        public Vector3 SolisPosition => Quaternion.AngleAxis(angle, Vector3.up) * solisCentre;
        public Vector3 LunaPosition => Quaternion.AngleAxis(angle, Vector3.up) * lunaCentre;

        static readonly int EmissionId = Shader.PropertyToID("_EmissionColor");
        static readonly int BaseColorId = Shader.PropertyToID("_BaseColor");

        float angle;
        Vector3 solisCentre, lunaCentre;
        Renderer[] all;
        Vector3[] startPos;
        Quaternion[] startRot;
        Color[] baseEmission, baseColor;
        MaterialPropertyBlock block;

        void Awake()
        {
            Instance = this;
            block = new MaterialPropertyBlock();
            solisCentre = Centre(solisRenderers, new Vector3(270f, 105f, 0f));
            lunaCentre = Centre(lunaRenderers, new Vector3(-270f, 105f, 0f));

            int ns = solisRenderers != null ? solisRenderers.Length : 0;
            int nl = lunaRenderers != null ? lunaRenderers.Length : 0;
            all = new Renderer[ns + nl];
            for (int i = 0; i < ns; i++) all[i] = solisRenderers[i];
            for (int i = 0; i < nl; i++) all[ns + i] = lunaRenderers[i];

            startPos = new Vector3[all.Length];
            startRot = new Quaternion[all.Length];
            baseEmission = new Color[all.Length];
            baseColor = new Color[all.Length];
            for (int i = 0; i < all.Length; i++)
            {
                if (all[i] == null) continue;
                startPos[i] = all[i].transform.position;
                startRot[i] = all[i].transform.rotation;
                Material m = all[i].sharedMaterial;
                baseEmission[i] = m != null && m.HasProperty(EmissionId) ? m.GetColor(EmissionId) : Color.black;
                baseColor[i] = m != null && m.HasProperty(BaseColorId) ? m.GetColor(BaseColorId) : Color.white;
            }
        }

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
        }

        static Vector3 Centre(Renderer[] rs, Vector3 fallback)
        {
            if (rs == null || rs.Length == 0 || rs[0] == null) return fallback;
            Bounds b = rs[0].bounds;
            for (int i = 1; i < rs.Length; i++) if (rs[i] != null) b.Encapsulate(rs[i].bounds);
            return b.center;
        }

        void Update()
        {
            angle = (angle + 360f / Mathf.Max(1f, orbitSeconds) * Time.deltaTime) % 360f;
            Quaternion q = Quaternion.AngleAxis(angle, Vector3.up);

            var pm = PhaseManager.Instance;
            float s = pm != null ? pm.SolisWeight : 0f;
            float l = pm != null ? pm.LunaWeight : 0f;
            int ns = solisRenderers != null ? solisRenderers.Length : 0;

            for (int i = 0; i < all.Length; i++)
            {
                Renderer r = all[i];
                if (r == null) continue;
                // The meshes are modelled in arena space, so turning them about the centre moves them along the orbit.
                r.transform.SetPositionAndRotation(q * startPos[i], q * startRot[i]);

                float w = i < ns ? s : l;
                r.GetPropertyBlock(block);
                block.SetColor(EmissionId, baseEmission[i] * Mathf.Lerp(dimGlow, litGlow, w));
                block.SetColor(BaseColorId, baseColor[i] * Mathf.Lerp(0.25f, 1f, w));
                r.SetPropertyBlock(block);
            }
        }
    }
}
