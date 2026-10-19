/*
 * The Veritas - the third-person camera (client-side QuakeC, CSQC).
 * Copyright (c) 2026 The Veritas (Helel731). All rights reserved. Our own code.
 *
 * A free-orbit camera, for every character (The Darkness included). The mouse swings the
 * camera around the character on an invisible sphere - behind, to the sides, and round to the
 * FRONT so you see their face - while the body itself faces the way it is actually moving.
 * When it stops, it keeps that facing, so you can orbit right round to look at its face.
 *
 * How: the engine draws a player facing the direction the player "looks", and sends that
 * direction to the server, which is why the body used to turn with the camera. So the camera
 * keeps its own direction here (g_camyaw, g_campitch), taken from the mouse, and the engine's
 * "look" direction is set to the body's facing (g_bodyyaw) every frame. Everyone - you, the
 * other players and the server - then sees the body facing its travel, and Huginn stays on
 * the throne where it really is. The movement keys stay relative to the camera.
 *
 * Because this file renders the whole screen (CSQC_UpdateView), the engine no longer draws its
 * own view or status bar, so we draw a small HUD here too (a crosshair, and the health for a
 * Pugil). The Darkness watches with no HUD.
 *
 * Tunables (cvars, safe to change live): cam_dist (how far back), cam_height (how high above),
 * cam_eye (the eye height on the body). The Darkness sits further back (set in darkness_cs.qc).
 * Zoom: the mouse wheel moves the camera in (up) or out (down), gliding smoothly, from close
 * enough to see the face (ZOOM_MIN of the normal distance) to far out (ZOOM_MAX).
 * The server can turn the body with the console command "setface <yaw> [cam]" (cam: put the
 * camera behind it too), sent when a player arrives or The Darkness sits back on his throne.
 */

float RAD2DEG = 57.29578;        // 180 / pi

float g_bodyyaw;                 // the way the body faces (sent to the server and drawn)
float g_camyaw;                  // the way the camera looks (from the mouse)
float g_campitch;
float g_setyaw;                  // the "look" direction we last handed to the engine
float g_setpitch;
float g_started;                 // have the angles above been set up yet?

float ZOOM_MIN = 0.3;            // closest: 0.3 of the normal camera distance
float ZOOM_MAX = 3;              // furthest: three times the normal distance
float ZOOM_STEP = 1.15;          // each wheel notch moves in or out by this much
var float g_zoom = 1;                // the zoom now (it glides towards g_zoomwant)
var float g_zoomwant = 1;            // the zoom the wheel has asked for

// An angle brought into -180..180.
float(float a) AngleNorm =
{
	while (a > 180)
		a = a - 360;
	while (a < -180)
		a = a + 360;
	return a;
};

// Read how far the mouse has moved since last time into the camera's angles, then hand the
// engine the body's facing as the "look" direction again.
void() CamTrackMouse =
{
	local vector cur;
	local float dy, dp;
	cur = getproperty (VF_CL_VIEWANGLES);
	if (!g_started)
	{
		g_camyaw = cur_y;
		g_campitch = cur_x;
		g_bodyyaw = cur_y;
		g_started = TRUE;
	}
	else
	{
		dy = AngleNorm (cur_y - g_setyaw);
		dp = AngleNorm (cur_x - g_setpitch);
		if (fabs (dy) > 90)
		{
			// a jump this big is the server turning us (arriving), not the mouse: start there
			g_camyaw = cur_y;
			g_bodyyaw = cur_y;
		}
		else
		{
			g_camyaw = AngleNorm (g_camyaw + dy);
			g_campitch = bound (-80, g_campitch + dp, 80);
		}
	}
	setproperty (VF_CL_VIEWANGLES, [0, g_bodyyaw, 0]);
	g_setyaw = g_bodyyaw;
	g_setpitch = 0;
};

// "setface <yaw> [cam]" from the server: turn the body (and with "cam", the camera) to face yaw.
void(float yaw, float withcam) CamSetFace =
{
	g_bodyyaw = yaw;
	if (withcam)
	{
		g_camyaw = yaw;
		g_campitch = 10;
	}
	g_started = TRUE;
	setproperty (VF_CL_VIEWANGLES, [0, g_bodyyaw, 0]);
	g_setyaw = g_bodyyaw;
	g_setpitch = 0;
};

// Each input frame: the body faces the way it is actually travelling (so it holds still while
// The Darkness stands up or sits down), and the movement keys - meant relative to the camera -
// are turned to be relative to the body, which is the direction the engine sends.
void() CSQC_Input_Frame =
{
	local float fwd, side, len, wish, relb;
	local vector v;
	CamTrackMouse ();
	fwd = input_movevalues_x;
	side = input_movevalues_y;
	v = pmove_vel;
	v_z = 0;
	if ((fwd != 0 || side != 0) && vlen (v) > 30)
		g_bodyyaw = vectoyaw (v);
	if (fwd != 0 || side != 0)
	{
		wish = g_camyaw - atan2 (side, fwd) * RAD2DEG;   // where the keys point, in the world
		relb = (g_bodyyaw - wish) / RAD2DEG;             // ...seen from the body
		len = vlen ([fwd, side, 0]);
		input_movevalues_x = len * cos (relb);
		input_movevalues_y = len * sin (relb);
		input_angles_x = g_campitch;     // flying follows the camera up and down
	}
	else
		input_angles_x = 0;
	input_angles_y = g_bodyyaw;
	input_angles_z = 0;
};

// The mouse wheel zooms the camera in and out. (Called only while playing, not in menus or
// the console.)
float(float evtype, float scanx, float chary, float devid) CSQC_InputEvent =
{
	if (evtype != IE_KEYDOWN)
		return FALSE;
	if (scanx == K_MWHEELUP)
	{
		g_zoomwant = max (ZOOM_MIN, g_zoomwant / ZOOM_STEP);
		return TRUE;
	}
	if (scanx == K_MWHEELDOWN)
	{
		g_zoomwant = min (ZOOM_MAX, g_zoomwant * ZOOM_STEP);
		return TRUE;
	}
	return FALSE;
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
	local float dist, hgt;

	CamTrackMouse ();               // before the entities are added, so the body is drawn facing its travel
	clearscene ();
	setproperty (VF_AFOV, cvar ("fov"));
	addentities (MASK_ENGINE);
	// The engine marks the local player (the view entity) as a mirror-only model, so it is
	// hidden in the normal view. Clearing the view entity (0) un-hides it, so we actually see
	// our own character - The Darkness, or a Pugil - in third person.
	setproperty (VF_VIEWENTITY, 0);

	// the camera orbits the character, in the direction the mouse has swung it
	vang = [g_campitch, g_camyaw, 0];
	eye = pmove_org + '0 0 1' * cvar ("cam_eye");
	dist = cvar ("cam_dist");
	if (dist <= 0)
		dist = 150;
	hgt = cvar ("cam_height");
	// zoom: glide towards the distance the wheel asked for
	g_zoom = g_zoom + (g_zoomwant - g_zoom) * min (1, clframetime * 10);
	dist = dist * g_zoom;
	hgt = hgt * g_zoom;
	makevectors (vang);
	want = eye - v_forward * dist + '0 0 1' * hgt;

	// don't let the camera pass through walls: pull it in to the first thing it hits
	traceline (eye, want, MOVE_NOMONSTERS, world);
	if (trace_fraction < 1)
		want = eye + (want - eye) * trace_fraction + v_forward * 8;

	setproperty (VF_ORIGIN, want);
	setproperty (VF_ANGLES, vang);
	renderscene ();

	if (notmenu)
		CamHud (vw, vh);
};
