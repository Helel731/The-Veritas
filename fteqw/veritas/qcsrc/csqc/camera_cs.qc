/*
 * The Veritas - the third-person camera (client-side QuakeC, CSQC).
 * Copyright (c) 2026 The Veritas (Helel731). All rights reserved. Our own code.
 *
 * A free-orbit camera, for every character (not only The Darkness). The mouse swings the
 * camera around the character on an invisible sphere - behind, to the sides, and round to the
 * FRONT so you see their face - while the body itself turns to face the way it is moving
 * rather than the way you are looking. So while you stand still you can orbit right around to
 * look at yourself from the front; while you move, the body faces its travel and the movement
 * is relative to the camera.
 *
 * Because this file renders the whole screen (CSQC_UpdateView), the engine no longer draws its
 * own view or status bar, so we draw a small HUD here too (a crosshair, and the health for a
 * Pugil). The Darkness watches with no HUD.
 *
 * Tunables (cvars, safe to change live): cam_dist (how far back), cam_height (how high above),
 * cam_eye (the eye height on the body). The Darkness sits further back (set in darkness_cs.qc).
 */

float RAD2DEG = 57.29578;        // 180 / pi

float g_bodyyaw;                 // the way the body faces (its travel), kept between frames
float g_haveyaw;                 // has g_bodyyaw been set yet?

// Each input frame: work out which way the body should face from the movement keys and the
// way the camera looks. Standing still, the body keeps its facing (so you can orbit round it).
void() CSQC_Input_Frame =
{
	local float fwd, side, rel;
	fwd = input_movevalues_x;
	side = input_movevalues_y;
	if (fwd != 0 || side != 0)
	{
		rel = atan2 (side, fwd) * RAD2DEG;       // the travel direction, relative to the camera
		g_bodyyaw = input_angles_y - rel;         // ...turned into a world facing
		g_haveyaw = TRUE;
	}
	else if (!g_haveyaw)
	{
		g_bodyyaw = input_angles_y;               // first frame: face where we look
		g_haveyaw = TRUE;
	}
};

// A small crosshair and, for a Pugil, the health.
void(float vw, float vh) CamHud =
{
	local vector c;
	c = [vw * 0.5, vh * 0.5, 0];
	drawfill (c - '6 1 0', '12 2 0', '0.85 0.85 0.9', 0.6, 0);
	drawfill (c - '1 6 0', '2 12 0', '0.85 0.85 0.9', 0.6, 0);
	if (!cvar ("dk_active"))
	{
		local float hp;
		hp = getstatf (STAT_HEALTH);
		drawstring ([24, vh - 40, 0], strcat ("Health  ", ftos (hp)), '14 14 0', '0.9 0.85 0.55', 0.9, 0);
	}
};

// Every video frame: place and draw the orbit camera, then the HUD.
void(float vw, float vh, float notmenu) CSQC_UpdateView =
{
	local vector vang, eye, want;
	local entity pl;
	local float dist, hgt;

	clearscene ();
	setproperty (VF_AFOV, cvar ("fov"));

	// the body faces its travel, not the camera, so you can orbit round to its front. This
	// applies to The Darkness too (the server keeps the same facing for everyone else to see).
	pl = findfloat (world, entnum, player_localentnum);
	if (pl && g_haveyaw)
	{
		pl.angles_x = 0;
		pl.angles_y = g_bodyyaw;
		pl.angles_z = 0;
	}

	addentities (MASK_ENGINE);
	// The engine marks the local player (the view entity) as a mirror-only model, so it is
	// hidden in the normal view. Clearing the view entity (0) un-hides it, so we actually see
	// our own character - The Darkness, or a Pugil - in third person.
	setproperty (VF_VIEWENTITY, 0);

	// the camera orbits the character, in the direction the mouse is looking
	vang = getproperty (VF_CL_VIEWANGLES);
	eye = pmove_org + '0 0 1' * cvar ("cam_eye");
	dist = cvar ("cam_dist");
	if (dist <= 0)
		dist = 150;
	hgt = cvar ("cam_height");
	makevectors (vang);
	want = eye - v_forward * dist + '0 0 1' * hgt;

	// don't let the camera pass through walls: pull it in to the first thing it hits
	traceline (eye, want, MOVE_NOMONSTERS, pl);
	if (trace_fraction < 1)
		want = eye + (want - eye) * trace_fraction + v_forward * 8;

	setproperty (VF_ORIGIN, want);
	setproperty (VF_ANGLES, vang);
	renderscene ();

	if (notmenu)
		CamHud (vw, vh);
};
