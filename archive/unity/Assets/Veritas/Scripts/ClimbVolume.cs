// The Veritas - a climbable surface, such as the Dark Obelisk.
// Inside this box, a Pugil who pushes forward toward the centre climbs upward.
using System.Collections.Generic;
using UnityEngine;

namespace Veritas
{
    public class ClimbVolume : MonoBehaviour
    {
        static readonly List<ClimbVolume> all = new List<ClimbVolume>();

        [Tooltip("Size of the climbable box, centred on this object.")]
        public Vector3 size = new Vector3(14f, 140f, 14f);

        public Vector3 Centre => transform.position;
        public Bounds WorldBounds => new Bounds(transform.position, size);

        void OnEnable() { all.Add(this); }
        void OnDisable() { all.Remove(this); }

        public static ClimbVolume Find(Vector3 point)
        {
            for (int i = 0; i < all.Count; i++)
                if (all[i].WorldBounds.Contains(point)) return all[i];
            return null;
        }

        void OnDrawGizmosSelected()
        {
            Gizmos.color = new Color(0.6f, 0.3f, 1f, 0.5f);
            Gizmos.DrawWireCube(transform.position, size);
        }
    }
}
