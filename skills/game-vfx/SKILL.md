---
name: game-vfx
description: Use when making, fixing, re-theming or judging visual effects for a game - ultimates, slams, spells, boss attacks, heals, auras, explosions, portals, hit sparks, warning circles - or when an effect looks weak, cheap, washed out to white, messy, laggy or like every other effect. Also for ทำ VFX, เอฟเฟกต์, สกิลอลังการ, ท่าไม้ตาย, เปลี่ยนธีมเอฟเฟกต์.
---

# Game VFX

Spectacle is contrast: dark before bright, still before violent, one huge shape among many small ones. More particles never fixes a weak effect. **Never call an effect done before looking at a contact sheet of it running.**

**Team (standing request from the user):** you are the lead. Once the decisions are made, start the `game-helper` agent (Sonnet) with one brief for all the small, clear pieces, then check the result yourself and improve it. Only a single edit in a single file is done without a helper. Helper table and brief: `game-director`. If you are the helper, ignore this.

**Models come from Blender (user's rule, 2026-12-27).** Every solid shape in an effect (hero, crystals, petals, rocks, gears, debris) is sculpted in Blender with `game-modeler` and imported as a mesh. The Part-built shapes in `Kit.Shape` are grey-block stand-ins for timing only: replace each with a builder that clones the imported mesh before calling the effect finished. Particle pictures (glow, smoke, star, ring) are made in Blender too: the built-in `rbxasset://` files in `Kit.Tex` and in each theme's `mote.tex` are stand-ins. Reuse pictures the game already made in Blender before making new ones. Ask before uploading.

Blender sources: `blender/sakura.py` (pattern for a shape fused into one skin: closed pieces, voxel union, smooth, drop pockets, colour by position) and `blender/pictures.py` (soft glow, star, ring, smoke). Results are in `art/`; `.blend` files are not in git, so rebuild them with the script. `blender/preview_sakura.py` renders a moving preview: show the user that before asking to upload. Run: `Blender -b -P <script> -- <out folder>`. Every script must print `1 piece(s), 0 open edges`.

## Quality bar (user's rule)

- **One piece:** each shape is one continuous surface. Where shapes or layers meet, they blend; no visible intersections, flicker or hard cut edges.
- **Smooth:** soft shading, colour gradients and eased motion. Nothing pops in or out.
- **One tone:** every layer belongs to the theme's palette.
- **Mood:** pick one per theme and let shape, motion and colour all follow it.
- **Depth:** dark, middle and light layers, in front of and behind the hero.

| Mood | Shape | Motion | Colour |
|---|---|---|---|
| Fierce | Sharp, leaning, uneven | Sudden hit, short hold, fast scatter | Strong contrast, deep darks |
| Gentle | Round, open, curved | Slow bloom, drift, long fade | Soft gradients, close values |
| Calm | Few, large, balanced | Slow and steady, long stillness | Deep, muted, one bright accent |

## Card (write before code)

Effect · theme · mood · radius (= the real damage radius) · hit time (= the server's `Strike` time) · hero shape · how it leaves · what the player must read from it

Theme from the user's words. None given? Offer three that fit the game, in one question.

## Build from the kit

Copy `assets/VfxKit.luau`, `VfxThemes.luau` and the nearest example (`Slam.luau` one hit, `Heal.luau` several ticks) into one folder in ReplicatedStorage. Add to them, do not rewrite them. If the game already has effect modules or uploaded textures, keep their style and give the textures to the kit through `Kit.Tex`.

- **New theme** = one row in `VfxThemes`. Change all five, or it is only a recolour: colours, `solid`, `hero`, `mote` + `drift`, `exit`. No fitting shape? Sculpt it in Blender, then add one builder to `Kit.Shape`.
- **New effect** = one short file like `Slam`, made of `fx.*` calls. It never names a colour or shape. A block the kit lacks goes in the kit, so every theme gets it.

## Beats

| Beat | Share | What happens |
|---|---|---|
| 1 Warning | 15–25% | World darkens, edge ring at the true radius, sigil, energy pulled in |
| 2 Hit | 2–3 frames | Hero arrives, contrast snap, shake, thin pillar |
| 3 Eruption | 10% | Rings run out, solids chase them, debris, streaks |
| 4 Rest | 40% | Hero stands, ground glows, ribbons climb |
| 5 Exit | 15–20% | One last ring; the theme shatters, implodes, scatters or sinks |

Other effects use the same beats with a different weight. Heal or buff: no shake or debris (`fx.screen(dark, tint, true)`); hero blooms, ring repeats per tick, motes rise. Strike from above: `fx.bolt` or a falling hero. Projectile: beats 2–5 at the impact, only a trail in flight. Aura: beat 4 looped. Normal hit: beat 2 plus streaks, under 0.4 s, no `fx.screen`. Save the full five for a few big moments.

## Look

1. `python3 scripts/test_place.py <temp folder>/test.rbxlx VfxKit=… VfxThemes=… Slam=…`, open it in its **own** Studio window, never in the user's place. Press Play.
2. `video_capture` start → `scripts/preview.luau` through `execute_luau` (Client) → `video_capture` stop.
3. `swift scripts/sheet.swift video.mp4 sheet.jpg <start> <seconds> 4 3`, one sheet per theme. Read it.

Name the **three worst things**, fix, repeat. Two rounds, then report what is still weak.

| Sheet shows | Fix |
|---|---|
| White blob, theme colour gone | `hot` only in thin cores; `LightEmission` ≤ 0.8 on anything large; no white screen flash |
| Coloured dome on the floor | PointLight `Brightness` ≤ 2.5 |
| Pale plastic, no shading | Neon only on tone 3, with a saturated colour |
| Small or flat | Hero ≥ 1.5 R tall; rings to 2 R; something above head height |
| Nothing stands out | Halve the small things; enlarge the hero |
| Empty after the hit | Beat 4: ground glow, ribbons, slow motes |
| Two themes look alike in grey | Different `solid`, `hero` and `exit` |

Pass: a stranger names the theme from the hit frame and from the rest frame, by day and by night.

## Limits

- Under 400 instances per cast at full quality, none left at the end, 60 fps on the Mac. Touch devices get half the particles; the kit does this. A real phone is still **not tested** until the user tries it.
- Reduced motion: no shake or snap. The kit does this.
- Client only. The server sends effect name, theme, position and time; several casts at once must stay readable.
- Uploading textures or sounds needs the user's yes. Say in the report that sound is missing.

## Save tokens

Edit theme rows, not the kit. One sheet per theme, not single screenshots. Report: themes made, sheet path, fps and instances, what is still weak, what was not tested.
