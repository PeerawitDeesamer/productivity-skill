-- Example effect: a leap that slams the ground. Slam.play("Ice", landingCFrame, 24)
-- Order is the whole trick: quiet -> pull in -> hit -> eruption -> rest -> exit. One new thing per beat.
local Kit = require(script.Parent:WaitForChild("VfxKit"))
local Themes = require(script.Parent:WaitForChild("VfxThemes"))
local Slam = { HIT = 0.9 } -- the server deals damage at this moment

function Slam.play(name, cframe, radius)
	local R, HIT = radius or 24, Slam.HIT
	local fx = Kit.cast(Themes[name], cframe, { radius = R, hit = HIT, stop = 3.3, length = 6 })
	-- 1 warning: the outer edge is the real damage radius
	fx.screen(.12, .16)
	fx.ring(0, HIT, R, R, { hold = true })
	fx.ring(.1, HIT, R, R * .1, { hold = true, linear = true, width = .025 })
	fx.disc(0, HIT, R * .7, R * .7, { hold = true, alpha = .3 })
	fx.sigil(.05, HIT + .5, R * .86)
	fx.gather(.1, HIT - .12, 70)
	-- 2 hit: the hero lands, everything else reacts to it
	fx.hero()
	fx.pillar(HIT, HIT + .7, R * 5, R * .5)
	fx.emit(HIT, "glow", 1)
	fx.emit(HIT, "streak", 60)
	fx.light(HIT, 3.3)
	-- 3 eruption: rings run outward, solids chase them
	fx.ring(HIT, HIT + .55, R * .1, R * 2, { width = .16, color = fx.theme.hot })
	fx.ring(HIT + .1, HIT + .9, R * .1, R * 1.6, { width = .1 })
	fx.disc(HIT, HIT + .7, R * .3, R * 1.3)
	fx.solids(22)
	fx.debris(18)
	fx.emit(HIT + .05, "smoke", 18)
	fx.emit(HIT + .08, "mote", 90)
	-- 4 rest: calm, but the ground still glows and something still climbs
	fx.disc(HIT + .1, 4.2, R, R, { hold = true, alpha = .55, z = 0 })
	fx.ribbons(HIT + .3, 3.3, 4, R * .95, R * 1.5)
	fx.emit(HIT + 1, "mote", 40, { Speed = NumberRange.new(R * .1, R * .5) })
	-- 5 exit: the theme decides how it leaves
	fx.ring(3.3, 4.1, R * .3, R * 1.5, { width = .08 })
	fx.emit(3.35, "mote", 50)
	fx.shake(3.3, R * .015)
	return fx.cancel
end

return Slam
