/*
 * The Veritas - The Darkness: the watcher in space (QuakeC, server side).
 * Copyright (c) 2026 The Veritas (Helel731). All rights reserved. Our own code.
 *
 * The Darkness is the user's own alter ego: a humanoid apparition of dark mist with glowing
 * yellow eyes, sitting on a throne of dark stone that floats in empty space, watching the
 * Pugiles. Everyone in the session can see it. For now it
 * only watches: it has no powers and cannot be hurt.
 *
 * Who becomes The Darkness: only the Author. Proof is a secret key that never leaves the
 * Author's own computers, checked like a password without ever being sent:
 *   1. The Author's own copy asks for it at every start (its private settings set the
 *      userinfo flag "_darkness 1", a request, not the key, and the client cvar darkness_want).
 *   2. The server, if it has the key (cvar darkness_key, from the private file
 *      darkness_key.cfg), holds the joining player in the dark and sends a fresh random
 *      challenge: "dk_challenge <random>".
 *   3. The client-side game code (qcsrc/csqc/darkness_cs.qc), only on a copy of the game that
 *      has the key, answers with the SHA-256 fingerprint of key + challenge: "cmd dk_answer".
 *   4. The server works out the same fingerprint; only a match makes the player The Darkness.
 *      A wrong answer, or none within 6 seconds, and the player joins as a normal Pugil.
 * The key itself is never sent over the network, never stored in userinfo and never saved
 * in the game's settings; a fingerprint is useless for any other challenge. Copies of the
 * game without the key cannot answer. Only one Darkness at
 * a time.
 *
 * Controls (set by the client-side code when the player becomes The Darkness, and put back
 * when it stops being The Darkness):
 *   mouse        swing the camera round him (he keeps facing the way he last moved)
 *   W A S D      move (seated: the throne levitates along with you)
 *   SPACE / E    rise,  C / CTRL  sink
 *   R            stand up from the throne / sit back down. Away from the throne, R calls
 *                it: it dissolves into dark mist where it was and rises out of the shadows
 *                78 cm beside you; press R again to sit.
 * Standing, The Darkness hovers upright; moving fast, it flies in the superman pose.
 *
 * The models and animations: models/darkness/ (made by tools/make_darkness.py).
 */

string DK_SEATED_MDL = "models/darkness/darkness_seated.iqm";
string DK_STANDING_MDL = "models/darkness/darkness.iqm";
string DK_THRONE_MDL = "models/darkness/throne.iqm";
string DK_CROW_MDL = "models/darkness/huginn.iqm";   // Huginn, the Dark Crow (companion)

// animations (the order in the models)
float DK_SIT = 0;          // darkness_seated.iqm
float DK_SIT_FLOAT = 1;
float DK_HOVER = 0;        // darkness.iqm
float DK_FLY = 1;
float DK_STAND_UP = 2;
float DK_SIT_DOWN = 3;
float DK_TAKE_OFF = 4;     // floating upright -> flying (tips forward)
float DK_SETTLE = 5;       // flying -> floating upright (tips back up)
float DK_GLIDE = 6;        // a real walk (motion capture), for moving slowly
float DK_GLIDE_SPEED = 40; // faster than this (and not flying) he glides instead of floating still
float DK_RISE_TIME = 1.5;  // seconds the stand_up / sit_down animations last
float DK_TURN_TIME = 0.6;  // seconds the take_off / settle transitions last

// what The Darkness is doing
float DK_SEATED = 1;
float DK_RISING = 2;
float DK_STANDING = 3;
float DK_SITTING = 5;

// Where the throne waits when The Darkness arrives: the centre of the space map, facing
// north, towards the slab where the players arrive.
vector DK_SEAT = '0 0 0';
float DK_SEAT_YAW = 90;

// Standing up moves The Darkness this far from the seat (forwards, up), as in the model.
float DK_STAND_FWD = 22;
float DK_STAND_UP_Z = 16;

// Calling the throne: its near side appears 78 cm (25 units) from The Darkness's side.
// The Darkness is about 12 units wide on each side of its centre, the throne about 24.
float DK_CALL_GAP = 25;
float DK_SIT_REACH = 110;        // this close to the throne's seat, R sits down
float DK_CHALLENGE_TIME = 6;     // seconds to answer the key's challenge

float DK_SPEED_SEATED = 450;     // units per second (32 = 1 m)
float DK_SPEED_STANDING = 1400;
float DK_FLY_SPEED = 520;        // faster than this, standing: the superman pose

