// The Veritas - a simple health pool.
using System;
using UnityEngine;

namespace Veritas
{
    public class Health : MonoBehaviour
    {
        public float max = 600f;
        public float Current { get; private set; }
        public bool IsDead => Current <= 0f;

        public event Action<float> Damaged;
        public event Action Died;

        void Awake()
        {
            Current = max;
        }

        public void Damage(float amount)
        {
            if (IsDead || amount <= 0f) return;
            Current = Mathf.Max(0f, Current - amount);
            Damaged?.Invoke(amount);
            if (IsDead) Died?.Invoke();
        }

        public void Heal(float amount)
        {
            if (IsDead) return;
            Current = Mathf.Min(max, Current + amount);
        }

        public void ResetFull()
        {
            Current = max;
        }
    }
}
