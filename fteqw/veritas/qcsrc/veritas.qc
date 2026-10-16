/*
 * The Veritas - game code for FTEQW (QuakeC, server side).
 * Copyright (c) 2026 The Veritas (Helel731). All rights reserved.
 * This file is our own code. It no longer uses LibreQuake's GPL-2 defs.qc: the engine's own
 * generated definitions (csqc/fteextensions.qc) and our veritas_defs.qc provide what it needs.
 *
 * Milestone 1: the Lux Arena as a two-team multiplayer map.
 *   - players are shared out between two teams as they join;
 *   - each team spawns on its own platform in its base ward, facing the centre;
 *   - Pugiles have 600 health, walk, jump and fall like normal;
 *   - anyone who falls off the floating island is put back at their base.
 * The camera is third-person (set in default.cfg). Pugil abilities, the Key's
 * shield, climbing, the Vampire cloak and Solis/Luna come in later milestones.
 *
 * The Darkness, the watcher in space, is in darkness.qc.
 */

.float pugil_team;       // 1 = west base (concentric castle), 2 = east base (bastion fort)
.float next_hint;

float PUGIL_HEALTH = 600;
float FALL_LIMIT = -6000;   // below the island's underside: respawn

// The Darkness (darkness.qc)
.float is_darkness;
.float dk_pending;
void() DarknessPrecache;
float() DarknessJoin;
void() DarknessPostThink;
void() DarknessPendingThink;
void(float left) DarknessDisconnect;

// ---------------------------------------------------------------- the world

void() main = {};

void() worldspawn =
{
	precache_model ("progs/player.mdl");
	precache_sound ("player/plyrjmp8.wav");
	precache_sound ("player/land.wav");
	precache_sound ("player/land2.wav");
	precache_sound ("misc/water1.wav");
	precache_sound ("misc/water2.wav");

	// light style 0 = normal light; 1 = gentle torch flicker (for later use)
	lightstyle (0, "m");
	lightstyle (1, "mmnmmommommnonmmonqnmmo");

	DarknessPrecache ();
};

// Map entities that are only for the map compiler or for us to read.
void() info_player_start = {};
void() info_player_deathmatch = {};    // keeps its "team" key (1 or 2)
void() light = { remove (self); };
void() misc_model = { remove (self); };

void() StartFrame = {};
void() SetNewParms = {};
void() SetChangeParms = {};

// ---------------------------------------------------------------- teams

float(float t) TeamCount =
{
	local entity e;
	local float n;
	n = 0;
	e = find (world, classname, "player");
	while (e)
	{
		if (e.pugil_team == t)
			n = n + 1;
		e = find (e, classname, "player");
	}
	return n;
};

string(float t) TeamName =
{
	if (t == 1)
		return "the West (Concentric Castle)";
	return "the East (Bastion Fort)";
};

// The next spawn point of team t after e, going round to the first again at the end.
entity(entity e, float t) NextSpawn =
{
	local entity start;
	start = e;
	do
	{
		e = find (e, classname, "info_player_deathmatch");
		if (e.team == t)
			return e;
	} while (e != start);
	return start;
};

// Is another Pugil standing on this spawn point?
float(entity spot) SpawnTaken =
{
	local entity e;
	e = findradius (spot.origin, 48);
	while (e)
	{
		if (e.classname == "player" && e != self)
			return TRUE;
		e = e.chain;
	}
	return FALSE;
};

// A free spawn point for team t: start at a random one of its five and take the first
// that nobody is standing on, so two Pugiles never spawn inside each other. If all
// five are taken, the random one is used anyway.
entity(float t) PickSpawn =
{
	local entity e, first;
	local float n, r;
	n = 0;
	e = find (world, classname, "info_player_deathmatch");
	while (e)
	{
		if (e.team == t)
			n = n + 1;
		e = find (e, classname, "info_player_deathmatch");
	}
	if (n == 0)
		return find (world, classname, "info_player_start");

	first = NextSpawn (world, t);
	r = floor (random () * n);
	while (r > 0)
	{
		first = NextSpawn (first, t);
		r = r - 1;
	}
	e = first;
	do
	{
		if (!SpawnTaken (e))
			return e;
		e = NextSpawn (e, t);
	} while (e != first);
	return first;
};

// ---------------------------------------------------------------- clients

void() ClientConnect =
{
	bprint (self.netname);
	bprint (" entered the Lux Arena\n");
};

void() ClientDisconnect =
{
	bprint (self.netname);
	bprint (" left the Lux Arena\n");
	DarknessDisconnect (TRUE);
	self.pugil_team = 0;
	self.solid = SOLID_NOT;   // no longer blocks a spawn point (see SpawnTaken)
};

