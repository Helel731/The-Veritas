// The Veritas - the numbers that connect phases and factions.
using UnityEngine;

namespace Veritas
{
    // How strongly each phase helps or hurts each faction. Create one with
    // Assets > Create > Veritas > Phase Tuning, or the defaults below are used.
    // The numbers are placeholders to test; the design doc lists them as open.
    [CreateAssetMenu(menuName = "Veritas/Phase Tuning", fileName = "PhaseTuning")]
    public class PhaseTuning : ScriptableObject
    {
        [Tooltip("Angels under Solis, Demons under Luna.")]
        [Range(0f, 0.5f)] public float balancedBuff = 0.10f;

        [Tooltip("Vampires under Luna.")]
        [Range(0f, 0.5f)] public float minimalBuff = 0.04f;

        [Tooltip("Angels under Luna, Demons under Solis, and Vampires under Solis at the start of a match.")]
        [Range(0f, 0.5f)] public float minorDebuff = 0.06f;

        [Tooltip("How much of the Vampires' Solis debuff is left at full strength (max level). 0 = it fades away completely.")]
        [Range(0f, 1f)] public float vampireDebuffFloor = 0f;

        // Returns the power multiplier for a Pugil, e.g. 1.10 = +10%.
        // strength01 is how far the Pugil has grown this match (0 at level 1, 1 at max level).
        public float Multiplier(Faction faction, Phase phase, float strength01)
        {
            switch (phase)
            {
                case Phase.Solis:
                    switch (faction)
                    {
                        case Faction.Angel: return 1f + balancedBuff;
                        case Faction.Demon: return 1f - minorDebuff;
                        case Faction.Vampire:
                            return 1f - minorDebuff * Mathf.Lerp(1f, vampireDebuffFloor, Mathf.Clamp01(strength01));
                    }
                    break;
                case Phase.Luna:
                    switch (faction)
                    {
                        case Faction.Angel: return 1f - minorDebuff;
                        case Faction.Demon: return 1f + balancedBuff;
                        case Faction.Vampire: return 1f + minimalBuff;
                    }
                    break;
            }
            return 1f;
        }
    }
}
