# Art and import

Entries marked † are tool behaviour seen in December 2026. Retry only if Studio or the tool has been updated.

## Order

One asset all the way into Studio, checked by eye, then the batch. Show the user the result; the earlier upload approval still holds unless the list changes.

**Parallel Blender on a 16 GB Mac:** 2 processes for full bakes, 2K textures and final renders; up to 7 for quick previews; fewer if memory is short. Treat plain exports as quick previews. Change the Studio place from one job at a time. Count every session and any open Blender window.

Run: `/Applications/Blender.app/Contents/MacOS/Blender -b -P script.py -- args`. Keep models as scripts so they can be rebuilt. Share one helper kit so a set has one style.

## Blender to Roblox

| Topic | Do this |
|---|---|
| Scale | 1 Blender unit = 1 stud. Front faces −Y in Blender and arrives facing −Z. |
| Axes | Position (x, y, z) → (−x, z, y). Size before rotation (x, y, z) → (x, z, y). Quaternion (x, y, z, w) → (−x, z, y, w). |
| Node rotation † | The GLB importer drops it, and `Size` of a rotated box is wrong. Put rotation and size in the node name or a JSON file and apply them in Studio with a builder script. |
| Pivots † | Dropped too. Compute from a JSON report written at export. |
| Vertex colour † | Send sRGB values; linear ones arrive too dark and saturated. On export, write the raw sRGB numbers (hex ÷ 255) to `color_attribute.data[i].color` with no linear conversion. Blender's own preview then looks too light; that is expected. |
| Glow † | Emission is lost. Set Neon and colour in Studio. |
| Back faces | Blender shows both sides, Roblox one. Check in Studio after every upload. |
| Rigged animals † | GLB and FBX importers use different bone axes. Use one format for rig and clips. If the clips are `.rbxmx` made to match an FBX rig and the model is GLB: turn mesh and armature 180° about Z, then add π to every edit bone's roll, before export. Test one clip first. |
| Single-mesh rigs † | May arrive without `RootPart`. Create it and move the root bone in. |
| Walk speed | Store the no-slip speed per clip and use `AdjustSpeed`. |
| Hit timing | Put `Telegraph`, `Strike`, `Recover` markers in attack clips. |
| Updating | PATCH the existing asset through Open Cloud, so the id stays the same. Load `rbx-import-asset` for the upload calls. Keep all ids in one file. |
| Fresh uploads | "No asset content representation found" clears by itself in a few minutes. |

A builder script that deletes and rebuilds a folder also deletes hand-placed things in it. Keep those outside.

## Studio generators

- `generate_avatar` †: 20 at once gave 16 failures, and each success is a permanent asset. At most 2 at a time, only if the user asks for AI models.
- `generate_material` †: failed with an assert error. Paint textures in Blender and upload them.
- `EditableImage` works in Edit but not in Play unless the user enables it in Experience Settings > Security.

## Many NPCs

Build them from a data table with a script: shared limbs, one texture sheet per outfit, a shared face sheet. This cut one 60-person town from about 1,700 files to 371. Hash each file's content and store the id, so a rerun never uploads twice.

Under a Humanoid, R15 limbs show one colour per whole limb. A texture sheet avoids this. Without textures, hide the MeshPart and weld coloured parts for sleeves or boots.

## Maps and GUI

- Maps: render the real game models in Blender. Screens: design in Figma. Do not draw art with canvas, HTML or SVG code.
- Compute pins with the same camera projection as the render, including ground height when the camera is tilted. Save them as 0..1 values. Check every pin on the picture.
- Real text and buttons are Roblox objects; only backgrounds and icons are images.
- Dark HUD, light paper menus: a bright HUD distracts in fights.
