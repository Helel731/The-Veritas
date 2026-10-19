/*
 * The Veritas - game code for FTEQW (QuakeC, server side).
 * Copyright (c) 2026 The Veritas (Helel731). All rights reserved.
 * This file is our own code. It no longer uses LibreQuake's GPL-2 defs.qc: the engine's own
 * generated definitions (csqc/fteextensions.qc) and our veritas_defs.qc provide what it needs.
 *
 * The world is empty space for now (maps/darkspace.map): the stars, The Darkness's throne at
 * the centre, and a floating slab of dark stone where players arrive.
 *   - players are shared out between two teams as they join;
 *   - each team arrives on the slab at its own points, facing the throne;
 *   - Pugiles have 600 health, walk, jump and fall like normal;
 *   - anyone who falls off the slab is put back on it.
 * The camera is third-person (our own, in the client-side code).
 *
 * The Darkness, the watcher in space, is in darkness.qc.
 */

.float pugil_team;       // 1 or 2 (the map's arrival points carry the team number)
.float next_hint;
.float face_yaw;         // the way the body faces (see KeepFacing)

float PUGIL_HEALTH = 600;
float FALL_LIMIT = -1500;   // well below the slab, above the bottom of the sky: respawn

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
		return "the West";
	return "the East";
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
	bprint (" arrived\n");
};

void() ClientDisconnect =
{
	bprint (self.netname);
	bprint (" left\n");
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
	self.face_yaw = spot.angles_y;
	self.fixangle = TRUE;
	stuffcmd (self, strcat ("setface ", ftos (spot.angles_y), " cam\n"));   // body and camera face the throne
	self.weapon = 0;
	self.items = 0;
	self.frame = 0;
	self.maxspeed = 0;       // the server's normal speed (sv_maxspeed)

	setmodel (self, "progs/player.mdl");
	setsize (self, VEC_HULL_MIN, VEC_HULL_MAX);
	setorigin (self, spot.origin + '0 0 1');

	centerprint3 (self, "The Veritas\n\nYou fight for ", TeamName (self.pugil_team), "");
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

	// Fell off the slab into the void: back onto it.
	if (self.origin_z < FALL_LIMIT)
	{
		PutClientInServer ();
		// after respawning, so it replaces the "You fight for..." greeting
		centerprint (self, "You fell into the void.\nBack onto the stone.");
	}
};

void() DebugTraceAhead;

// The body faces the way it is travelling (not the way the camera looks), so with the
// free-orbit camera you can turn right around and see its front. Standing still, it keeps
// the facing it had. Used for Pugils and The Darkness alike; other players see it too.
// (The engine would otherwise turn the body to match the camera every frame, so the facing
// is kept in face_yaw and put back each time.)
void() KeepFacing =
{
	local vector hv;
	hv = self.velocity;
	hv_z = 0;
	if (vlen (hv) > 40)
		self.face_yaw = vectoyaw (hv);
	self.angles = '0 0 0';
	self.angles_y = self.face_yaw;
};

void() PlayerPostThink =
{
	if (self.is_darkness)
		DarknessPostThink ();
	else
		KeepFacing ();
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
