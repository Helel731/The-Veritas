// The Veritas - a light that exposes hiding Vampires (gas lamps, torches, braziers).
using System.Collections.Generic;
using UnityEngine;

namespace Veritas
{
    public class ConcealLight : MonoBehaviour
    {
        public static readonly List<ConcealLight> All = new List<ConcealLight>();

        [Tooltip("Metres this light reaches for stealth purposes.")]
        public float radius = 10f;
        [Range(0f, 1f)] public float strength = 1f;

        void OnEnable() { All.Add(this); }
        void OnDisable() { All.Remove(this); }

        // 0..1 light this source puts on a point.
        public float LightAt(Vector3 p)
        {
            float d = Vector3.Distance(p, transform.position);
            if (d >= radius) return 0f;
            float f = 1f - d / radius;
            return strength * f * f;
        }

        void OnDrawGizmosSelected()
        {
            Gizmos.color = new Color(1f, 0.75f, 0.4f, 0.5f);
            Gizmos.DrawWireSphere(transform.position, radius);
        }
    }
}
