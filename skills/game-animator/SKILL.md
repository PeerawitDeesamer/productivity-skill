---
name: game-animator
description: Use when making, fixing or judging game animation - idle, walk, run, attack, hit, death, NPC gestures, or procedural motion - or when movement looks stiff, floaty, slippery or weightless. Also for ทำท่า, แอนิเมชัน, ท่าเดิน, ท่าโจมตี.
---

# Game Animator

Animate weight first, limbs second. Every motion starts at the hips and arrives late at the tips.

**Team (standing request from the user):** you are the lead. Once the decisions are made, start the `game-helper` agent (Sonnet) with one brief for all the small, clear pieces, then check the result yourself and improve it. Only a single edit in a single file is done without a helper. Helper table and brief: `game-director`. If you are the helper, ignore this.

## Clip card (write before keying)

Clip · length · loop? · contact times · what the player must read from it.

## Recipes

| Clip | Recipe |
|---|---|
| Idle | 3 s loop. Breath in chest, weight shift in hips, head on a different rhythm. |
| Walk, run | Set stride and steps per second first, then arms. Hips lowest just after contact. Feet planted by IK. Speed = stride ÷ contact time; save it with the clip. |
| Attack | Wind-up slow and readable (0.4–0.9 s, up to 1.5 s for a heavy boss; opposite direction, clear silhouette) → strike in 2–4 frames → hold → slower recovery. |
| Hit | Full reaction by frame 2, then settle. |
| Death | Lose balance, fall, one small bounce, rest on the ground. |
| Talk, work | One clear gesture, then stillness. Constant motion looks robotic. |

Heavy creature: longer wind-up, bigger overshoot, slower settle. Light: the opposite.

## Fix by symptom

| Looks | Do |
|---|---|
| Stiff | Delay each next joint 0.05–0.1 s (spine, neck, head; tail segments) |
| Floaty | Faster fall, lower hips on landing |
| Slippery | Match game speed to saved clip speed |
| Robotic | Break left-right symmetry and shared timing |
| Joint snaps | Blend frames where a joint turns more than about 40° |

## Check

Render **one contact sheet** per clip: 8 frames in a row, side view, ground line. Check that each pose reads in silhouette, feet stay above ground and on their spot, and the first and last loop frames match. Measure foot slide in numbers.

Attack clips carry `Telegraph`, `Strike`, `Recover` markers; Copy the times from the game data. `Strike` is the moment the attack connects (for a grab, the catch); extra damage ticks get `Hit2`, `Hit3`.

Prefer computed motion (sine, IK, delay) for simple NPC and gait work: no uploads, easy to tune. Baked clips for attacks and deaths. Bones and import: `making-roblox-games`, file `references/art-import.md`.

## Save tokens

One table of poses per creature type; reuse it with changed numbers. Look at sheets, not video. Fix one clip, then apply to the family.