// ---- Huginn, the Dark Crow: perched on the left upper edge of the throne while seated ----
float HU_PERCH = 0;             // huginn.iqm animations
float HU_FLAP = 1;
vector DK_CROW_OFS = '-15 15 66';  // the left upper edge of the throne (throne-bone space: x back, y left, z up)
float HU_SIZE = 0.6;            // Huginn's size relative to The Darkness (smaller than the figure)
float HU_FLAP_GAP = 90;         // seconds between wing-beats (every minute and a half)
float HU_FLAP_TIME = 1.3;       // how long a wing-beat lasts

float PFLAGS_NOSHADOW = 1;
float PFLAGS_FULLDYNAMIC = 128;

// engine extensions used here (FTEQW)
// The engine builtins and globals used below (infokey, cvar_string, particleeffectnum,
// pointparticles, digest_hex, strzone, strunzone, strcat, tokenize_console, argv,
// clientcommand, infoget, dropclient, maxplayers, ...) are all declared in the engine's own
// generated definitions (csqc/fteextensions.qc), included ahead of this file by progs.src.
.float emiteffectnum;      // a particle effect the entity gives off all the time
.vector color;             // colour of the entity's own light (light_lev = its radius)
.float pflags;
.float scale;


.float dk_state;
.float dk_until;           // when the current animation (standing up, sitting down) ends
.float dk_yaw;             // the throne's facing during a transition
.float dk_moved;           // last time the seated Darkness moved (keeps the throne floating)
.entity dk_throne;         // the empty throne, while The Darkness is up
.float dk_verified;        // this player has proved it holds the key (for this session)
// .dk_pending (declared in veritas.qc): waiting for its answer to the challenge
.float dk_refused;         // the answer was wrong or late: a normal Pugil this session
.float dk_deadline;
.string dk_nonce;          // the challenge sent to it
.entity dk_crow;           // Huginn, while The Darkness is seated
.float hu_flap_next;       // when Huginn next beats his wings

void() DkNothing = {};
void() DkThroneRiseThink;
void() HuginnVanish;        // Huginn, the Dark Crow (defined further down)

float dk_mist;             // the particle effect "darkness.mist"
float dk_vanish;           // "darkness.vanish": the throne dissolving into / rising from shadow
float dk_crowpoof;         // "darkness.crowpoof": the small puff when Huginn comes and goes

void() DarknessPrecache =
{
	precache_model (DK_SEATED_MDL);
	precache_model (DK_STANDING_MDL);
	precache_model (DK_THRONE_MDL);
	precache_model (DK_CROW_MDL);
	dk_mist = particleeffectnum ("darkness.mist");
	dk_vanish = particleeffectnum ("darkness.vanish");
	dk_crowpoof = particleeffectnum ("darkness.crowpoof");
};

float(float a) DkAngle =
{
	while (a > 180)
		a = a - 360;
	while (a < -180)
		a = a + 360;
	return a;
};

float() DkScale =
{
	local float s;
	s = cvar ("darkness_scale");
	if (s <= 0)
		s = 1;
	return s;
};

// Is somebody else already The Darkness?
float(entity e) DkTaken =
{
	local entity o;
	o = find (world, classname, "player");
	while (o)
	{
		if (o != e && o.is_darkness)
			return TRUE;
		o = find (o, classname, "player");
	}
	return FALSE;
};

// The answer the key's holder must give to this challenge.
string(string nonce) DkExpected =
{
	return digest_hex ("SHA256", cvar_string ("darkness_key"), ":", nonce);
};

void() DkClearNonce =
{
	if (self.dk_nonce != "")
		strunzone (self.dk_nonce);
	self.dk_nonce = "";
};

void() DarknessSpawn;

// How many client slots are in use right now (Pugiles, and The Darkness if present).
float() DkClientCount =
{
	local entity e;
	local float n;
	e = find (world, classname, "player");
	while (e)
	{
		n = n + 1;
		e = find (e, classname, "player");
	}
	return n;
};

// Reserve the last slot for The Darkness, so the Author can enter any match, even a full one.
// Only on an official server (one that holds the key): when a single slot is left, a player
// who is not asking to be The Darkness is turned away, and the place is kept. A player who
// does ask but cannot answer the key's challenge is dropped again (see the refused paths
// below), so the slot cannot be squatted. A server without the key keeps every slot open to
// everyone (an empty return value lets the connection in).
string(string addr, string uinfo, string features) SV_CheckRejectConnection =
{
	if (cvar_string ("darkness_key") == "")
		return "";
	if (infoget (uinfo, "_darkness") == "1")
		return "";
	if (DkClientCount () >= cvar ("maxplayers") - 1)
		return "The server is full.\n";
	return "";
};