void() PutClientInServer =
{
	local entity spot;

	// the user's alter ego, watching from space (darkness.qc)
	if (DarknessJoin ())
		return;
	DarknessDisconnect (FALSE);   // in case this player was The Darkness until now

	if (!self.pugil_team)
	{
		self.classname = "player";
		if (TeamCount (1) <= TeamCount (2))
			self.pugil_team = 1;
		else
			self.pugil_team = 2;
		// Quake colours: team 1 in crimson, team 2 in blue
		if (self.pugil_team == 1)
			stuffcmd (self, "color 4 4\n");
		else
			stuffcmd (self, "color 13 13\n");
	}
	spot = PickSpawn (self.pugil_team);

	self.classname = "player";
	self.health = PUGIL_HEALTH;
	self.max_health = PUGIL_HEALTH;
	self.takedamage = DAMAGE_AIM;
	self.solid = SOLID_SLIDEBOX;
	self.movetype = MOVETYPE_WALK;
	self.flags = FL_CLIENT | FL_JUMPRELEASED;
	self.deadflag = DEAD_NO;
	self.view_ofs = '0 0 22';
	self.velocity = '0 0 0';
	self.angles = spot.angles;
	self.fixangle = TRUE;
	self.weapon = 0;
	self.items = 0;
	self.frame = 0;
	self.maxspeed = 0;       // the server's normal speed (sv_maxspeed)

	setmodel (self, "progs/player.mdl");
	setsize (self, VEC_HULL_MIN, VEC_HULL_MAX);
	setorigin (self, spot.origin + '0 0 1');

	centerprint3 (self, "The Lux Arena\n\nYou fight for ", TeamName (self.pugil_team), "");
};

void() ClientKill =
{
	PutClientInServer ();
};

void() PlayerJump =
{
	if (self.waterlevel >= 2)
	{
		self.velocity_z = 100;
		return;
	}
	if (!(self.flags & FL_ONGROUND))
		return;
	if (!(self.flags & FL_JUMPRELEASED))
		return;    // no pogo-sticking
	self.flags = self.flags - (self.flags & FL_JUMPRELEASED);
	// With QuakeWorld-style physics (sv_nqplayerphysics 0, our default) the engine does the
	// jump itself; with classic NetQuake physics the game code has to.
	if (cvar ("sv_nqplayerphysics") != 0)
	{
		self.flags = self.flags - (self.flags & FL_ONGROUND);
		self.button2 = 0;
		self.velocity_z = self.velocity_z + 270;
	}
	sound (self, CHAN_AUTO, "player/plyrjmp8.wav", 1, ATTN_NORM);
};

void() PlayerPreThink =
{
	if (self.dk_pending)
	{
		DarknessPendingThink ();   // waiting for the answer to the key's challenge
		return;
	}
	if (self.is_darkness)
		return;          // The Darkness flies: no jumping, no falling off

	if (self.button2)
		PlayerJump ();
	else
		self.flags = self.flags | FL_JUMPRELEASED;

	// Fell off the floating island: back to your base.
	if (self.origin_z < FALL_LIMIT)
	{
		PutClientInServer ();
		// after respawning, so it replaces the "You fight for..." greeting
		centerprint (self, "You fell from the Lux Arena.\nBack to your base.");
	}
};

void() DebugTraceAhead;

// A Pugil's body faces the way it is travelling (not the way the camera looks), so with the
// free-orbit camera you can turn right around and see its front. Other players see this too.
// Standing still, it keeps its facing.
void() PugilFacing =
{
	local vector hv;
	hv = self.velocity;
	hv_z = 0;
	if (vlen (hv) > 40)
		self.angles = vectoangles (hv);
	self.angles_x = 0;
	self.angles_z = 0;
};

void() PlayerPostThink =
{
	if (self.is_darkness)
		DarknessPostThink ();
	else
		PugilFacing ();
	if (self.impulse == 99)
		DebugTraceAhead ();
	self.impulse = 0;
};

// ---------------------------------------------------------------- debug tools

void(vector start, vector mn, vector mx, vector end, float nomonsters, entity forent) tracebox = #90;

// impulse 99: trace the Pugil's collision box half a metre forward and report what it hits
// (to that player only).
void() DebugTraceAhead =
{
	local vector dir;
	makevectors (self.v_angle);
	dir = v_forward;
	dir_z = 0;
	dir = normalize (dir);
	tracebox (self.origin, self.mins, self.maxs, self.origin + dir * 16, FALSE, self);
	sprint (self, "TRACE origin ");
	sprint (self, vtos (self.origin));
	sprint (self, " frac ");
	sprint (self, ftos (trace_fraction));
	sprint (self, " startsolid ");
	sprint (self, ftos (trace_startsolid));
	sprint (self, " allsolid ");
	sprint (self, ftos (trace_allsolid));
	sprint (self, " normal ");
	sprint (self, vtos (trace_plane_normal));
	sprint (self, " ent ");
	sprint (self, trace_ent.classname);
	sprint (self, " flags ");
	sprint (self, ftos (self.flags));
	sprint (self, " movetype ");
	sprint (self, ftos (self.movetype));
	sprint (self, "\n");
};
