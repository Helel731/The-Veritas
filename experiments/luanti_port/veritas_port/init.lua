-- The Veritas - a test port to Luanti (an experiment, not the game).
-- Places The Darkness on his throne with Huginn perched on it and the Stone Wand at his hip,
-- and a second Darkness beside it showing one move at a time, so the models can be judged
-- in this engine. The models come from fteqw/tools/export_luanti.py.

local moves = dofile(minetest.get_modpath("veritas_port") .. "/moves.lua")
local FPS = 20
local SHOW = minetest.settings:get("veritas_show_move") or "aim"

local function mesh_entity(name, def)
	def.initial_properties = def.initial_properties or {}
	local p = def.initial_properties
	p.visual = "mesh"
	p.physical = false
	p.pointable = true
	p.static_save = false
	minetest.register_entity("veritas_port:" .. name, def)
end

mesh_entity("darkness", {initial_properties = {
	mesh = "veritas_darkness.glb",
	textures = {"veritas_darkness_body.png", "veritas_darkness_eyes.png"},
	visual_size = {x = 1, y = 1},
	backface_culling = false,
	glow = 0,
}})
mesh_entity("throne", {initial_properties = {
	mesh = "veritas_throne.glb", textures = {"veritas_throne.png"}, backface_culling = false,
}})
mesh_entity("huginn", {initial_properties = {
	mesh = "veritas_huginn.glb", textures = {"veritas_huginn_feathers.png", "veritas_huginn_eyes.png"},
	visual_size = {x = 0.6, y = 0.6}, backface_culling = false,
}})
mesh_entity("wand", {initial_properties = {
	mesh = "veritas_wand.glb", textures = {"veritas_wand.png"}, backface_culling = false,
	-- carried on a bone, it takes on the bone's own scaling as well, so it is enlarged to match
	visual_size = {x = 3.2, y = 3.2},
}})

local function play(obj, model, move, loop)
	local r = moves[model][move]
	obj:set_animation({x = r.x, y = r.y}, FPS, 0, loop ~= false)
end

local function wand_on(obj, bone)
	local w = minetest.add_entity(obj:get_pos(), "veritas_port:wand")
	if w then w:set_attach(obj, bone, {x = 0, y = 0, z = 0}, {x = 0, y = 0, z = 0}) end
	return w
end

local placed = false
local function place_scene(base)
	if placed then return end
	placed = true
	-- a floor of dark stone under them
	for x = -6, 8 do for z = -6, 6 do
		minetest.set_node({x = base.x + x, y = base.y - 1, z = base.z + z}, {name = "basenodes:stone"})
	end end
	for x = -6, 8 do for z = -6, 6 do for y = 0, 6 do
		minetest.set_node({x = base.x + x, y = base.y + y, z = base.z + z}, {name = "air"})
	end end end
	-- the throne, with The Darkness seated on it (his "sit" move is made relative to the throne)
	local tp = {x = base.x, y = base.y - 0.5 + 0.2, z = base.z}
	minetest.add_entity(tp, "veritas_port:throne")
	local seated = minetest.add_entity(tp, "veritas_port:darkness")
	if seated then play(seated, "darkness", "sit"); wand_on(seated, "wand_hip") end
	local crow = minetest.add_entity({x = tp.x - 0.47, y = tp.y + 2.06, z = tp.z + 0.47}, "veritas_port:huginn")
	if crow then play(crow, "huginn", "perch") end
	-- a second Darkness standing beside the throne, wand in hand
	local sp = {x = base.x + 1.0, y = base.y - 0.5 + 1.25, z = base.z - 3.2}
	local standing = minetest.add_entity(sp, "veritas_port:darkness")
	if standing then
		play(standing, "darkness", SHOW)
		wand_on(standing, "wand_hand")
	end
end

-- camera views for the screenshots: {position, yaw, pitch}
local VIEWS = {
	{{x = 6.5, y = 1.2, z = -1.0}, math.pi / 2, 0.08},
	{{x = 4.0, y = 1.5, z = 3.5}, math.pi * 0.75, 0.15},
	{{x = 3.6, y = 0.8, z = -4.0}, math.pi * 0.35, 0.05},
	{{x = 2.6, y = 1.6, z = 0.6}, math.pi * 0.55, 0.2, 0.0},    -- close on the throne, at night
}

minetest.register_on_joinplayer(function(player)
	player:hud_set_flags({hotbar = false, healthbar = false, crosshair = false, wielditem = false,
		breathbar = false, minimap = false, basic_debug = false, chat = false})
	player:set_physics_override({gravity = 0, speed = 0})
	local privs = minetest.get_player_privs(player:get_player_name())
	privs.fly = true
	minetest.set_player_privs(player:get_player_name(), privs)
	minetest.set_timeofday(tonumber(minetest.settings:get("veritas_time") or "0.55"))
	local base = {x = 0, y = 10, z = 0}
	minetest.after(1, function() place_scene(base) end)
	for i, v in ipairs(VIEWS) do
		minetest.after(3 + (i - 1) * 6, function()
			local p = v[1]
			player:set_pos({x = base.x + p.x, y = base.y + p.y - 1.5, z = base.z + p.z})
			player:set_look_horizontal(v[2])
			player:set_look_vertical(v[3])
			if v[4] then minetest.set_timeofday(v[4]) end
		end)
	end
end)