// On an official server, a player who asked to be The Darkness but failed the challenge is an
// impostor sitting in the reserved slot: drop them so the place is free again. Returns TRUE
// if the player was dropped (the caller must then stop). Elsewhere, or for a player who never
// asked, it does nothing and they join as a normal Pugil.
float() DkDropImpostor =
{
	if (cvar_string ("darkness_key") == "" || infokey (self, "_darkness") != "1")
		return FALSE;
	sprint (self, "The Darkness does not answer to you.\n");
	dropclient (self);
	return TRUE;
};

// Called first thing in PutClientInServer. TRUE: this player is (or may be) The Darkness and
// has been placed; FALSE: carry on and make it a normal Pugil.
float() DarknessJoin =
{
	if (self.dk_verified)
	{
		if (DkTaken (self))
		{
			sprint (self, "The Darkness is already watching this session.\n");
			return FALSE;
		}
		DarknessSpawn ();
		return TRUE;
	}
	if (self.dk_refused || self.dk_pending)
		return self.dk_pending;
	if (infokey (self, "_darkness") != "1")
		return FALSE;
	if (cvar_string ("darkness_key") == "")
	{
		sprint (self, "This session holds no place for The Darkness.\n");
		self.dk_refused = TRUE;
		return FALSE;
	}
	if (DkTaken (self))
	{
		sprint (self, "The Darkness is already watching this session.\n");
		return FALSE;
	}

	// hold the player in the dark at the throne's place, and send the challenge
	self.classname = "player";
	self.pugil_team = 0;
	self.takedamage = DAMAGE_NO;
	self.solid = SOLID_NOT;
	self.movetype = MOVETYPE_NONE;
	self.modelindex = 0;
	self.velocity = '0 0 0';
	self.view_ofs = '0 0 30';
	setorigin (self, DK_SEAT + '0 260 40');
	self.angles = '0 270 0';
	self.fixangle = TRUE;
	DkClearNonce ();
	self.dk_nonce = strzone (digest_hex ("SHA256", ftos (random ()), ftos (random ()), ftos (time), self.netname));
	self.dk_pending = TRUE;
	self.dk_deadline = time + DK_CHALLENGE_TIME;
	stuffcmd (self, strcat ("dk_challenge ", self.dk_nonce, "\n"));
	centerprint (self, "The Darkness stirs...");
	return TRUE;
};

// A player's own commands ("cmd ..."): the answer to the challenge; anything else goes on to
// the engine as usual.
void(string command) SV_ParseClientCommand =
{
	local string ans;
	tokenize_console (command);
	if (argv (0) != "dk_answer")
	{
		clientcommand (self, command);
		return;
	}
	if (!self.dk_pending)
		return;
	ans = argv (1);
	self.dk_pending = FALSE;
	if (cvar_string ("darkness_key") != "" && ans == DkExpected (self.dk_nonce))
	{
		self.dk_verified = TRUE;
		if (DkTaken (self))
		{
			sprint (self, "The Darkness is already watching this session.\n");
			self.dk_verified = FALSE;
			self.dk_refused = TRUE;
		}
	}
	else
	{
		self.dk_refused = TRUE;
		DkClearNonce ();
		if (DkDropImpostor ())    // official server: free the reserved slot
			return;
		sprint (self, "The Darkness does not answer to you.\n");
		PutClientInServer ();
		return;
	}
	DkClearNonce ();
	PutClientInServer ();
};

// Every frame while waiting for the answer: give up after a few seconds.
void() DarknessPendingThink =
{
	if (time < self.dk_deadline)
		return;
	self.dk_pending = FALSE;
	self.dk_refused = TRUE;
	DkClearNonce ();
	if (DkDropImpostor ())    // official server: free the reserved slot
		return;
	sprint (self, "No answer from the Darkness's key: you join as a Pugil.\n");
	PutClientInServer ();
};

void(entity e) DarknessRemoveThrone =
{
	if (e.dk_throne)
	{
		remove (e.dk_throne);
		e.dk_throne = world;
	}
};

void(float mdl_seated, float anim) DkModel =
{
	if (mdl_seated)
		setmodel (self, DK_SEATED_MDL);
	else
		setmodel (self, DK_STANDING_MDL);
	setsize (self, VEC_HULL_MIN, VEC_HULL_MAX);
	self.frame = anim;
};

