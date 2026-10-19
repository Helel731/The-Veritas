/*
 * The Veritas - client-side game code (CSQC) for The Darkness.
 * Copyright (c) 2026 The Veritas (Helel731). All rights reserved. Our own code.
 *
 * This runs on every player's computer, but does something only on the Author's own copy of
 * the game, the one whose private settings set the cvar darkness_key:
 *
 *   dk_challenge <random>   sent by the server when a player asks to be The Darkness.
 *                           If this copy holds the key and is asking to be The Darkness
 *                           (cvar darkness_want 1), it answers with the SHA-256
 *                           fingerprint of key + ":" + challenge. The key itself is never sent.
 *   dk_role darkness        sent by the server when the player becomes The Darkness: its
 *                           camera (further back), flying speeds, SPACE to rise, R for the
 *                           throne. Remembered in the cvar dk_active.
 *   dk_role pugil           sent when it stops being The Darkness: the normal camera, speeds
 *                           and keys come back.
 * If the player left a session while being The Darkness, the normal settings come back the
 * next time the game connects anywhere (CSQC_Init).
 *
 * The engine still draws the game and the status bar itself: this code only adds commands.
 * Build: fteqcc -srcfile veritas/qcsrc/csqc/csprogs.src  (writes veritas/csprogs.dat)
 */

void() DkRolePugil =
{
	localcmd ("set cam_dist 150\nset cam_height 45\nset cam_eye 22\n");   // the Pugil's camera
	localcmd ("cl_forwardspeed 400\ncl_backspeed \"\"\ncl_sidespeed 400\ncl_upspeed 400\n");
	localcmd ("bind SPACE +jump\nunbind r\n");
	localcmd ("set dk_active 0\n");
};

void() DkRoleDarkness =
{
	localcmd ("set cam_dist 260\nset cam_height 70\nset cam_eye 30\n");   // further back, to take him in
	localcmd ("cl_forwardspeed 1400\ncl_backspeed 900\ncl_sidespeed 900\ncl_upspeed 900\n");
	localcmd ("bind SPACE +moveup\nbind r \"impulse 100\"\n");
	localcmd ("set dk_active 1\n");
};

void(float apilevel, string enginename, float engineversion) CSQC_Init =
{
	registercommand ("dk_challenge");
	registercommand ("dk_role");
	registercommand ("setface");      // the server turning the body (see camera_cs.qc)
	if (cvar ("dk_active"))
		DkRolePugil ();     // left a session as The Darkness: back to normal first
};

float(string cmd) CSQC_ConsoleCommand =
{
	local string key;
	tokenize_console (cmd);
	if (argv (0) == "dk_challenge")
	{
		key = cvar_string ("darkness_key");
		if (!cvar ("darkness_want"))
			return TRUE;     // not asking to be The Darkness: stay silent
		if (key == "")
		{
			localcmd ("cmd dk_answer -\n");   // asking, but not the Author's copy: say so at once
			return TRUE;
		}
		localcmd (strcat ("cmd dk_answer ", digest_hex ("SHA256", key, ":", argv (1)), "\n"));
		return TRUE;
	}
	if (argv (0) == "setface")
	{
		CamSetFace (stof (argv (1)), argv (2) == "cam");
		return TRUE;
	}
	if (argv (0) == "dk_role")
	{
		if (argv (1) == "darkness")
			DkRoleDarkness ();
		else
			DkRolePugil ();
		return TRUE;
	}
	return FALSE;
};
