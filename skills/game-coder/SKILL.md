---
name: game-coder
description: Use when writing, fixing, refactoring or reviewing game code, especially Roblox Luau - combat, AI, saves, shops, UI logic, networking - or when game code is slow, buggy, exploitable or hard to extend. Also for เขียนโค้ดเกม, แก้บั๊ก, เขียนสคริปต์.
---

# Game Coder

The best code is the smallest change that fits what exists. Find the existing pattern first.

**Team (standing request from the user):** you are the lead. Once the decisions are made, start the `game-helper` agent (Sonnet) with one brief for all the small, clear pieces, then check the result yourself and improve it. Only a single edit in a single file is done without a helper. Helper table and brief: `game-director`. If you are the helper, ignore this.

## Order

1. **Find, don't read everything.** `script_grep` for the names involved, then read only those functions.
2. **State the change in 3 lines:** data added, who decides (server), what the client shows.
3. **Data before code.** New enemy, item or quest = a new row. Write code only when the row cannot express it.
4. **Write it.** Smallest edit; one job per function; no options nobody asked for.
5. **Prove it.** One unit test for the rule, one real play-through, console clean.

System shapes, saves and enemies: `making-roblox-games`, file `references/systems.md`. Test traps: `references/testing.md`. Open one only when needed. Check `get_best_practices` with a `query` before using an engine API.

## Always

- Server checks type, range, ownership, distance and rate of every remote call.
- Disconnect events and destroy instances when their owner goes.
- One loop over all enemies, not one loop per enemy. Far away means update less often.
- Wrap DataStore and other web calls in `pcall`; handle the failure.
- `task.wait`, `task.spawn`; never `wait`, `spawn`.

## Bugs

Reproduce → read the first error, not the last → one guess, one check that can disprove it → fix the cause → repeat the reproduction. After two wrong guesses, stop and add prints at the boundaries (input, server, client).

## Save tokens

Edit by exact replacement, never resend a file. Print only the value you need, not whole tables. Batch independent reads into one call. Do not paste code in the report unless asked: name the module, what changed, what was tested and what was not.