// Arrive (or come back after "kill"): seated on the throne at its place in space.
void() DarknessSpawn =
{
	self.is_darkness = TRUE;
	self.classname = "player";
	self.pugil_team = 0;
	self.health = PUGIL_HEALTH;
	self.max_health = PUGIL_HEALTH;
	self.takedamage = DAMAGE_NO;
	self.solid = SOLID_NOT;          // nothing bumps into it, and it blocks nobody
	self.movetype = MOVETYPE_FLY;
	self.flags = FL_CLIENT;
	self.deadflag = DEAD_NO;
	self.view_ofs = '0 0 30';
	self.velocity = '0 0 0';
	self.scale = DkScale ();
	self.maxspeed = DK_SPEED_SEATED;
	self.angles = '0 0 0';
	self.angles_y = DK_SEAT_YAW;
	self.face_yaw = DK_SEAT_YAW;
	self.fixangle = TRUE;
	self.weapon = 0;
	self.items = 0;
	self.dk_state = DK_SEATED;
	self.dk_moved = 0;
	DarknessRemoveThrone (self);

	// the mist it gives off, and the faint golden light of its eyes
	self.emiteffectnum = dk_mist;
	self.light_lev = 185 * self.scale;        // the glow of the eyes, brighter
	self.color = '0.95 0.78 0.12';            // a stronger, more golden-yellow light
	self.pflags = PFLAGS_FULLDYNAMIC | PFLAGS_NOSHADOW;

	DkModel (TRUE, DK_SIT);
	setorigin (self, DK_SEAT);

	// its own camera and controls (fast flight; space rises; R for the throne), set by the
	// client-side code, which also puts them back when the player stops being The Darkness
	stuffcmd (self, "dk_role darkness\n");
	stuffcmd (self, strcat ("setface ", ftos (DK_SEAT_YAW), " cam\n"));
	centerprint (self, "You are The Darkness.\n\nWatch from your throne.\nR: stand up / sit down / call the throne\nSPACE, E: rise   C, CTRL: sink");
	bprint ("The Darkness is watching.\n");
};

// R pressed while seated: the throne stays where it is, The Darkness rises from it.
void() DkStandUp =
{
	local entity t;
	local float s;
	HuginnVanish ();                 // the crow leaves (cleanly, before the model swaps away)
	s = self.scale;
	self.dk_yaw = self.face_yaw;     // the way he faces, not the camera

	t = spawn ();
	t.classname = "darkness_throne";
	t.owner = self;
	t.movetype = MOVETYPE_NOCLIP;
	t.solid = SOLID_NOT;
	t.scale = s;
	setmodel (t, DK_THRONE_MDL);
	setsize (t, '0 0 0', '0 0 0');
	t.angles = '0 0 0';
	t.angles_y = self.dk_yaw;
	t.frame = 0;                     // float: drifting slowly in place
	setorigin (t, self.origin);
	self.dk_throne = t;

	makevectors (t.angles);
	setorigin (self, self.origin + v_forward * DK_STAND_FWD * s + '0 0 1' * DK_STAND_UP_Z * s);
	self.velocity = '0 0 0';
	self.movetype = MOVETYPE_NONE;   // held still while it stands
	DkModel (FALSE, DK_STAND_UP);
	self.dk_state = DK_RISING;
	self.dk_until = time + DK_RISE_TIME;
};

// Where The Darkness must be (standing) to sit down on its throne.
vector() DkSeatSpot =
{
	local vector a;
	a = '0 0 0';
	a_y = self.dk_throne.angles_y;
	makevectors (a);
	return self.dk_throne.origin + v_forward * DK_STAND_FWD * self.scale + '0 0 1' * DK_STAND_UP_Z * self.scale;
};

void() DkBeginSitting =
{
	if (self.dk_throne.think == DkThroneRiseThink)
	{
		self.dk_throne.velocity = '0 0 0';
		setorigin (self.dk_throne, self.dk_throne.oldorigin);
		self.dk_throne.think = DkNothing;
	}
	self.dk_yaw = self.dk_throne.angles_y;
	self.dk_throne.velocity = '0 0 0';
	setorigin (self, DkSeatSpot ());
	self.velocity = '0 0 0';
	self.movetype = MOVETYPE_NONE;
	self.angles = '0 0 0';
	self.angles_y = self.dk_yaw;
	stuffcmd (self, strcat ("setface ", ftos (self.dk_yaw), "\n"));   // turn to the throne; the camera stays free
	DkModel (FALSE, DK_SIT_DOWN);
	self.dk_state = DK_SITTING;
	self.dk_until = time + DK_RISE_TIME;
};

