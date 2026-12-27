-- Team heal: a circle that heals four times. Heal.play("Sakura", casterCFrame, 24)
-- Visual only, on each client. The server heals at Heal.TICKS; the edge ring is the real heal radius.
-- Fourth argument (optional): the characters the server is healing. Without it, every player inside the circle is marked.
local Players = game:GetService("Players")
local Kit = require(script.Parent:WaitForChild("VfxKit"))
local Themes = require(script.Parent:WaitForChild("VfxThemes"))
local Heal = { TICKS = { .7, 1.4, 2.1, 2.8 } }

local function rootsInside(centre, radius, targets)
	local list = targets
	if not list then
		list = {}
		for _, player in Players:GetPlayers() do
			if player.Character then table.insert(list, player.Character) end
		end
	end
	local roots = {}
	for _, character in list do
		local root = character:FindFirstChild("HumanoidRootPart")
		if root and ((root.Position - centre) * Vector3.new(1, 0, 1)).Magnitude <= radius then table.insert(roots, root) end
	end
	return roots
end

-- one healed ally: ring at the feet, motes up the body, a plus sign that rises above the head
local function mark(fx, t, root)
	local R = fx.R
	fx.ring(t, t + .5, 1, 4, { cframe = CFrame.new(fx.floor(root.Position) + Vector3.yAxis * .4), width = .4 / R })
	fx.emit(t, "mote", 8, {
		Speed = NumberRange.new(5, 11), SpreadAngle = Vector2.new(35, 35), Lifetime = NumberRange.new(.6, 1.1),
	}, root.Position - Vector3.yAxis * 2)
	local plus = fx.build("Plus", Vector3.one * 1.8)
	fx.run(t, t + .65, function(a)
		if not root.Parent then return end
		local at = root.Position + Vector3.yAxis * (3.6 + 2.6 * a)
		local eye = workspace.CurrentCamera.CFrame.Position
		plus.set(CFrame.lookAt(at, Vector3.new(eye.X, at.Y, eye.Z)), math.min(1, a * 8, (1 - a) * 3))
	end, plus.destroy)
end

function Heal.play(name, cframe, radius, targets)
	local R, TICKS = radius or 24, Heal.TICKS
	local HIT, LAST = TICKS[1], TICKS[#TICKS]
	local STOP = LAST + .25
	local theme = Themes[name]
	if not theme then
		warn("Heal: no theme named " .. tostring(name) .. ", using Sakura")
		theme = Themes.Sakura
	end
	local fx = Kit.cast(theme, cframe, { radius = R, hit = HIT, stop = STOP, length = 5.6 })
	local rise = theme.drift * .4 + Vector3.yAxis * R * .2

	-- 1 gather: the world dims a little, the healing circle is drawn and stays until the last tick
	fx.screen(.09, .1, true)
	fx.ring(0, STOP, R, R, { hold = true, width = .035 })
	fx.disc(0, STOP, R, R, { hold = true, alpha = .4, z = 0 })
	fx.sigil(.05, STOP, R * .86)
	fx.gather(.05, HIT - .1, 45)

	-- 2 bloom: the hero opens above the team on the first tick
	fx.hero()
	fx.pillar(HIT, HIT + .9, R * 5, R * .4)
	fx.emit(HIT, "glow", 1)
	fx.ring(HIT, HIT + .8, R * .1, R * 1.5, { width = .08, alpha = .7, color = theme.hot })
	fx.solids(36, nil, { from = .88, to = .98, len = .26, parts = 70 }) -- a low wreath on the edge, clear of the players

	-- 3 ticks: the same wave each time, so four heals can be counted
	-- built at the tick itself: fewer instances alive at once, and allies are marked where they are now
	for i, t in TICKS do
		fx.at(t, function()
			fx.ring(t, t + .6, R * .1, R, { width = .11 })
			fx.disc(t, t + .55, R * .25, R, { alpha = .6 })
			fx.light(t, t + .6, R * .3)
			for j = 1, 6 do
				local turn = (j + i * .5) / 6 * math.pi * 2
				local from = fx.centre + Vector3.new(math.cos(turn), .04, math.sin(turn)) * R * (j % 2 == 0 and .75 or .4)
				fx.emit(t, "mote", 8, {
					Speed = NumberRange.new(R * .2, R * .6), SpreadAngle = Vector2.new(28, 28), Acceleration = rise, Drag = 1,
					Lifetime = NumberRange.new(1, 1.8),
				}, from)
			end
			for n, root in rootsInside(fx.centre, R, targets) do
				if n > 8 then break end
				mark(fx, t, root)
			end
		end)
	end

	-- 4 rest: ribbons climb around the team, motes drift down from the hero
	fx.ribbons(HIT + .15, STOP, 5, R * .95, R * 1.4)
	for _, t in { HIT + .35, HIT + 1.4 } do
		fx.emit(t, "mote", 36, { Speed = NumberRange.new(R * .2, R * .8) }, fx.centre + Vector3.yAxis * R * 1.1)
	end

	-- 5 exit: one last wave, then the theme decides how it leaves
	fx.ring(STOP, STOP + .8, R * .3, R * 1.4, { width = .07 })
	fx.emit(STOP + .1, "mote", 60, { Lifetime = NumberRange.new(1.2, 2.2) }, fx.centre + Vector3.yAxis * R * .7)
	return fx.cancel
end

return Heal
