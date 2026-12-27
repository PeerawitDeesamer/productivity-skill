-- Paste into execute_luau (Client, during Play) between video_capture start and stop.
-- Edit the first four lines. Each cast takes SECONDS + 0.3; cast i starts at about i * (SECONDS + 0.3) + 0.4 in the video.
local EFFECT, THEMES, SECONDS, R = "Slam", { "Ice", "Void" }, 6.2, 24
local CAMERA, LOOK = Vector3.new(0, 22, 56), Vector3.new(0, 12, 0) -- from the target; about a player's view
local HOURS = { 14, 20 } -- day and night take turns
local AT = Vector3.new(0, 0, -60)

local RS, Run, L = game.ReplicatedStorage, game:GetService("RunService"), game.Lighting
local cam, base = workspace.CurrentCamera, workspace:FindFirstChild("Baseplate")
if base then base.Material, base.Color = Enum.Material.Grass, Color3.fromRGB(86, 110, 66) end
L.OutdoorAmbient = Color3.fromRGB(110, 115, 130)
local man = Instance.new("Part") -- player-sized block for scale, on the edge of the radius
man.Anchored, man.Size, man.Color, man.CFrame, man.Parent = true, Vector3.new(3, 5, 1.5), Color3.new(.8, .6, .3), CFrame.new(AT + Vector3.new(R * .6, 2.5, R * .8)), workspace
cam.CameraType = Enum.CameraType.Scriptable
local view = CFrame.lookAt(AT + CAMERA, AT + LOOK)
Run:BindToRenderStep("PreviewCam", Enum.RenderPriority.Camera.Value, function() cam.CFrame = view end)
local report = {}
for i, name in THEMES do
	L.ClockTime = HOURS[(i - 1) % #HOURS + 1]
	task.wait(.3)
	local t0, frames, worst, most = os.clock(), 0, 0, 0
	local ok, err = pcall(function() require(RS[EFFECT]).play(name, CFrame.new(AT), R) end)
	while os.clock() - t0 < SECONDS do
		worst = math.max(worst, Run.RenderStepped:Wait())
		frames += 1
		local f = frames % 15 == 0 and workspace:FindFirstChild("Vfx")
		if f then most = math.max(most, #f:GetDescendants()) end
	end
	table.insert(report, { theme = name, ok = ok, err = err and tostring(err), fps = math.floor(frames / SECONDS), worstMs = math.floor(worst * 1000), instances = most, leftover = workspace:FindFirstChild("Vfx") ~= nil })
end
Run:UnbindFromRenderStep("PreviewCam")
man:Destroy()
return game:GetService("HttpService"):JSONEncode(report)
