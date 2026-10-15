/*
 * The Veritas - The Darkness: the watcher in space (QuakeC, server side).
 * Licence: GPL-2.
 *
 * The Darkness is the user's own alter ego: a humanoid apparition of dark mist with glowing
 * yellow eyes, sitting on a throne of dark stone that floats in space outside the Lux
 * Arena's dome, watching the Pugiles fight. Everyone in the session can see it. For now it
 * only watches: it has no powers and cannot be hurt.
 *
 * Who becomes The Darkness: a player whose (private) userinfo key "_darkness" matches the
 * server's cvar "darkness_key". Both are set by darkness.cfg, which only the user's own copy
 * of the game has; the main menu's "The Darkness" option sets the userinfo key before
 * joining or hosting a session. Only one Darkness at a time.
 *
 * Controls (bound by the menu option):
 *   mouse        look; the throne turns with you while you sit
 *   W A S D      move (seated: the throne levitates along with you)
 *   SPACE / E    rise,  C / CTRL  sink
 *   R            stand up from the throne / sit back down. If the throne is far away it
 *                flies to you first.
 * Standing, The Darkness hovers upright; moving fast, it flies in the superman pose.
 *
 * The models and animations: models/darkness/ (made by tools/make_darkness.py).
 */

string DK_SEATED_MDL = "models/darkness/darkness_seated.iqm";
string DK_STANDING_MDL = "models/darkness/darkness.iqm";
string DK_THRONE_MDL = "models/darkness/throne.iqm";

// animations (the order in the models)
float DK_SIT = 0;          // darkness_seated.iqm
float DK_SIT_FLOAT = 1;
float DK_HOVER = 0;        // darkness.iqm
float DK_FLY = 1;
float DK_STAND_UP = 2;
float DK_SIT_DOWN = 3;
float DK_RISE_TIME = 1.5;  // seconds the stand_up / sit_down animations last

// what The Darkness is doing
float DK_SEATED = 1;
float DK_RISING = 2;
float DK_STANDING = 3;
float DK_SUMMONING = 4;    // calling the throne over
float DK_SITTING = 5;

// Where the throne waits when The Darkness arrives: in space south of the dome, a little
// above the height of the castles' towers, facing north across the whole arena.
vector DK_SEAT = '0 -10400 3600';
float DK_SEAT_YAW = 90;

// Standing up moves The Darkness this far from the seat (forwards, up), as in the model.
float DK_STAND_FWD = 22;
float DK_STAND_UP_Z = 16;

float DK_SPEED_SEATED = 450;     // units per second (32 = 1 m)
float DK_SPEED_STANDING = 1400;
float DK_FLY_SPEED = 520;        // faster than this, standing: the superman pose

float PFLAGS_NOSHADOW = 1;
float PFLAGS_FULLDYNAMIC = 128;

// engine extensions used here (FTEQW)
string(entity e, string key) infokey = #80;
string(string s) cvar_string = #448;
float(string effectname) particleeffectnum = #335;
.float emiteffectnum;      // a particle effect the entity gives off all the time
.vector color;             // colour of the entity's own light (light_lev = its radius)
.float pflags;
.float scale;


.float dk_state;
.float dk_until;           // when the current animation (standing up, sitting down) ends
.float dk_yaw;             // the throne's facing during a transition
.float dk_moved;           // last time the seated Darkness moved (keeps the throne floating)
.entity dk_throne;         // the empty throne, while The Darkness is up

float dk_mist;             // the particle effect "darkness.mist"