// The called throne rising out of the shadows: it climbs into place, then stops.
void() DkThroneRiseThink =
{
	self.velocity = '0 0 0';
	setorigin (self, self.oldorigin);
	self.think = DkNothing;
};

// R pressed while standing, away from the throne: it dissolves into dark mist where it was
// and rises out of the shadows 78 cm beside The Darkness (to its right), facing the same way.
void() DkCallThrone =
{
	local entity t;
	local vector a, dest;
	local float s;
	t = self.dk_throne;
	s = self.scale;
	pointparticles (dk_vanish, t.origin + '0 0 20' * s, '0 0 1', 1);
	a = '0 0 0';
	a_y = self.face_yaw;
	makevectors (a);
	dest = self.origin + v_right * (12 + DK_CALL_GAP + 24) * s;
	t.angles = a;
	t.oldorigin = dest;
	setorigin (t, dest - '0 0 30' * s);           // starts low in the shadows...
	t.velocity = '0 0 37.5' * s;                  // ...and rises 30 units in 0.8 seconds
	t.think = DkThroneRiseThink;
	t.nextthink = time + 0.8;
	pointparticles (dk_vanish, dest + '0 0 10' * s, '0 0 1', 1);
};

// R pressed while standing: sit down if the throne is near; otherwise call it.
void() DkSitDown =
{
	if (!self.dk_throne)
	{
		DarknessSpawn ();
		return;
	}
	if (vlen (DkSeatSpot () - self.origin) < DK_SIT_REACH * self.scale)
	{
		pointparticles (dk_mist, self.origin, '0 0 1', 1);
		DkBeginSitting ();
		return;
	}
	DkCallThrone ();
};

// ---- Huginn, the Dark Crow ----------------------------------------------------------------
// He perches on the left upper edge of the throne and watches while The Darkness is seated.
// When The Darkness rises, flies or levitates, he bursts into mist and is gone; when The
// Darkness sits again, he appears once more at his usual spot. Every minute and a half he
// beats his wings once. He is a separate entity, so everyone in the session sees him.

// Huginn's perch, in world space (his own .origin is a local offset now that he is attached
// to the throne, so it cannot be used as a world position for the mist puff).
vector() HuginnSpot =
{
	makevectors (self.face_yaw * '0 1 0');     // the throne's facing, kept level
	return self.origin
	     + v_forward * (DK_CROW_OFS_x * self.scale)
	     - v_right   * (DK_CROW_OFS_y * self.scale)
	     + v_up      * (DK_CROW_OFS_z * self.scale);
};

// A small puff of mist at Huginn's place (smaller than the throne's burst).
void() HuginnPoof =
{
	pointparticles (dk_crowpoof, HuginnSpot (), '0 0 0', 1);
};

// Huginn bursts into a small puff of mist and is gone.
void() HuginnVanish =
{
	if (!self.dk_crow)
		return;
	HuginnPoof ();
	remove (self.dk_crow);
	self.dk_crow = world;
};

// Huginn appears at his spot in a small puff of mist. He is attached to the throne bone, so
// the engine carries him with the throne every frame (he no longer falls behind when it
// floats), including the throne's own bob while levitating.
void() HuginnAppear =
{
	local entity c;
	if (self.dk_crow)
		return;
	c = spawn ();
	c.classname = "huginn";
	c.owner = self;
	c.solid = SOLID_NOT;
	c.movetype = MOVETYPE_NONE;
	setmodel (c, DK_CROW_MDL);
	c.frame = HU_PERCH;
	c.scale = self.scale * HU_SIZE;         // smaller than The Darkness
	// ride the throne: the offset is in the throne bone's own space, so it follows every move
	setattachment (c, self, "throne");
	setorigin (c, DK_CROW_OFS);
	c.angles = '0 0 0';
	self.dk_crow = c;
	HuginnPoof ();
	self.hu_flap_next = time + HU_FLAP_GAP;
};

// Each frame while seated: run Huginn's wing-beat timer (his place is kept by the attachment).
void() HuginnThink =
{
	if (self.dk_state == DK_SEATED)
	{
		if (!self.dk_crow)
			HuginnAppear ();
		else if (self.dk_crow.frame == HU_FLAP)
		{
			if (time >= self.dk_crow.dk_until)
				self.dk_crow.frame = HU_PERCH;
		}
		else if (time >= self.hu_flap_next)
		{
			self.dk_crow.frame = HU_FLAP;
			self.dk_crow.dk_until = time + HU_FLAP_TIME;
			self.hu_flap_next = time + HU_FLAP_GAP;
		}
	}
	else if (self.dk_crow)
		HuginnVanish ();
};

