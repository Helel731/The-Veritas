// The Veritas - a plain test HUD and test keys. Replace with the real HUD later.
//   F1  change your Pugil's faction (Angel / Demon / Vampire)
//   F2  skip to the next phase change
//   F3  retro look on/off
//   F4  let you see your own Vampire as an enemy would
//   [ ] level down / up (Vampires' Solis debuff shrinks as they level)
//   Esc free the mouse (click to capture it again)
using UnityEngine;

namespace Veritas
{
    public class DebugHUD : MonoBehaviour
    {
        public PugilStats player;
        public RetroScreen retro;

        GUIStyle box, big;

        void Update()
        {
            var pm = PhaseManager.Instance;
            if (InputShim.Pressed(DebugKey.F1) && player != null) player.faction = (Faction)(((int)player.faction + 1) % 3);
            if (InputShim.Pressed(DebugKey.F2) && pm != null) pm.SkipToNextChange();
            if (InputShim.Pressed(DebugKey.F3) && retro != null) retro.retroEnabled = !retro.retroEnabled;
            if (InputShim.Pressed(DebugKey.F4) && player != null)
            {
                var vc = player.GetComponent<VampireConcealment>();
                if (vc != null) vc.previewAsEnemy = !vc.previewAsEnemy;
            }
            if (player != null)
            {
                if (InputShim.Pressed(DebugKey.LevelDown)) player.level = Mathf.Max(1, player.level - 1);
                if (InputShim.Pressed(DebugKey.LevelUp)) player.level = Mathf.Min(PugilStats.MaxLevel, player.level + 1);
            }
        }

        static string Clock(float t)
        {
            int s = Mathf.Max(0, Mathf.FloorToInt(t));
            return (s / 60).ToString("00") + ":" + (s % 60).ToString("00");
        }

        void OnGUI()
        {
            if (box == null)
            {
                box = new GUIStyle(GUI.skin.box) { alignment = TextAnchor.UpperLeft, fontSize = 15, richText = true };
                box.padding = new RectOffset(12, 12, 10, 10);
                big = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.UpperCenter, fontSize = 22, richText = true };
            }

            var pm = PhaseManager.Instance;
            if (pm != null)
            {
                string phase;
                switch (pm.CurrentPhase)
                {
                    case Phase.Solis: phase = "<color=#ffcf6a>SOLIS shines</color>"; break;
                    case Phase.Luna: phase = "<color=#a9c2ff>LUNA shines</color>"; break;
                    default: phase = "<color=#9a94b0>Veiled: both spheres dim</color>"; break;
                }
                string next = pm.CurrentPhase == Phase.Neutral ? "reveal in " : "change in ";
                GUI.Label(new Rect(0, 12, Screen.width, 60), Clock(pm.MatchTime) + "   " + phase + "   <size=15>(" + next + Clock(pm.TimeToNextChange) + ")</size>", big);
            }

            if (player == null) return;
            var vc = player.GetComponent<VampireConcealment>();
            string text =
                "<b>" + player.pugilName + "</b>   " + player.faction + "   level " + player.level + "\n" +
                "Health " + Mathf.CeilToInt(player.Health.Current) + " / " + player.Health.max + "\n" +
                "Phase effect " + Percent(player.PhaseMultiplier) + "\n";
            if (player.faction == Faction.Vampire && vc != null)
                text += "Concealment " + Mathf.RoundToInt(vc.Concealment * 100f) + "%   light " + Mathf.RoundToInt(vc.LightLevel * 100f) + "%" +
                        (vc.UnderCanopy ? "   (under canopy)" : "   (in the open)") + "\n";
            if (player.Health.IsDead) text += "<color=#ff6060>Zapped. Respawning...</color>\n";
            text += "\n<size=12>WASD move · Shift sprint · Space jump · push into the obelisk to climb\n" +
                    "F1 faction · F2 next phase · F3 retro look · F4 see yourself as an enemy · [ ] level · Esc mouse</size>";
            GUI.Box(new Rect(12, Screen.height - 190, 560, 178), text, box);
        }

        static string Percent(float m)
        {
            int p = Mathf.RoundToInt((m - 1f) * 100f);
            return p == 0 ? "none" : (p > 0 ? "+" : "") + p + "%";
        }
    }
}