void() DarknessPrecache =
{
	precache_model (DK_SEATED_MDL);
	precache_model (DK_STANDING_MDL);
	precache_model (DK_THRONE_MDL);
	dk_mist = particleeffectnum ("darkness.mist");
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

// Does this joining player get to be The Darkness?
float(entity e) DarknessWanted =
{
	local string key;
	local entity o;
	key = cvar_string ("darkness_key");
	if (key == "")
		return FALSE;
	if (infokey (e, "_darkness") != key)
		return FALSE;
	o = find (world, classname, "player");
	while (o)
	{
		if (o != e && o.is_darkness)
		{
			sprint (e, PRINT_HIGH, "The Darkness is already watching this session.\n");
			return FALSE;
		}
		o = find (o, classname, "player");
	}
	return TRUE;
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
	self.fixangle = TRUE;
	self.weapon = 0;
	self.items = 0;
	self.dk_state = DK_SEATED;
	self.dk_moved = 0;
	DarknessRemoveThrone (self);

	// the mist it gives off, and the faint golden light of its eyes
	self.emiteffectnum = dk_mist;
	self.light_lev = 140 * self.scale;
	self.color = '0.55 0.40 0.10';
	self.pflags = PFLAGS_FULLDYNAMIC | PFLAGS_NOSHADOW;

	DkModel (TRUE, DK_SIT);
	setorigin (self, DK_SEAT);

	// its own camera and controls (fast flight; space rises)
	stuffcmd (self, "chase_active 1\n");
	stuffcmd (self, "chase_back 170\nchase_up 40\n");
	stuffcmd (self, "cl_forwardspeed 1400\ncl_backspeed 900\ncl_sidespeed 900\ncl_upspeed 900\n");
	centerprint (self, "You are The Darkness.\n\nWatch from your throne.\nR: stand up / sit down\nSPACE, E: rise   C, CTRL: sink");
	bprint (PRINT_HIGH, "The Darkness is watching.\n");
};

// R pressed while seated: the throne stays where it is, The Darkness rises from it.
void() DkStandUp =
{
	local entity t;
	local float s;
	s = self.scale;
	self.dk_yaw = self.angles_y;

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
	self.dk_yaw = self.dk_throne.angles_y;
	self.dk_throne.velocity = '0 0 0';
	setorigin (self, DkSeatSpot ());
	self.velocity = '0 0 0';
	self.movetype = MOVETYPE_NONE;
	self.angles = '0 0 0';
	self.angles_y = self.dk_yaw;
	self.fixangle = TRUE;
	DkModel (FALSE, DK_SIT_DOWN);
	self.dk_state = DK_SITTING;
	self.dk_until = time + DK_RISE_TIME;
};

// R pressed while standing: sit down if the throne is right here; otherwise call it over.
void() DkSitDown =
{
	if (!self.dk_throne)
	{
		DarknessSpawn ();
		return;
	}
	if (vlen (DkSeatSpot () - self.origin) < 48 * self.scale)
	{
		DkBeginSitting ();
		return;
	}
	self.dk_yaw = self.angles_y;
	self.velocity = '0 0 0';
	self.movetype = MOVETYPE_NONE;   // waits in the air while the throne comes
	self.dk_state = DK_SUMMONING;
	sprint (self, PRINT_HIGH, "Your throne is coming.\n");
};

// The throne flying to The Darkness: it ends up behind and below it, facing the same way.
void() DkSummonThink =
{
	local entity t;
	local vector a, dest, d;
	local float dist, spd, turn;
	t = self.dk_throne;
	a = '0 0 0';
	a_y = self.dk_yaw;
	makevectors (a);
	dest = self.origin - v_forward * DK_STAND_FWD * self.scale - '0 0 1' * DK_STAND_UP_Z * self.scale;
	d = dest - t.origin;
	dist = vlen (d);

	// turn to face the same way as The Darkness, a bit each frame
	turn = DkAngle (self.dk_yaw - t.angles_y);
	t.angles_y = t.angles_y + turn * 0.12;

	if (dist < 6 * self.scale && fabs (turn) < 3)
	{
		t.angles_y = self.dk_yaw;
		DkBeginSitting ();
		return;
	}
	spd = dist * 2.5;
	if (spd > 1600)
		spd = 1600;
	if (spd < 60)
		spd = 60;
	t.velocity = normalize (d) * spd;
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
		self.fixangle = TRUE;        // facing the way the throne faces until upright
		self.angles = '0 0 0';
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
		if (speed > DK_FLY_SPEED)
			anim = DK_FLY;
		else
			anim = DK_HOVER;
	}
	else if (self.dk_state == DK_SUMMONING)
	{
		anim = DK_HOVER;
		DkSummonThink ();
	}
	else if (self.dk_state == DK_SITTING)
	{
		self.fixangle = TRUE;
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
	self.angles_x = 0;               // the body stays upright when you look up or down
};

void() DarknessDisconnect =
{
	if (!self.is_darkness)
		return;
	DarknessRemoveThrone (self);
	self.is_darkness = FALSE;
	self.emiteffectnum = 0;
	self.light_lev = 0;
	self.pflags = 0;
	self.scale = 0;
	self.modelindex = 0;
	bprint (PRINT_HIGH, "The Darkness has gone.\n");
};
