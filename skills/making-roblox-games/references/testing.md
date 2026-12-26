# Testing in Studio

Entries marked † are tool behaviour seen in December 2026.

## Before Play

- Record the test player's save values (level, gold, items). The Studio save may be the one the user plays with. Restore them while still in Play, because Play writes to the store. To test saving: Play, record, change, Stop, Play, check, restore, Stop, Play, check again, Stop.
- Restore by setting the attributes the save code reads. Look in its capture function first; if a value lives only inside a module, restore it through the game's own actions, or tell the user what stayed changed.
- Check no other session is editing or playing the place.

## Traps

| Trap | Use instead |
|---|---|
| `require()` in `execute_luau` returns a separate copy of the module during Play | Read attributes; act through real input, remotes or `InputAction:Fire` |
| `require()` in Edit returns the old version after an edit | `require(module:Clone())`; clone the whole folder if modules require each other |
| `user_keyboard_input` gamepad buttons arrive as keyboard † | On the client: `action:Fire(true)` then `action:Fire(false)`. This tests the action, **not** the button binding; read each `InputBinding`'s key code separately. |
| Mouse clicks by `instance_path` land off target † | Pass x, y. On simulated phones check the offset with one click first. |
| `BillboardGui` missing from client captures † | Draw in a ScreenGui with `WorldToViewportPoint`, or do not judge from the capture |
| Cutting Thai or other UTF-8 text with `:sub()` in `execute_luau` hangs | Send whole files or `split("\n")` |
| `PreloadAsync` with a bare audio id loads it as an image | Pass the `AudioPlayer` |
| Unit tests fail when run twice in one Play | Start a new Play |

## By target

- **Unit tests:** cover formulas, data completeness and save conversion. Run on the server in Play.
- **Two players:** from Edit, `StudioTestService:ExecuteMultiplayerTestAsync(2, {})`. It opens 3 more windows, 4 in all. After about a minute they appear in `list_roblox_studios`; use each one's `studio_id` to act on it. Keep only one editor open (ask the user to close other places), never exceed 4 windows, and close the test right after. `AddPlayers` does not work in a normal Play †.
- **Phone:** `StudioDeviceSimulatorService`, landscape, including a short screen (360 high). End with `StopSimulationAsync()`.
- **Teleport:** simulated players get "Doesn't support a guest". Test the failure path in Studio; the real trip needs two real accounts.
- **Combat:** win a real fight. Check damage by numbers, the wind-up by eye, and that dodging works.
- **Look:** capture every changed screen and place. Check that the player, counters or furniture do not block the view.
- **Speed:** note fps with the most NPCs or enemies on screen.

## Report

Give three lists: passed (with how many players and which device), failed, not tested. A simulated phone, `InputAction:Fire` and unheard audio go under **not tested** for the real phone, gamepad and sound.
