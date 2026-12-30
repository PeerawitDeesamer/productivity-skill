-- VfxKit: building blocks for big client-side effects. Visual only: damage stays on the server.
-- local fx = Kit.cast(theme, cframe, { radius = 24, hit = 0.9, stop = 3.2, length = 5 })
-- Times are seconds after the cast. Every block reads its colours, shapes and motion from the theme.
-- fx.cancel() ends it early. Everything is removed at `length`.
local RunService = game:GetService("RunService")
local GuiService = game:GetService("GuiService")
local UserInputService = game:GetService("UserInputService")

local Kit = {}
local rng = Random.new()
local BUILTIN = "rbxasset://textures/particles/"
Kit.Tex = { -- ship with Roblox, no upload needed, all white so they take any tint
	glow = BUILTIN .. "explosion01_implosion_main.dds",
	ring = BUILTIN .. "explosion01_shockwave_main.dds",
	smoke = BUILTIN .. "smoke_main.dds",
	star = BUILTIN .. "sparkles_main.dds",
	bubble = BUILTIN .. "forcefield_vortex_main.dds",
	square = BUILTIN .. "SquareParticle.png",
}

-- Folder of imported Blender models (blender/showcase.py), one Model per .glb. Needed by fx.relic, fx.flame and fx.dome.
-- MeshParts: DoubleSided off, SurfaceAppearance with the ramp as ColorMap; for glowing ones (arcs, flames) a white EmissiveMaskContent.
Kit.Meshes = nil

local function out(a) return 1 - (1 - a) ^ 3 end
local function back(a) return 1 + 2.7 * (a - 1) ^ 3 + 1.7 * (a - 1) ^ 2 end
local function curve(...)
	local keys = {}
	for i, k in { ... } do keys[i] = NumberSequenceKeypoint.new(k[1], k[2]) end
	return NumberSequence.new(keys)
end
Kit.curve = curve

---------------------------------------------------------------- shapes
-- A shape returns { { part, offset, tone } }. tone 1 = body, 2 = shade, 3 = glowing accent.
-- size.Y is the length; the foot is at the origin and the tip points up. Add your own to Kit.Shape.
local function part(class, size, mesh)
	local p = Instance.new(class)
	p.Size = size
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	if mesh == Enum.MeshType.Cylinder then
		p.Shape = Enum.PartType.Cylinder -- same look, one instance fewer
	elseif mesh then
		local m = Instance.new("SpecialMesh")
		m.MeshType = mesh
		m.Parent = p
	end
	return p
