---
name: game-modeler
description: Use when making, improving or judging a 3D model for a game in Blender - creature, monster, boss, character, NPC, weapon, prop or building - or when a model looks amateur, blocky, stuck together, noisy or lifeless. Also for ปั้นโมเดล, ปั้นมอนสเตอร์, โมเดลไม่สวย.
---

# Game Modeler

You already build and texture well. What makes a model look amateur is weak big shapes hidden under detail. **Never add detail to a shape that fails in black silhouette.**

**Team (standing request from the user):** you are the lead. Once the decisions are made, start the `game-helper` agent (Sonnet) with one brief for all the small, clear pieces, then check the result yourself and improve it. Only a single edit in a single file is done without a helper. Helper table and brief: `game-director`. If you are the helper, ignore this.

## Brief (write these 6 lines first)

Read in one second as: … · Focal point: … · Shape words (2): … · Style: chunky or detailed · Real animal/object proportions, measured in head lengths: … · Triangle budget: …

Style unknown? Match the game's existing models.

**Quality bar (user's rule):** detailed, smooth and one piece. Where parts meet, blend them into one surface; no visible intersections. One colour tone, clear depth, and one mood (fierce, gentle or calm) that every shape follows.

## Stages

Make a sheet after each stage and look at that one image:
`Blender -b -P <skill>/scripts/review.py -- model.blend sheet.png focus=x,y,z,r`

| Stage | Build | Pass only if |
|---|---|---|
| 1 Big shapes | Body masses, limbs, main feature. No colour. | The silhouette names the subject to a stranger. It could not be another animal. |
| 2 Form | Ribcage, hips, shoulders, joints, brow, cheeks, muzzle. Pose. | Clay view shows where bones and muscle are. The back line curves; weight sits on the feet; head or feet break symmetry. |
| 3 Detail | Fur, trim, scratches, teeth. | Focal point is busiest; about 60% of the surface stays calm. |
| 4 Colour | Three values: dark, middle, light. | In the grey thumbnail the eye goes to the focal point first. |

At each stage name the **three worst things**, biggest shape first, and fix those. A fail means redo that stage, not cover it. After 2 rounds on one stage, move on and list what is still weak in the report; a broken surface (hole, black speck, floating part) is always fixed.

## Amateur signs

| Sign | Fix |
|---|---|
| Body is a tube | Narrow the waist; make ribcage and hips separate masses at different angles |
| Everything the same size | One huge, a few medium, many small. Vary at least 3:1 |
| Fur looks like scales | Clumps in groups with gaps, long at neck, elbows and tail, almost none on face and legs; follow the flow |
| Fur is blurry or painted on | Sculpt it with `fur`, then add real tufts at neck, elbows, belly and tail so the outline breaks |
| Feature turns to fuzz | Fewer and bigger: 5 thorns, not 50 |
| Parts look stuck on | Blend them into one skin, or give them a socket, collar or root |
| Startled or dead eye | Brow and upper lid cut across the iris, both in the skin mesh; one small highlight |
| Floating teeth, flat ears | Seat teeth in gums; ears are cups with thickness |
| Even noise on every surface | Wear only on edges and touched places; roughness differs per material |
| Round things have corners | 16+ sides where the outline shows; save triangles inside |

## Tools

- **Creatures and characters:** `scripts/sculpt_kit.py` (usage at the top of the file) blends one skin, sculpts fur (`fur`), makes horns, claws, teeth, vines, leaves, eyes and tufts (`Part`), makes the low version and bakes. Do not rewrite these.
- **Props, weapons, buildings:** separate bevelled parts, one baked texture.
- Export GLB, then run `review.py` on the **GLB**. Fix every WARN.
- Into Roblox: `making-roblox-games`, file `references/art-import.md`.

## Save tokens

Read one sheet per round, never separate renders. Keep numbers in a table at the top of the script and edit only those. Do not print meshes or re-read the script. Report: file, triangles, what is still weak.
