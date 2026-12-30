-- One theme = one row of data. An effect never names a colour or a shape itself.
-- dark, main, accent, hot: main is saturated; hot is main at about 20% strength, never pure white.
-- tones: { body, shade, glowing accent } as { colour, material, transparency }. Only tone 3 is Neon, and never a pale colour.
-- mote: the theme's own particle. drift: where loose particles go afterwards (studs/s², at radius 24).
local rgb, M = Color3.fromRGB, Enum.Material
local P = "rbxasset://textures/particles/"

return {
	Ice = { -- hard, sharp, falls from above and breaks like glass
		dark = rgb(14, 32, 62), main = rgb(52, 150, 255), accent = rgb(120, 220, 255), hot = rgb(214, 240, 255),
		tones = { { rgb(116, 190, 236), M.Glacier }, { rgb(52, 112, 186), M.Glacier }, { rgb(40, 150, 255), M.Neon } },
		solid = "Shard", lean = .5, hero = { shape = "Crystal", height = 1.7, width = .4, from = "sky", flip = true },
		mote = { tex = P .. "sparkles_main.dds", size = 1.1 }, drift = Vector3.new(0, -7, 0),
		sigil = { 6, 2 }, exit = "shatter",
	},
	Void = { -- heavy and black, bends inward, swallowed at the end
		dark = rgb(12, 4, 24), main = rgb(126, 40, 255), accent = rgb(214, 70, 255), hot = rgb(232, 205, 255),
		tones = { { rgb(16, 8, 28), M.SmoothPlastic }, { rgb(48, 20, 86), M.Slate }, { rgb(140, 30, 255), M.Neon } },
		solid = "Shard", lean = -.5, hero = { shape = "Orb", height = 1.5, width = .42, from = "bloom", float = .7, halo = 3 },
		mote = { tex = P .. "SquareParticle.png", size = .55 }, drift = Vector3.new(0, 10, 0),
		sigil = { 7, 3 }, exit = "implode",
	},
	Sakura = { -- soft and round, opens like a flower, carried off by wind
		dark = rgb(84, 30, 58), main = rgb(255, 92, 158), accent = rgb(255, 160, 196), hot = rgb(255, 226, 236),
		tones = { { rgb(255, 136, 180), M.SmoothPlastic }, { rgb(240, 96, 152), M.SmoothPlastic }, { rgb(255, 186, 60), M.Neon } },
		solid = "Petal", lean = .8, hero = { shape = "Blossom", height = 1.5, width = 1, from = "bloom", float = .45, spin = .5 },
		mote = { tex = P .. "explosion01_implosion_main.dds", size = 1.5, squash = 1.1, spin = 160, emission = .1 }, drift = Vector3.new(9, -3, 4),
		sigil = { 5, 2 }, exit = "scatter",
	},
	Inferno = { -- rough rock with fire inside, sinks back into the ground
		dark = rgb(40, 12, 6), main = rgb(255, 84, 14), accent = rgb(255, 160, 30), hot = rgb(255, 232, 176),
		tones = { { rgb(46, 34, 32), M.Basalt }, { rgb(84, 44, 32), M.Slate }, { rgb(255, 78, 8), M.Neon } },
		solid = "Rock", lean = .3, hero = { shape = "Rock", height = .95, width = 1, from = "sky" },
		mote = { tex = P .. "explosion01_implosion_main.dds", size = .7, emission = .8 }, drift = Vector3.new(0, 14, 0),
		sigil = { 8, 3 }, exit = "sink",
	},
	Steampunk = { -- brass and copper clockwork around teal aether; puffs steam, winds itself up and is gone
		dark = rgb(38, 25, 15), main = rgb(22, 205, 170), accent = rgb(255, 182, 84), hot = rgb(206, 250, 238),
		tones = { { rgb(200, 142, 58), M.Metal }, { rgb(142, 76, 42), M.Metal }, { rgb(0, 214, 172), M.Neon } },
		solid = "Cog", stout = 1, lean = .15, hero = { shape = "Clockwork", height = 1.6, width = 1, from = "bloom", float = .45, spin = 1.4 },
		mote = { tex = P .. "smoke_main.dds", size = 1.6, spin = 50, emission = .2 }, drift = Vector3.new(0, 9, 0),
		sigil = { 12, 5 }, exit = "unwind",
	},
}
