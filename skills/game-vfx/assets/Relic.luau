-- Example showcase ultimate: Relic.play("Steampunk", cframe, 24, "Clock"). Needs Kit.Meshes (see VfxKit).
-- assemble -> whole -> strike, hangs broken -> sucked in, near silence -> blast three times the size -> dust
local Kit = require(script.Parent:WaitForChild("VfxKit"))
local Themes = require(script.Parent:WaitForChild("VfxThemes"))
local Relic = { HIT = 1.6, BLAST = 4 } -- the server deals damage at HIT, or at both

function Relic.play(name, cframe, radius, model)
	local R, HIT, BLAST = radius or 24, Relic.HIT, Relic.BLAST
	local fx = Kit.cast(Themes[name], cframe, { radius = R, hit = HIT, stop = BLAST, length = 6 })
	local u = R / 4 -- studs per Blender unit
	local foot = CFrame.new(fx.centre) * cframe.Rotation
	local mid = fx.centre + Vector3.yAxis * R * 1.2
	fx.dome(0, 5.7, model)
	fx.screen(.05, .08)
	fx.ring(0, HIT, R, R, { hold = true })
	fx.relic(0, model, { suck = .5, cframe = CFrame.new(mid) * cframe.Rotation * CFrame.Angles(.16, -.34, 0) })
	for i, t in { HIT - .3, HIT, HIT + .55, HIT + 1.1, HIT + 1.6 } do
		local side = Vector3.new(math.cos(i * 2.4), 0, math.sin(i * 2.4)) * R * .6
		fx.bolt(t, mid + side + Vector3.yAxis * R * 1.6, mid + side * .4, R * .03, .22)
	end
	fx.emit(HIT, "streak", 34, nil, mid)
	fx.light(HIT, BLAST, R)
	fx.cracks(HIT, BLAST, model, u * .8)
	-- blast
	fx.cracks(BLAST, 5.8, model, u * 1.5)
	fx.flame(BLAST, 5.6, model, "Core", foot, u * 2.4)
	fx.flame(BLAST + .05, 5.6, model, "Core", foot * CFrame.new(-R * .5, 0, R * .3), u * 1.5)
	fx.flame(BLAST + .1, 5.6, model, "Core", foot * CFrame.new(R * .5, 0, R * .3), u * 1.6)
	for i, spin in { 5.5, -4, 7 } do fx.swirl(BLAST + i * .05, 5.4, model, "Swirl" .. i - 1, foot, u * 1.9, spin) end
	for i = 1, 6 do
		local at = foot * CFrame.Angles(0, i / 6 * math.pi * 2, 0)
		fx.flame(BLAST + .05, 5.5, model, "Dust", at, u * 1.2, { follow = function() return at * CFrame.new(0, 0, -R * 1.5 * fx.ease(BLAST, 1.3)) end })
	end
	for i = 1, 4 do fx.bolt(BLAST + i * .02, mid, mid + Vector3.new(math.cos(i * 1.6), .2, math.sin(i * 1.6)) * R * 2, R * .04, .32) end
	fx.emit(BLAST, "glow", 1, nil, mid)
	fx.emit(BLAST, "streak", 90, nil, mid)
	fx.shake(BLAST, R * .09)
	return fx.cancel
end

return Relic
