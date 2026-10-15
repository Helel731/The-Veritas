// The Veritas - the light-and-dark shield around the Key of Veritas.
// The visible shield is a small sphere just larger than the Key; it pulses, light
// and dark matter in turn. Any Pugil within `zapRadius` (18 m) of the Key is zapped,
// whatever their faction. Place this object at the Key.
using System.Collections.Generic;
using UnityEngine;

namespace Veritas
{
    public class KeyShieldZone : MonoBehaviour
    {
        public float zapRadius = 18f;
        public float zapInterval = 0.75f;
        public float zapDamage = 45f;

        [Header("Shield look")]
        public Renderer[] lightMatter;
        public Renderer[] darkMatter;
        public float pulseSeconds = 2.4f;
        public Material boltMaterial;

        static readonly int EmissionId = Shader.PropertyToID("_EmissionColor");

        float timer;
        MaterialPropertyBlock block;
        Color lightBase, darkBase;
        readonly List<LineRenderer> bolts = new List<LineRenderer>();
        readonly List<float> boltLife = new List<float>();

        void Awake()
        {
            block = new MaterialPropertyBlock();
            lightBase = BaseEmission(lightMatter, new Color(1f, 0.88f, 0.6f));
            darkBase = BaseEmission(darkMatter, new Color(0.2f, 0.04f, 0.4f));
        }

        static Color BaseEmission(Renderer[] rs, Color fallback)
        {
            if (rs == null || rs.Length == 0 || rs[0] == null) return fallback;
            Material m = rs[0].sharedMaterial;
            return m != null && m.HasProperty(EmissionId) ? m.GetColor(EmissionId) : fallback;
        }

        void Update()
        {
            // Light and dark matter pulse in turn.
            float t = 0.5f + 0.5f * Mathf.Sin(Time.time * 2f * Mathf.PI / Mathf.Max(0.1f, pulseSeconds));
            Tint(lightMatter, lightBase * Mathf.Lerp(0.4f, 1.8f, t));
            Tint(darkMatter, darkBase * Mathf.Lerp(1.8f, 0.4f, t));

            timer += Time.deltaTime;
            if (timer >= zapInterval)
            {
                timer = 0f;
                Vector3 key = transform.position;
                for (int i = 0; i < PugilStats.All.Count; i++)
                {
                    PugilStats p = PugilStats.All[i];
                    if (p.Health.IsDead) continue;
                    Vector3 chest = p.transform.position + Vector3.up * 1.2f;
                    if ((chest - key).sqrMagnitude > zapRadius * zapRadius) continue;
                    p.Health.Damage(zapDamage);
                    ShowBolt(key, chest);
                }
            }

            for (int i = bolts.Count - 1; i >= 0; i--)
            {
                boltLife[i] -= Time.deltaTime;
                if (boltLife[i] <= 0f) { Destroy(bolts[i].gameObject); bolts.RemoveAt(i); boltLife.RemoveAt(i); }
            }
        }

        void Tint(Renderer[] rs, Color emission)
        {
            if (rs == null) return;
            foreach (Renderer r in rs)
            {
                if (r == null) continue;
                r.GetPropertyBlock(block);
                block.SetColor(EmissionId, emission);
                r.SetPropertyBlock(block);
            }
        }

        // A jagged bolt from the Key to the Pugil, gone in a fraction of a second.
        void ShowBolt(Vector3 from, Vector3 to)
        {
            var go = new GameObject("Zap");
            var lr = go.AddComponent<LineRenderer>();
            const int n = 10;
            lr.positionCount = n;
            lr.widthMultiplier = 0.15f;
            lr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            if (boltMaterial != null) lr.sharedMaterial = boltMaterial;
            for (int i = 0; i < n; i++)
            {
                float f = i / (n - 1f);
                Vector3 p = Vector3.Lerp(from, to, f);
                if (i > 0 && i < n - 1) p += Random.insideUnitSphere * 0.8f;
                lr.SetPosition(i, p);
            }
            bolts.Add(lr);
            boltLife.Add(0.18f);
        }

        void OnDrawGizmos()
        {
            Gizmos.color = new Color(1f, 0.9f, 0.5f, 0.6f);
            Gizmos.DrawWireSphere(transform.position, zapRadius);
        }
    }
}
