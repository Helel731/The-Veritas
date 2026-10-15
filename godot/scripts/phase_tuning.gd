## The Veritas - how strongly each phase helps or hurts each faction.
## Placeholder numbers to test; the design doc lists them as open.
class_name PhaseTuning
extends Resource

enum Faction { ANGEL, DEMON, VAMPIRE }
enum Phase { NEUTRAL, SOLIS, LUNA }

## Angels under Solis, Demons under Luna.
@export_range(0.0, 0.5) var balanced_buff := 0.10
## Vampires under Luna.
@export_range(0.0, 0.5) var minimal_buff := 0.04
## Angels under Luna, Demons under Solis, and Vampires under Solis early in a match.
@export_range(0.0, 0.5) var minor_debuff := 0.06
## How much of the Vampires' Solis debuff is left at max level (0 = it fades away).
@export_range(0.0, 1.0) var vampire_debuff_floor := 0.0


## Power multiplier for a Pugil, e.g. 1.10 = +10%. strength01: 0 at level 1, 1 at max level.
func multiplier(faction: Faction, phase: Phase, strength01: float) -> float:
	match phase:
		Phase.SOLIS:
			match faction:
				Faction.ANGEL: return 1.0 + balanced_buff
				Faction.DEMON: return 1.0 - minor_debuff
				Faction.VAMPIRE: return 1.0 - minor_debuff * lerpf(1.0, vampire_debuff_floor, clampf(strength01, 0.0, 1.0))
		Phase.LUNA:
			match faction:
				Faction.ANGEL: return 1.0 - minor_debuff
				Faction.DEMON: return 1.0 + balanced_buff
				Faction.VAMPIRE: return 1.0 + minimal_buff
	return 1.0
