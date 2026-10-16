/*
 * The Veritas - our own Quake definitions.
 *
 * This file replaces LibreQuake's GPL-2 defs.qc. The engine's own generated definitions come
 * first (csqc/fteextensions.qc), and this file adds only the few standard Quake fields,
 * constants and helpers our game code uses that the engine file does not already provide.
 * Everything here is either a plain fact about how the engine is addressed or our own code,
 * so The Veritas's QuakeC is no longer bound by LibreQuake's licence.
 */

#pragma noref 1

// ---- how a message is shown (the engine's print levels) ----
float PRINT_LOW    = 0;
float PRINT_MEDIUM = 1;
float PRINT_HIGH   = 2;
float PRINT_CHAT   = 3;

// ---- a player's living state ----
float DEAD_NO          = 0;
float DEAD_DYING       = 1;
float DEAD_DEAD        = 2;
float DEAD_RESPAWNABLE = 3;

// ---- whether an entity can be hurt (.takedamage) ----
float DAMAGE_NO  = 0;
float DAMAGE_YES = 1;
float DAMAGE_AIM = 2;

// ---- the standard player bounding box (Quake units; 32 = 1 m) ----
vector VEC_HULL_MIN = '-16 -16 -24';
vector VEC_HULL_MAX = '16 16 32';

// ---- a centre-screen message in three parts (wraps the engine's centerprint) ----
void(entity cl, string a, string b, string c) centerprint3 =
{
	centerprint (cl, strcat (a, b, c));
};