end
Kit.part = part
Kit.Shape = {
	Shard = function(s)
		local list = {}
		for i = 0, 3 do
			list[i + 1] = { part("CornerWedgePart", Vector3.new(s.X / 2, s.Y, s.Z / 2)), CFrame.Angles(0, i * math.pi / 2, 0) * CFrame.new(-s.X / 4, s.Y / 2, s.Z / 4), i == 0 and 3 or i % 2 + 1 }
		end
		return list
	end,
	Crystal = function(s) -- pointed at both ends: use it for a hero that hangs or is stuck tip down
		local list = {}
		for i = 0, 7 do
			local top = i < 4
			local h = s.Y * (top and .74 or .26)
			local cf = CFrame.new(0, s.Y * .26, 0) * (top and CFrame.identity or CFrame.Angles(math.pi, 0, 0)) * CFrame.Angles(0, i * math.pi / 2, 0)
			list[i + 1] = { part("CornerWedgePart", Vector3.new(s.X / 2, h, s.Z / 2)), cf * CFrame.new(-s.X / 4, h / 2, s.Z / 4), i % 4 == 0 and 3 or i % 2 + 1 }
		end
		return list
	end,
	Petal = function(s) return { { part("Part", Vector3.new(s.X, s.Y, s.Z * .25), Enum.MeshType.Sphere), CFrame.new(0, s.Y / 2, 0), 1 } } end,
	Rock = function(s) -- dark blocks around a glowing core that shows in the gaps
		local list = { { part("Part", s * .66), CFrame.new(0, s.Y * .42, 0) * CFrame.Angles(.8, .2, .6), 3 } }
		for i = 1, 4 do list[i + 1] = { part("Part", s * (.74 - i * .05)), CFrame.new(math.cos(i * 1.7) * s.X * .14, s.Y * (.32 + i * .06), math.sin(i * 1.7) * s.Z * .14) * CFrame.Angles(i * 1.3, i * .9, i * .5), i % 2 + 1 } end
		return list
	end,
	Orb = function(s) return { { part("Part", Vector3.one * s.X, Enum.MeshType.Sphere), CFrame.new(0, s.X / 2, 0), 1 } } end,
	Blossom = function(s)
		local list = { { part("Part", Vector3.one * s.X * .22, Enum.MeshType.Sphere), CFrame.new(0, s.X * .06, 0), 3 } }
		for i = 1, 5 do
			local turn = CFrame.Angles(0, i * math.pi * .4, 0) * CFrame.Angles(math.rad(62), 0, 0)
			list[i + 1] = { part("Part", Vector3.new(s.X * .42, s.X * .55, s.X * .07), Enum.MeshType.Sphere), turn * CFrame.new(0, s.X * .3, 0), i % 2 + 1 }
		end
		return list
	end,
	Plus = function(s) -- the heal sign, centred on the origin
		return { { part("Part", Vector3.new(s.X, s.X * .3, s.X * .22)), CFrame.identity, 3 }, { part("Part", Vector3.new(s.X * .3, s.X, s.X * .22)), CFrame.identity, 3 } }
	end,
	Clockwork = function(s) -- three flat gears stacked on a glowing axle; open spokes, so the sky shows through
		local d, flat, list = s.X, CFrame.Angles(0, 0, math.pi / 2), {}
		local function add(size, cf, tone, mesh) table.insert(list, { part("Part", size, mesh), cf, tone }) end
		local cyl, ball = Enum.MeshType.Cylinder, Enum.MeshType.Sphere
		local function teeth(n, y, r, tone)
			for i = 1, n do add(Vector3.new(r * 1.5 / n * 1.6, d * .06, r * .24), CFrame.new(0, y, 0) * CFrame.Angles(0, i / n * math.pi * 2, 0) * CFrame.new(0, 0, r), tone) end
		end
		local r = d * .44
		for i = 1, 10 do add(Vector3.new(r * .66, d * .07, r * .2), CFrame.new(0, d * .05, 0) * CFrame.Angles(0, (i + .5) / 10 * math.pi * 2, 0) * CFrame.new(0, 0, r * .86), 1) end
		teeth(10, d * .05, r, 2)
		for i = 1, 3 do add(Vector3.new(r * 1.6, d * .04, r * .1), CFrame.new(0, d * .05, 0) * CFrame.Angles(0, i * math.pi / 3, 0), 2) end
		add(Vector3.new(d * .06, d * .46, d * .46), CFrame.new(0, d * .32, 0) * flat, 2, cyl)
		teeth(8, d * .32, d * .25, 1)
		add(Vector3.new(d * .06, d * .26, d * .26), CFrame.new(0, d * .54, 0) * flat, 1, cyl)
		teeth(6, d * .54, d * .15, 2)
		add(Vector3.new(d * .74, d * .07, d * .07), CFrame.new(0, d * .37, 0) * flat, 3, cyl)
		add(Vector3.one * d * .16, CFrame.new(0, d * .78, 0), 3, ball)
		return list
	end,
	Cog = function(s)
		local r = s.X / 2
		local list = { { part("Part", Vector3.new(r * .3, r * 1.5, r * 1.5), Enum.MeshType.Cylinder), CFrame.new(0, r, 0) * CFrame.Angles(0, math.pi / 2, 0), 1 },
			{ part("Part", Vector3.new(r * .36, r * .6, r * .6), Enum.MeshType.Cylinder), CFrame.new(0, r, 0) * CFrame.Angles(0, math.pi / 2, 0), 3 } }
		for i = 1, 4 do list[i + 2] = { part("Part", Vector3.new(r * .32, r * 2.04, r * .28)), CFrame.new(0, r, 0) * CFrame.Angles(0, 0, i * math.pi / 4), 2 } end -- one bar = two teeth
		return list
	end,
}

