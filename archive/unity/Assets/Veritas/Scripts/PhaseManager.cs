// The Veritas - the match clock and the Solis/Luna phases.
//
// Minutes 0-3: Neutral. A spell keeps Solis and Luna dim; no Pugil gets a phase buff.
// Minute 3:    the reveal. Solis or Luna (random each match) begins to shine.
// After that:  the phases alternate, Solis to Luna and back, every `phaseLength` seconds.
//
// It also drives the scene's light: dim starlight while neutral, warm gold light
// from Solis, cold silver-blue light from Luna, cross-fading at each change.
using System;
using UnityEngine;

namespace Veritas
{
    public class PhaseManager : MonoBehaviour
    {
        public static PhaseManager Instance { get; private set; }

        [Header("Rules")]
        public PhaseTuning tuning;
        [Tooltip("Seconds before the spell breaks (the design says minute 3).")]
        public float revealTime = 180f;
        [Tooltip("Seconds each phase lasts after the reveal. Still an open question in the design doc.")]
        public float phaseLength = 180f;
        [Tooltip("Seconds the light takes to cross-fade at a phase change.")]
        public float transitionTime = 6f;
        public bool randomStart = true;
        [Tooltip("Used when Random Start is off.")]
        public Phase forcedStart = Phase.Solis;

        [Header("Light")]
        public Light skyLight;
        public Color neutralLight = new Color(0.55f, 0.60f, 0.85f);
        public float neutralIntensity = 0.25f;
        public Color solisLight = new Color(1.00f, 0.82f, 0.55f);
        public float solisIntensity = 0.9f;
        public Color lunaLight = new Color(0.60f, 0.70f, 1.00f);
        public float lunaIntensity = 0.45f;
        public Color neutralAmbient = new Color(0.05f, 0.05f, 0.09f);
        public Color solisAmbient = new Color(0.16f, 0.12f, 0.08f);
        public Color lunaAmbient = new Color(0.06f, 0.08f, 0.14f);

        public float MatchTime { get; private set; }
        public Phase CurrentPhase { get; private set; } = Phase.Neutral;
        public Phase StartingPhase { get; private set; }
        // 0..1, how brightly each sphere is shining right now (smoothed for visuals).
        public float SolisWeight { get; private set; }
        public float LunaWeight { get; private set; }

        public event Action<Phase> PhaseChanged;

        PhaseTuning defaults;

        void Awake()
        {
            Instance = this;
            StartingPhase = randomStart ? (UnityEngine.Random.value < 0.5f ? Phase.Solis : Phase.Luna) : forcedStart;
            if (StartingPhase == Phase.Neutral) StartingPhase = Phase.Solis;
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
            ApplyLight();
        }

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
        }

        public PhaseTuning Tuning
        {
            get
            {
                if (tuning != null) return tuning;
                if (defaults == null) defaults = ScriptableObject.CreateInstance<PhaseTuning>();
                return defaults;
            }
        }

        public float MultiplierFor(Faction faction, float strength01)
        {
            return Tuning.Multiplier(faction, CurrentPhase, strength01);
        }

        public Phase Evaluate(float t)
        {
            if (t < revealTime) return Phase.Neutral;
            int n = Mathf.FloorToInt((t - revealTime) / Mathf.Max(1f, phaseLength));
            return n % 2 == 0 ? StartingPhase : Other(StartingPhase);
        }

        public static Phase Other(Phase p)
        {
            return p == Phase.Solis ? Phase.Luna : Phase.Solis;
        }

        // Seconds until the next change (the reveal, or the next swap).
        public float TimeToNextChange
        {
            get
            {
                if (MatchTime < revealTime) return revealTime - MatchTime;
                float into = (MatchTime - revealTime) % Mathf.Max(1f, phaseLength);
                return phaseLength - into;
            }
        }

        // Debug: jump to just before the next change.
        public void SkipToNextChange()
        {
            MatchTime += Mathf.Max(0f, TimeToNextChange - 0.01f);
        }

        void Update()
        {
            MatchTime += Time.deltaTime;
            Phase p = Evaluate(MatchTime);
            if (p != CurrentPhase)
            {
                CurrentPhase = p;
                PhaseChanged?.Invoke(p);
            }
            float step = transitionTime > 0f ? Time.deltaTime / transitionTime : 1f;
            SolisWeight = Mathf.MoveTowards(SolisWeight, CurrentPhase == Phase.Solis ? 1f : 0f, step);
            LunaWeight = Mathf.MoveTowards(LunaWeight, CurrentPhase == Phase.Luna ? 1f : 0f, step);
            ApplyLight();
        }

        void ApplyLight()
        {
            float s = SolisWeight, l = LunaWeight, n = Mathf.Clamp01(1f - s - l);
            RenderSettings.ambientLight = neutralAmbient * n + solisAmbient * s + lunaAmbient * l;
            if (skyLight == null) return;
            skyLight.color = neutralLight * n + solisLight * s + lunaLight * l;
            skyLight.intensity = neutralIntensity * n + solisIntensity * s + lunaIntensity * l;

            // Light falls from the shining sphere; while neutral it is high, soft starlight.
            Quaternion neutralDir = Quaternion.Euler(70f, 30f, 0f);
            Quaternion dir = neutralDir;
            var orbit = SolisLunaOrbit.Instance;
            if (orbit != null)
            {
                Quaternion fromSolis = Quaternion.LookRotation(-orbit.SolisPosition.normalized);
                Quaternion fromLuna = Quaternion.LookRotation(-orbit.LunaPosition.normalized);
                Quaternion lit = s + l > 0.001f ? Quaternion.Slerp(fromSolis, fromLuna, l / (s + l)) : neutralDir;
                dir = Quaternion.Slerp(neutralDir, lit, s + l);
            }
            skyLight.transform.rotation = dir;
        }
    }
}
