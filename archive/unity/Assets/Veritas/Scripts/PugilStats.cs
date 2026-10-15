// The Veritas - a Pugil's identity and the phase effect on it.
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Veritas
{
    [RequireComponent(typeof(Health))]
    public class PugilStats : MonoBehaviour
    {
        public static readonly List<PugilStats> All = new List<PugilStats>();
        // The team of the player at this computer; other teams are enemies.
        public static int LocalTeam = 0;

        public const int MaxLevel = 20;

        public string pugilName = "Test Pugil";
        public Faction faction = Faction.Vampire;
        public int team = 0;
        [Range(1, MaxLevel)] public int level = 1;

        [Header("Look per faction (placeholder bodies)")]
        public Renderer body;
        public Material angelMaterial, demonMaterial, vampireMaterial;

        [Header("Respawn")]
        public Vector3 spawnPoint;
        public float respawnSeconds = 4f;

        // How far this Pugil has grown this match: 0 at level 1, 1 at max level.
        // The design doc still has to say what "stronger" means (level, items, kills).
        public float Strength01 => (level - 1f) / (MaxLevel - 1f);

        // Power multiplier from the current phase, e.g. 1.10 = +10% damage and healing.
        public float PhaseMultiplier { get; private set; } = 1f;
        // Movement gets half the effect, so phases never make anyone feel stuck.
        public float MoveMultiplier => 1f + (PhaseMultiplier - 1f) * 0.5f;

        public bool IsEnemyOfLocal => team != LocalTeam;
        public Health Health { get; private set; }

        Faction shownFaction = (Faction)(-1);

        void Awake()
        {
            Health = GetComponent<Health>();
            Health.Died += OnDied;
        }

        void OnEnable() { All.Add(this); }
        void OnDisable() { All.Remove(this); }

        void Update()
        {
            var pm = PhaseManager.Instance;
            PhaseMultiplier = pm != null ? pm.MultiplierFor(faction, Strength01) : 1f;
            if (shownFaction != faction) ShowFaction();
        }

        void ShowFaction()
        {
            shownFaction = faction;
            if (body == null) return;
            Material m = faction == Faction.Angel ? angelMaterial : faction == Faction.Demon ? demonMaterial : vampireMaterial;
            if (m != null) body.sharedMaterial = m;
        }

        void OnDied()
        {
            StartCoroutine(Respawn());
        }

        IEnumerator Respawn()
        {
            yield return new WaitForSeconds(respawnSeconds);
            var cc = GetComponent<CharacterController>();
            if (cc != null) cc.enabled = false;
            transform.position = spawnPoint;
            if (cc != null) cc.enabled = true;
            Health.ResetFull();
        }
    }
}