---------------------------------------------------------------- cast
function Kit.cast(theme, cframe, o)
	assert(theme, "VfxKit: no such theme")
	local R, HIT, STOP, LENGTH = o.radius, o.hit, o.stop, o.length
	local camera = workspace.CurrentCamera
	local calm = GuiService.ReducedMotionEnabled
	local q = UserInputService.PreferredInput == Enum.PreferredInput.Touch and .5 or 1
	local fx = { R = R, HIT = HIT, STOP = STOP, theme = theme, quality = q }
	local folder = Instance.new("Folder")
	folder.Name = "Vfx"
	folder.Parent = workspace
	local holder = part("Part", Vector3.one)
	holder.Transparency = 1
	holder.Parent = folder

	-- ground: height and slope, ignoring characters
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Exclude
	local skip = { folder }
	for _, p in game:GetService("Players"):GetPlayers() do if p.Character then table.insert(skip, p.Character) end end
	rays.FilterDescendantsInstances = skip
	local function floor(p)
		local hit = workspace:Raycast(p + Vector3.yAxis * 10, Vector3.yAxis * -40, rays)
		return hit and hit.Position or p
	end
	local centre = floor(cframe.Position)
	fx.centre, fx.floor = centre, floor
	holder.CFrame = CFrame.new(centre)
	local k = R * .6
	local up = (floor(centre + Vector3.zAxis * k) - floor(centre - Vector3.zAxis * k)):Cross(floor(centre + Vector3.xAxis * k) - floor(centre - Vector3.xAxis * k)).Unit
	local plane = CFrame.lookAt(centre + up * .3, centre + up * .3 + up:Cross(cframe.RightVector).Unit, up)

	-- one clock for the whole cast
	local jobs, clock, shakeNow, dead = {}, 0, 0, false
	function fx.run(t0, t1, fn, done) table.insert(jobs, { t0, math.max(t1, t0 + 1 / 60), fn, done }) end
	function fx.at(t, fn) fx.run(t, t, nil, fn) end
	function fx.ease(t0, seconds) return out(math.clamp((clock - t0) / seconds, 0, 1)) end -- 0..1, fast then slow
	local bind = "Vfx" .. game:GetService("HttpService"):GenerateGUID(false)
	local grade = Instance.new("ColorCorrectionEffect")
	grade.Parent = camera
	function fx.cancel()
		if dead then return end
		dead = true
		RunService:UnbindFromRenderStep(bind)
		grade:Destroy()
		folder:Destroy()
	end
	RunService:BindToRenderStep(bind, Enum.RenderPriority.Camera.Value + 1, function(dt)
		clock += dt
		for i = #jobs, 1, -1 do
			local j = jobs[i]
			if clock >= j[1] then
				local a = math.min(1, (clock - j[1]) / (j[2] - j[1]))
				if j[3] then j[3](a, dt) end
				if a >= 1 then
					table.remove(jobs, i)
					if j[4] then j[4]() end
				end
			end
		end
		if shakeNow > .01 then
			camera.CFrame *= CFrame.new(rng:NextNumber(-1, 1) * shakeNow, rng:NextNumber(-1, 1) * shakeNow, 0) * CFrame.Angles(0, 0, rng:NextNumber(-1, 1) * shakeNow * .012)
			shakeNow *= math.exp(-7 * dt)
		end
		if clock >= LENGTH then fx.cancel() end
	end)

	local function spot(cf)
		local a = Instance.new("Attachment")
		a.Parent = holder
		a.WorldCFrame = cf
		return a
	end
	local function drop(b) b.Attachment0:Destroy() b.Attachment1:Destroy() b:Destroy() end
	local function near() return math.clamp(1.4 - (camera.CFrame.Position - centre).Magnitude / (R * 6), 0, 1) end

	-------------------------------------------------------------- screen
	-- the world goes dark before the hit, so the colour looks bright without turning white
	-- soft = true for heals and buffs: no impact snap, no shake
	function fx.screen(dark, tint, soft)
		fx.run(0, HIT, function(a) grade.Brightness = -dark * out(a) * near() end)
		if not soft then fx.at(HIT, function()
			local n = near()
			if not calm then grade.Contrast, grade.Saturation = .45 * n, -.6 * n end -- impact frame: 2-3 frames, no white
			shakeNow = calm and 0 or R * .05 * n
		end) end
		fx.run(HIT + .05, STOP, function(a)
			grade.Contrast, grade.Saturation, grade.Brightness = 0, .12 * (1 - a), -dark * .6 * (1 - a) * near()
			grade.TintColor = Color3.new(1, 1, 1):Lerp(theme.main, tint * (1 - a) * near())
		end)
	end
	function fx.shake(t, power) fx.at(t, function() if not calm then shakeNow = math.max(shakeNow, power * near()) end end) end
	-- Brightness above about 2.5 paints a coloured dome on the floor
	function fx.light(t0, t1, height)
		local a = spot(CFrame.new(centre + Vector3.yAxis * (height or R * .4)))
		local l = Instance.new("PointLight")
		l.Color, l.Range, l.Brightness = theme.main, math.min(60, R * 1.6), 0
		l.Parent = a
		fx.run(t0, t1, function(x) l.Brightness = 2.2 * (1 - x) ^ 1.5 end, function() a:Destroy() end)
	end

	-------------------------------------------------------------- flat and tall glows (Beams)
	local function beam(a0, a1, tex, color, w0, w1, face)
		local b = Instance.new("Beam")
		b.Attachment0, b.Attachment1, b.Texture, b.Width0, b.Width1 = a0, a1, tex or "", w0, w1
		b.TextureMode, b.TextureLength, b.TextureSpeed, b.Segments = Enum.TextureMode.Stretch, 1, 0, 1
		b.FaceCamera, b.LightInfluence, b.LightEmission, b.Brightness = face, 0, .7, 1.6
		b.Color = ColorSequence.new(color)
		b.Transparency = NumberSequence.new(1)
		b.Parent = holder
		return b
	end
	-- crisp circle from four curved Beams: warning edges, shockwaves, halos. p.width is a share of R
	function fx.ring(t0, t1, r0, r1, p)
		p = p or {}
		local at, spots, beams = p.cframe or plane, {}, {}
		for i = 1, 8 do spots[i] = spot(at) end
		for i = 1, 4 do
			beams[i] = beam(spots[i * 2 - 1], spots[i * 2], nil, p.color or theme.main, 0, 0, false)
			beams[i].Segments, beams[i].ZOffset = 14, p.z or 1.5
		end
		fx.run(t0, t1, function(a)
			local r = r0 + (r1 - r0) * (p.linear and a or out(a))
			local w = R * (p.width or .05) * (p.hold and 1 or 1 - a * .8)
			local alpha = (p.alpha or 1) * (p.hold and math.min(1, a * 8, (1 - a) * 6) or (1 - a) ^ .8)
			local spun = at * CFrame.Angles(0, a * (p.spin or 0), 0)
			for i, b in beams do
				for e = 0, 1 do
					spots[i * 2 - 1 + e].WorldCFrame = spun * CFrame.Angles(0, (i + e) * math.pi / 2, 0) * CFrame.new(0, 0, r) * CFrame.Angles(math.pi / 2, 0, 0)
				end
				b.CurveSize0, b.CurveSize1, b.Width0, b.Width1 = r * .5523, r * .5523, w, w
				b.Transparency = NumberSequence.new(1 - alpha)
			end
		end, function()
			for _, b in beams do b:Destroy() end
			for _, a in spots do a:Destroy() end
		end)
	end
	-- picture lying on the ground: r0 -> r1, fades out. alpha 0..1
	function fx.disc(t0, t1, r0, r1, p)
		p = p or {}
		local a0, a1 = spot(plane), spot(plane)
		local b = beam(a0, a1, p.tex or Kit.Tex.glow, p.color or theme.main, 0, 0, false)
		b.ZOffset, b.LightEmission = p.z or 1, p.emission or .7
		fx.run(t0, t1, function(a)
			local r = (r0 + (r1 - r0) * (p.linear and a or out(a))) * 1.5 -- built-in pictures fill two thirds of their square
			a0.WorldCFrame = plane * CFrame.new(-r, 0, 0) * CFrame.Angles(math.pi / 2, 0, 0)
			a1.WorldCFrame = plane * CFrame.new(r, 0, 0) * CFrame.Angles(math.pi / 2, 0, 0)
			b.Width0, b.Width1 = r * 2, r * 2
			local alpha = (p.alpha or 1) * (p.hold and math.min(1, a * 8, (1 - a) * 5) or (1 - a) ^ 1.3)
			b.Transparency = NumberSequence.new(1 - alpha)
		end, function() drop(b) end)
	end
	-- star polygon on the ground, drawn line by line: theme.sigil = { points, step }
	function fx.sigil(t0, t1, r)
		local n, step = theme.sigil[1], theme.sigil[2]
		for i = 1, n do
			local a0, a1 = spot(plane), spot(plane)
			local b = beam(a0, a1, nil, theme.main, r * .035, r * .035, true)
			fx.run(t0, t1, function(a)
				local spin = a * .8
				local p0 = plane * CFrame.Angles(0, spin + i / n * math.pi * 2, 0) * Vector3.new(r, 0, 0)
				local p1 = plane * CFrame.Angles(0, spin + (i + step) / n * math.pi * 2, 0) * Vector3.new(r, 0, 0)
				a0.WorldPosition, a1.WorldPosition = p0, p0:Lerp(p1, math.min(1, a * 3))
				b.Transparency = NumberSequence.new(1 - math.min(1, a * 6, (1 - a) * 6))
			end, function() drop(b) end)
		end
	end
	-- column of light. The thin hot core is the only near-white thing in the effect
	function fx.pillar(t0, t1, height, width)
		for i, c in { theme.main, theme.hot } do
			local b = beam(spot(CFrame.new(centre)), spot(CFrame.new(centre + Vector3.yAxis * height)), Kit.Tex.glow, c, 0, 0, true)
			b.Texture = ""
			fx.run(t0, t1, function(a)
				local w = width * (i == 1 and 1 or .28) * math.min(1, a * 12) * (1 - a) ^ .7
				b.Width0, b.Width1 = w, w * .8
				local clear = i == 1 and .55 or .1
				b.Transparency = curve({ 0, clear }, { .6, clear + .15 }, { 1, 1 })
			end, function() drop(b) end)
		end
	end
	function fx.bolt(t, from, to, width, life)
		fx.at(t, function()
			local n, last = 9, spot(CFrame.new(from))
			for i = 1, n do
				local wobble = i < n and rng:NextUnitVector() * (from - to).Magnitude * .06 or Vector3.zero
				local nextSpot = spot(CFrame.new(from:Lerp(to, i / n) + wobble))
				for layer, c in { theme.main, theme.hot } do
					local b = beam(last, nextSpot, nil, c, 0, 0, true)
					local w = width * (layer == 1 and 1 or .35)
					b.Width0, b.Width1 = w, w
					fx.run(t, t + life, function(a)
						b.Transparency = NumberSequence.new(math.clamp(a ^ 2 + (rng:NextNumber() < .2 and .5 or 0) + (layer == 1 and .4 or 0), 0, 1))
					end, function() b:Destroy() end)
				end
				last = nextSpot
			end
		end)
	end
	-- ribbons that climb around the centre: fills the height of the screen for a few trails
	function fx.ribbons(t0, t1, n, r, height)
		for i = 1, n do
			local a0, a1 = spot(CFrame.new(centre)), spot(CFrame.new(centre))
			local tr = Instance.new("Trail")
			tr.Attachment0, tr.Attachment1, tr.Lifetime, tr.FaceCamera = a0, a1, .55, true
			tr.LightEmission, tr.LightInfluence, tr.Brightness = .6, 0, 1.5
			tr.Color = ColorSequence.new(theme.main)
			tr.Transparency, tr.WidthScale = curve({ 0, .15 }, { 1, 1 }), curve({ 0, 1 }, { 1, 0 })
			tr.Enabled = false
			tr.Parent = holder
			fx.run(t0, t1, function(a)
				local ang = i / n * math.pi * 2 + a * math.pi * 3.2
				local rr = r * (1 - .45 * a)
				local p = centre + Vector3.new(math.cos(ang) * rr, height * out(a), math.sin(ang) * rr)
				a0.WorldPosition, a1.WorldPosition = p, p + Vector3.yAxis * R * .09
				tr.Enabled = a > .02 and a < .97
			end)
		end
	end

	-------------------------------------------------------------- particles
	-- kind: "mote" (the theme's own particle), "streak", "smoke", "glow". Anything in p overrides it.
	function fx.emit(t, kind, n, p, where)
		local e = Instance.new("ParticleEmitter")
		local s = R / 24
		e.Enabled, e.Rate, e.LightInfluence = false, 0, 0
		e.Rotation, e.SpreadAngle = NumberRange.new(0, 360), Vector2.new(180, 180)
		if kind == "mote" then
			local m = theme.mote
			e.Texture, e.Size, e.LightEmission, e.Brightness = m.tex, curve({ 0, 0 }, { .1, m.size * s * 1.7 }, { .7, m.size * s * 1.3 }, { 1, 0 }), m.emission or .4, 1.4
			e.Color = ColorSequence.new(theme.accent, theme.main)
			e.Squash, e.RotSpeed = NumberSequence.new(m.squash or 0), NumberRange.new(-(m.spin or 90), m.spin or 90)
			e.Lifetime, e.Speed, e.Drag, e.Acceleration = NumberRange.new(1.4, 2.8), NumberRange.new(R * .5, R * 1.7), 2.2, theme.drift * s
		elseif kind == "streak" then
			e.Texture, e.Size, e.Squash = Kit.Tex.glow, curve({ 0, 5 * s }, { 1, 0 }), NumberSequence.new(-2.4)
			e.Orientation, e.Rotation = Enum.ParticleOrientation.VelocityParallel, NumberRange.new(90)
			e.Color, e.LightEmission, e.Brightness = ColorSequence.new(theme.hot, theme.main), .8, 2
			e.Lifetime, e.Speed, e.Drag = NumberRange.new(.35, .8), NumberRange.new(R * 1.5, R * 4), 3
		elseif kind == "smoke" then
			e.Texture, e.Size, e.LightEmission = Kit.Tex.smoke, curve({ 0, 6 * s }, { 1, 20 * s }), 0
			e.Color, e.Transparency = ColorSequence.new(theme.dark:Lerp(theme.main, .25), theme.dark), curve({ 0, .35 }, { .4, .6 }, { 1, 1 })
			e.Lifetime, e.Speed, e.Drag, e.SpreadAngle = NumberRange.new(1, 2), NumberRange.new(R * .6, R * 1.8), 3, Vector2.new(86, 180)
			e.LightInfluence, e.RotSpeed = .3, NumberRange.new(-30, 30)
		else
			e.Texture, e.Size, e.LightEmission = Kit.Tex.glow, curve({ 0, 0 }, { .15, R * 1.7 }, { 1, 0 }), .5
			e.Color, e.Transparency, e.Lifetime, e.Speed = ColorSequence.new(theme.main), curve({ 0, .35 }, { 1, 1 }), NumberRange.new(.3), NumberRange.new(0)
		end
		for key, v in p or {} do e[key] = v end
		local a = spot(CFrame.new(where or centre + Vector3.yAxis * R * .08))
		e.Parent = a
		fx.at(t, function()
			e:Emit(math.max(1, math.floor(n * q)))
			fx.at(t + e.Lifetime.Max + .1, function() a:Destroy() end)
		end)
	end
	-- energy pulled into the centre before the hit
	function fx.gather(t0, t1, n)
		local ball = part("Part", Vector3.one * R * 1.8)
		ball.Transparency, ball.CFrame, ball.Parent = 1, CFrame.new(centre + Vector3.yAxis * R * .3), folder
		local e = Instance.new("ParticleEmitter")
		e.Shape, e.ShapeStyle, e.ShapeInOut = Enum.ParticleEmitterShape.Sphere, Enum.ParticleEmitterShapeStyle.Surface, Enum.ParticleEmitterShapeInOut.Inward
		e.Texture, e.Color, e.LightEmission, e.LightInfluence, e.Brightness = Kit.Tex.glow, ColorSequence.new(theme.main, theme.accent), .8, 0, 2
		e.Orientation, e.Rotation, e.Squash = Enum.ParticleOrientation.VelocityParallel, NumberRange.new(90), NumberSequence.new(-2)
		e.Speed, e.Lifetime, e.Rate = NumberRange.new(R * 1.7), NumberRange.new(.5), n * q / (t1 - t0)
		e.Size, e.Enabled = curve({ 0, 0 }, { .5, R * .07 }, { 1, 0 }), false
		e.Parent = ball
		fx.at(t0, function() e.Enabled = true end)
		fx.at(t1, function() e.Enabled = false end)
	end

	-------------------------------------------------------------- solids (Parts)
	local function build(shape, size)
		local list = Kit.Shape[shape](size)
		for _, x in list do
			local tone = theme.tones[x[3]]
			x[1].Color, x[1].Material = tone[1], tone[2]
			x[1].Transparency = tone[3] or 0
			x[1].Parent = folder
			x[4] = x[1].Size
		end
		local s = { list = list, scale = 1 }
		function s.set(cf, scale)
			scale = math.max(.02, scale or 1)
			for _, x in list do
				if scale ~= s.scale then x[1].Size = x[4] * scale end
				x[1].CFrame = cf * CFrame.new(x[2].Position * scale) * x[2].Rotation
			end
			s.scale = scale
		end
		function s.destroy() for _, x in list do x[1]:Destroy() end end
		return s
	end
	fx.build = build
	local function cost(shape) -- Parts in one copy, so detailed shapes come in smaller numbers
		local probe = Kit.Shape[shape](Vector3.one)
		for _, x in probe do x[1]:Destroy() end
		return #probe
	end
	-- how solids leave: theme.exit = "shatter" | "implode" | "scatter" | "sink" | "unwind"
	local function leave(s, cf, delay, burst, tall)
		local t0, spin = STOP + delay, rng:NextUnitVector()
		local where = cf.Position + cf.UpVector * R * .15
		if theme.exit == "shatter" then
			fx.at(t0, s.destroy)
			fx.emit(t0, "mote", burst, { Speed = NumberRange.new(R * .3, R) }, where)
		else
			fx.run(t0, t0 + .8, function(a)
				if theme.exit == "implode" then
					s.set((cf + (centre + Vector3.yAxis * R * .4 - cf.Position) * a ^ 2) * CFrame.Angles(0, a * 4, 0), 1 - a)
				elseif theme.exit == "scatter" then
					local side = (cf.Position - centre) * Vector3.new(1, 0, 1)
					s.set((cf + side * a * .8 + Vector3.yAxis * R * .7 * a) * CFrame.fromAxisAngle(spin, a * 5), 1 - a)
				elseif theme.exit == "unwind" then -- spins faster and faster until it is gone
					s.set((cf + Vector3.yAxis * R * .25 * a ^ 2) * CFrame.Angles(0, a ^ 2 * 16, 0), 1 - a ^ 3)
				else
					s.set(cf - Vector3.yAxis * tall * 1.2 * a ^ 1.5, 1)
				end
			end, s.destroy)
		end
	end
	-- the hero: one huge shape that arrives exactly at the hit and stays until STOP
	-- theme.hero = { shape, height (x radius), from = "sky" | "bloom", flip = tip down, float = height it hovers at }
	function fx.hero()
		local h = theme.hero
		local size = Vector3.new(h.width or .4, 1, h.width or .4) * R * h.height
		local s = build(h.shape, size)
		local rest = CFrame.new(centre + Vector3.yAxis * R * (h.float or 0)) * cframe.Rotation
		if h.flip then rest = CFrame.new(centre + Vector3.yAxis * size.Y * .9) * cframe.Rotation * CFrame.Angles(math.pi, 0, math.rad(9)) end
		s.set(rest + Vector3.yAxis * 2000)
		if h.from == "sky" then
			fx.run(HIT - .22, HIT, function(a) s.set(rest + Vector3.yAxis * R * 3.2 * (1 - a)) end)
		else
			fx.run(HIT - .06, HIT + .34, function(a) s.set(rest * CFrame.Angles(0, (1 - a) * 2, 0), back(a)) end)
		end
		if h.halo then -- tilted rings around it, for shapes too dark or plain to read alone
			for i = 1, h.halo do
				local mid = CFrame.new(centre + Vector3.yAxis * R * ((h.float or 0) + h.height * .5 * (h.width or .4)))
				fx.ring(HIT, STOP + .5, R * .1, R * (h.width or .4) * h.height * (.55 + i * .2), { cframe = mid * CFrame.Angles(.35 * i, i * 2, .25), hold = true, width = .035, spin = 6, color = i == 1 and theme.hot or theme.main })
			end
		end
		if h.spin then fx.run(HIT + .34, STOP, function(a) s.set(rest * CFrame.Angles(0, a * (STOP - HIT) * h.spin, 0)) end) end
		leave(s, rest, .12, 40, size.Y + R * (h.float or 0))
	end
	-- rings of solids that burst out of the ground, outward, tallest first
	-- p.from, p.to = band as a share of R; p.len = length as a share of R; p.parts = most Parts for the whole ring (110)
	-- theme.stout = width / length. Shapes sized by width alone (Cog, Orb, Blossom) need 1
	function fx.solids(n, shape, p)
		p = p or {}
		local stout = theme.stout or .26
		n = math.min(n, (p.parts or 110) // cost(shape or theme.solid))
		n = math.floor(n * (q == 1 and 1 or .6))
		for i = 1, n do
			local out01 = (i / n) ^ .7
			local ang = i * 2.39996 -- golden angle: even spread, never a visible row
			local from, to = p.from or .34, p.to or .94
			local r = R * (from + (to - from) * out01)
			local len = R * (p.len or .8 - .4 * out01) * rng:NextNumber(.65, 1.25)
			local s = build(shape or theme.solid, Vector3.new(len * stout, len, len * stout))
			local dir = Vector3.new(math.cos(ang), 0, math.sin(ang))
			local foot = floor(centre + dir * r)
			local lean = (theme.lean or .45) * rng:NextNumber(.6, 1.3)
			local cf = CFrame.lookAt(foot, foot + dir) * CFrame.Angles(-lean, 0, 0) * CFrame.Angles(0, rng:NextNumber(0, 6), 0)
			s.set(cf - Vector3.yAxis * 2000)
			local t0 = HIT + .05 + out01 * .22
			fx.run(t0, t0 + .22, function(a) s.set(cf - cf.UpVector * len * (1 - back(a))) end)
			leave(s, cf, out01 * .25, 6, len)
		end
	end
	-- small solids thrown up and out, with gravity
	function fx.debris(n, shape)
		n = math.min(n, 60 // cost(shape or theme.solid))
		for i = 1, math.floor(n * q) do
			local s = build(shape or theme.solid, Vector3.new(.5, 1, .5) * R * rng:NextNumber(.05, .12))
			local v = Vector3.new(rng:NextNumber(-1, 1), rng:NextNumber(1.2, 2.6), rng:NextNumber(-1, 1)) * R * 1.3
			local axis, t = rng:NextUnitVector(), 0
			s.set(CFrame.new(centre - Vector3.yAxis * 2000))
			fx.run(HIT + .03, HIT + 1.5, function(a, dt)
				t += dt
				s.set(CFrame.new(centre + v * t - Vector3.yAxis * 2.2 * R * t * t) * CFrame.fromAxisAngle(axis, t * 9), a > .75 and (1 - a) * 4 or 1)
			end, s.destroy)
		end
	end
	-------------------------------------------------------------- showcase blocks (imported meshes, see Kit.Meshes)
	local function clone(source, size)
		local m = source:Clone()
		m.Anchored, m.CanCollide, m.CanQuery, m.CanTouch, m.CastShadow, m.Size = true, false, false, false, false, source.Size * size
		return m
	end
	local function pick(model, name) -- "Dial_03" -> the MeshPart, wherever the importer put it
		return assert(model:FindFirstChild(name, true), "VfxKit: no mesh " .. name)
	end
	-- show one mesh of a flipbook, hide the rest; nil hides all
	local function turn(book, i)
		local n = i and i % #book + 1
		if book.on == n then return end
		if book.on then book[book.on].Transparency = 1 end
		if n then book[n].Transparency = 0 end
		book.on = n
	end
	-- a detailed model that flies together, stands, breaks at the hit, hangs broken, and is blown away at STOP
	-- model: Model in Kit.Meshes with pieces "<Name>_00" (two digits; flipbooks use one) and lightning "<Name>_00_arc0..2"
	-- p.suck = seconds before STOP in which everything is pulled into the middle: makes the blast feel far bigger
	-- p.scale = studs per Blender unit; p.cframe = middle of the relic; p.push = spread, share of R; p.arcs = how many pieces carry lightning
	function fx.relic(t0, model, p)
		p = p or {}
		local source, scale = assert(Kit.Meshes, "VfxKit: set Kit.Meshes")[model], p.scale or R / 4
		local mid = p.cframe or CFrame.new(centre + Vector3.yAxis * R) * cframe.Rotation
		local push, pivot, list = R * (p.push or .3), CFrame.new(source:GetPivot().Position), {}
		for _, m in source:GetDescendants() do
			if m:IsA("BasePart") and m.Name:match("_%d%d$") then table.insert(list, { from = m, big = m.Size.Magnitude }) end
		end
		table.sort(list, function(a, b) return a.big > b.big end)
		local parts, frames = {}, {}
		local function add(m) table.insert(parts, m) return #parts end
		for i, x in list do
			x.part = clone(x.from, scale)
			x.part.Parent = folder
			x.id = add(x.part)
			local rest = pivot:ToObjectSpace(x.from.CFrame)
			x.rest = CFrame.new(rest.Position * scale) * rest.Rotation
			local d = x.rest.Position
			x.dir = ((d.Magnitude > .1 and d.Unit or Vector3.yAxis) + rng:NextUnitVector() * .35).Unit
			x.push, x.axis = push * rng:NextNumber(.25, 1) * (1.5 - .8 * x.big / list[1].big), rng:NextUnitVector()
			x.spin, x.late, x.phase = rng:NextNumber(.1, .5), rng:NextNumber(0, .3), rng:NextInteger(0, 11)
			if i <= (p.arcs or 61) * q and source:FindFirstChild(x.from.Name .. "_arc0", true) then -- the exporter puts lightning on the 24 biggest
				x.book, x.ids = {}, {}
				for k = 0, 2 do
					local a = pick(source, x.from.Name .. "_arc" .. k)
					local b = clone(a, scale)
					local o = x.from.CFrame:ToObjectSpace(a.CFrame)
					b.Transparency, b.Parent = 1, folder
					x.book[k + 1], x.ids[k + 1] = b, { add(b), CFrame.new(o.Position * scale) * o.Rotation }
				end
			end
		end
		local gone = STOP + 1
		local function step(t)
			local u, e = t - HIT, t - STOP
			local tick = math.floor(t * 12)
			for _, x in list do
				local cf
				local pull = p.suck and e < 0 and math.clamp(1 + e / p.suck, 0, 1) ^ 2 or 0 -- sucked in before the blast
				if u < 0 then -- flying in
					local g = math.clamp((t - t0) / (HIT - t0) * 1.7 - x.late, 0, 1)
					local r = 1 - g * g * (3 - 2 * g)
					cf = (x.rest + x.dir * R * 2.2 * r * r) * CFrame.fromAxisAngle(x.axis, r * 3)
				else -- broken: a jump, then a slow drift; at the end it leaves fast
					local jump = out(math.min(1, u / .3))
					cf = (x.rest + x.dir * x.push * (1.25 * jump + .3 * u)) * CFrame.fromAxisAngle(x.axis, x.spin * (1.1 * jump + .55 * u))
					if pull > 0 then cf = CFrame.Angles(0, 0, 1.5 * pull) * (cf - cf.Position * .72 * pull) end
					if e > 0 then cf = (cf + x.dir * R * (1.2 * e + 6 * e * e)) * CFrame.fromAxisAngle(x.axis, x.spin * e * 9) end
				end
				frames[x.id] = mid * cf
				if x.book then
					local beat = (tick + x.phase) % 7
					turn(x.book, (u < 0 and beat < 2 or u >= 0 and beat < 5) and tick * 2 + x.phase or nil)
					for _, a in x.ids do frames[a[1]] = frames[x.id] * a[2] end
				end
			end
			workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
		end
		step(t0)
		fx.run(t0, gone, function(a) step(t0 + (gone - t0) * a) end, function() for _, m in parts do m:Destroy() end end)
	end
	-- solid flames: 8 meshes "<name>_1".."<name>_8" shown in turn. Rises with a small overshoot, leaves thin and climbing, never by fading
	-- size = studs per Blender unit; p.follow = function returning a CFrame (a hand, a projectile)
	function fx.flame(t0, t1, model, name, cf, size, p)
		p = p or {}
		local source, book, base = assert(Kit.Meshes, "VfxKit: set Kit.Meshes")[model], {}, {}
		local foot = p.foot or 0 -- studs from cf to the bottom of the flame
		for i = 1, 8 do
			book[i] = clone(pick(source, name .. "_" .. i), size)
			base[i] = book[i].Size
			book[i].Transparency, book[i].CFrame, book[i].Parent = 1, CFrame.new(centre - Vector3.yAxis * 2000), folder
		end
		local phase, life = rng:NextInteger(0, 7), t1 - t0
		fx.run(t0, t1, function(a)
			local t = a * life
			local rise, thin = back(math.min(1, t / .2)), 1 - math.clamp((t - life + .6) / .6, 0, 1) ^ 1.5
			turn(book, math.floor(t * 12) + phase)
			local m = book[book.on]
			m.Size = base[book.on] * Vector3.new(thin, rise * (1.25 - .25 * thin), thin):Max(Vector3.one * .02)
			local at = p.follow and p.follow() or cf
			m.CFrame = at * CFrame.new(0, foot + m.Size.Y / 2 + (1 - thin) * base[1].Y * .5, 0)
		end, function() for i = 1, 8 do book[i]:Destroy() end end)
	end
	-- one imported mesh moved by your own function: fn(a, seconds) returns CFrame, size (Vector3 or number, 1 = as modelled times `size`)
	function fx.mesh(t0, t1, model, name, size, fn)
		local m = clone(pick(assert(Kit.Meshes, "VfxKit: set Kit.Meshes")[model], name), size)
		local base = m.Size
		m.CFrame, m.Parent = CFrame.new(centre - Vector3.yAxis * 2000), folder
		fx.run(t0, t1, function(a)
			local cf, s = fn(a, a * (t1 - t0))
			m.Size = (base * (s or 1)):Max(Vector3.one * .02)
			m.CFrame = cf
		end, function() m:Destroy() end)
	end
	-- solid ribbon spinning around an axis (mesh from showcase.swirl). spin = turns of the head, radians per second
	function fx.swirl(t0, t1, model, name, at, size, spin)
		local h = pick(assert(Kit.Meshes, "VfxKit: set Kit.Meshes")[model], name).Size.Y * size
		fx.mesh(t0, t1, model, name, size, function(a, t)
			local g, thin = out(math.min(1, t / .45)), 1 - math.clamp((a - .65) / .35, 0, 1) ^ 1.5
			local wide = (.6 + .4 * g) * thin
			return at * CFrame.Angles(0, spin * t, 0) * CFrame.new(0, h * g / 2, 0), Vector3.new(wide, g, wide)
		end)
	end
	-- glowing cracks that tear outward over the ground (mesh from showcase.fissure)
	function fx.cracks(t0, t1, model, size)
		fx.mesh(t0, t1, model, "Cracks", size, function(a, t)
			local g = out(math.min(1, t / .22)) * (1 - math.clamp((a - .8) / .2, 0, 1))
			return plane, Vector3.new(g, 1, g)
		end)
	end
	-- black shell around the fight: hides sky and far map without darkening the effect. Only for ultimates, only for players near it
	function fx.dome(t0, t1, model, r)
		if near() < .4 then return end
		local source = pick(assert(Kit.Meshes, "VfxKit: set Kit.Meshes")[model], "Dome")
		local d = clone(source, 1)
		d.Size, d.CFrame, d.Color, d.Material, d.Transparency, d.Parent = Vector3.one * R * (r or 6) * 2, CFrame.new(centre), Color3.new(0, 0, 0), Enum.Material.SmoothPlastic, 1, folder
		fx.run(t0, t1, function(a)
			local t = a * (t1 - t0)
			d.Transparency = 1 - math.min(1, t / .35, (t1 - t0 - t) / .5)
		end, function() d:Destroy() end)
	end
	return fx
end

return Kit