// Every frame, after the player has moved: pick the animation and run the transitions.
void() DarknessPostThink =
{
	local float speed, anim;

	if (self.impulse == 100)
	{
		if (self.dk_state == DK_SEATED)
			DkStandUp ();
		else if (self.dk_state == DK_STANDING)
			DkSitDown ();
	}

	speed = vlen (self.velocity);
	anim = self.frame;
	if (self.dk_state == DK_SEATED)
	{
		self.maxspeed = DK_SPEED_SEATED;
		if (speed > 40)
			self.dk_moved = time;
		if (time - self.dk_moved < 2.5)
			anim = DK_SIT_FLOAT;     // the throne levitates while moving, and a moment after
		else
			anim = DK_SIT;
	}
	else if (self.dk_state == DK_RISING)
	{
		self.angles = '0 0 0';       // facing the way the throne faces until upright
		self.angles_y = self.dk_yaw;
		if (time >= self.dk_until)
		{
			self.dk_state = DK_STANDING;
			self.movetype = MOVETYPE_FLY;
			anim = DK_HOVER;
		}
	}
	else if (self.dk_state == DK_STANDING)
	{
		self.maxspeed = DK_SPEED_STANDING;
		// cross-fade between floating upright and flying through a short tip-forward (and
		// tip-back) clip, so it never snaps between the two.
		// Slow movement is a walking glide, standing still is the idle.
		if (self.frame == DK_TAKE_OFF || self.frame == DK_SETTLE)
		{
			if (time < self.dk_until)
				anim = self.frame;          // let the transition play out
			else if (speed > DK_FLY_SPEED)
				anim = DK_FLY;
			else if (speed > DK_GLIDE_SPEED)
				anim = DK_GLIDE;
			else
				anim = DK_HOVER;
		}
		else if (speed > DK_FLY_SPEED)
		{
			if (self.frame == DK_HOVER || self.frame == DK_GLIDE)
			{
				anim = DK_TAKE_OFF;
				self.dk_until = time + DK_TURN_TIME;
			}
			else
				anim = DK_FLY;
		}
		else
		{
			if (self.frame == DK_FLY)
			{
				anim = DK_SETTLE;
				self.dk_until = time + DK_TURN_TIME;
			}
			else if (speed > DK_GLIDE_SPEED)
				anim = DK_GLIDE;
			else
				anim = DK_HOVER;
		}
	}
	else if (self.dk_state == DK_SITTING)
	{
		self.angles = '0 0 0';
		self.angles_y = self.dk_yaw;
		if (time >= self.dk_until)
		{
			// back on the throne: one model again, where the throne was
			setorigin (self, self.dk_throne.origin);
			DarknessRemoveThrone (self);
			DkModel (TRUE, DK_SIT);
			self.movetype = MOVETYPE_FLY;
			self.dk_state = DK_SEATED;
			self.dk_moved = time;
			anim = DK_SIT_FLOAT;
		}
	}
	if (anim != self.frame)
		self.frame = anim;
	// seated or standing, he faces the way he travels, not the camera, so you can orbit round
	// to see his face; while standing up or sitting down he keeps the throne's facing
	if (self.dk_state == DK_SEATED || self.dk_state == DK_STANDING)
		KeepFacing ();
	else
		self.face_yaw = self.dk_yaw;
	self.angles_x = 0;               // the body stays upright when you look up or down
	HuginnThink ();                  // Huginn perches while seated, gone while up and about
};

// Called when the player leaves (left = TRUE) or is about to become a normal Pugil.
void(float left) DarknessDisconnect =
{
	if (self.dk_pending)
	{
		self.dk_pending = FALSE;
		DkClearNonce ();
	}
	if (left)
	{
		self.dk_verified = FALSE;
		self.dk_refused = FALSE;
	}
	if (!self.is_darkness)
		return;
	HuginnVanish ();
	DarknessRemoveThrone (self);
	self.is_darkness = FALSE;
	self.emiteffectnum = 0;
	self.light_lev = 0;
	self.pflags = 0;
	self.scale = 0;
	self.modelindex = 0;
	if (!left)
		stuffcmd (self, "dk_role pugil\n");     // the Pugil's camera and keys back
	bprint ("The Darkness has gone.\n");
};
