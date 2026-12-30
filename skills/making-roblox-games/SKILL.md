---
name: making-roblox-games
description: Use when planning, building, extending, testing or releasing a Roblox game in Roblox Studio, including Luau systems, monsters, bosses, NPCs, towns, maps, shops, saves, GUI, and Blender or Figma art going into Roblox. Also for ทำเกม Roblox, สร้างระบบในเกม, เพิ่มมอนสเตอร์, นำเข้าโมเดล, เทสต์เกม.
---

# Making Roblox Games

Lessons from building a full Roblox RPG with Claude, Blender and Figma. General Roblox knowledge is not repeated here. This covers what tends to go wrong.

**Core principle:** one small system at a time, finished in Studio and played by the user, before the next one starts.

## Pick the job

Read a file when you reach that work, not all at the start.

| Job | Read |
|---|---|
| New game, or a big new feature | "Plan" below |
| Write or change a game system | [references/systems.md](references/systems.md) |
| Models, animations, NPCs, icons, maps, GUI art | [references/art-import.md](references/art-import.md) |
| Playtest, 2 players, gamepad, phone, saves | [references/testing.md](references/testing.md) |
| Getting ready to publish | "Release" below |

The craft itself lives in `game-designer`, `game-coder`, `game-modeler`, `game-animator` and `game-vfx`; `game-director` splits bigger jobs. Load only the one in use.

## Every session

1. Read the project's notes: status, failed experiments, and the page for this system. They live where the project's CLAUDE.md says, otherwise `docs/journal/`; create them if missing.
2. `list_roblox_studios`: choose the place by name and id, and check it is in Edit mode. Something placed during another session's Play disappears on Stop. If another session is active here, agree with it on who edits which scripts and when to Play; `save_place` also saves its unfinished work. If it does not answer, save anyway and note the earlier version. A new game needs its own empty place: if none is open, ask the user to create one.
3. `list_roblox_skills` and `get_best_practices`, then load the skills that fit. Roblox's own guides win over this file on API details.
4. Before replacing a working module, copy the old one to `ServerStorage.Retired<Reason>` and note the place version.
5. Build, test, then `save_place`.
6. Write down: place version, what was tested, **what was not tested**, and how to change the system later. Record failed approaches with the condition for retrying.

## Ask the user first

- **Every upload** (image, mesh, animation, audio): list what and how many, pilot and batch together. Uploads are permanent in their account. Approval covers that list and fixes to it. "Make icons" is not yet approval to upload. Until then, use grey Parts as stand-ins or art already in the place.
- **Publishing.** Saving is fine; publishing makes it live. "Make it live" approves this system only, not another session's unfinished work.
- Models are sculpted in Blender, never built from Roblox Parts or generators, VFX shapes included (user's rule). Parts are only for greybox.
- Final art: show a preview before building the full set. If they are away, build the preview only. Greybox needs none.

If the user is leaving soon, send all these questions in one message right away. If they are away, finish everything else and leave these as the first lines of the report.

## Plan

1. Interview the user until these are settled: one-line pitch, 3–5 pillars, core loop (one fight / one trip / long term), first ten minutes, release scope. An idea that serves no pillar waits. If they want something playable now, ask one round, mark the rest *(proposed)*, and build one complete loop from grey Parts, without saves or art.
2. Write a numbered checklist in build order. Whatever could sink the idea comes first: does the main movement or fight feel right, and does it run? A big map needs an fps check on a real phone (target 30), which the user does through a Private publish, before content is added. Saves come before anything worth keeping, and trading after saves are proven.
3. Make one of each fun before making many: one class, one enemy, one region. Then multiply.
4. Everything else goes on an "after release" list. Mark your own guesses *(proposed)* until the user confirms.
5. End each system with one question only playing can answer ("is night too dark?") and the place to change that number.

## Release

- Real phone, real gamepad, a second real account, and a listen to the audio. Studio cannot cover these. Ask the user to publish with the experience set to Private and test there first.
- Short on time: check saves first, then anything that can trap a player, then the rest. Offer to switch off an unproven feature.
- Check the content rating: alcohol alone can make a game Restricted (18+). Check current Roblox rules.
- Check the licence and source of every sound, icon and font. CC BY icons need an in-game credit.
- If the save format changed, let old servers shut down after publishing so they cannot meet new saves. Rolling back the place then also means old code meeting new saves.
- Publishing ships the whole place, including other sessions' unfinished work.
