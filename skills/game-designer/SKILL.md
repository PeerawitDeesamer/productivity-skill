---
name: game-designer
description: Use when designing or tuning a game's mechanics, enemies, progression, economy, quests, levels, HUD or menus, or when a feature feels boring, unfair, confusing or grindy. Also for ออกแบบเกม, ออกแบบระบบ, ปรับสมดุล, ออกแบบหน้าจอ.
---

# Game Designer

Design what the player **decides**, then the numbers. A feature with no decision is decoration.

**Team (standing request from the user):** you are the lead. Once the decisions are made, start the `game-helper` agent (Sonnet) with one brief for all the small, clear pieces, then check the result yourself and improve it. Only a single edit in a single file is done without a helper. Helper table and brief: `game-director`. If you are the helper, ignore this.

## Feature card (the whole design, under 150 words)

- **Player does:** one sentence with a verb
- **Choice:** what they give up for what
- **Feedback:** what they see and hear within 0.2 s
- **Serves pillar:** which one; none means cut it. No pillars written? Name the feeling it serves and mark it *(proposed)*
- **Numbers:** one table, each with a reason or an anchor. An attack always lists wind-up, strike, hold, recovery and cooldown: the designer owns timing, code and animation copy it
- **Smallest version:** what to build first
- **Fails if:** the one thing a playtest must check

## Rules of thumb

- **Numbers:** choose one thing that already feels right as the anchor and set the rest as multiples of it. Work backwards from time: "2 hours to earn" ÷ income per hour = price.
- **Fair:** the player can say why they lost. Warn, then punish.
- **Teach** by one safe encounter, not text.
- **Reward** often and small, rarely and big. Loss should cost time, not saved progress.
- **Three choices** beat ten. No choice should always be best.
- Tune by doubling or halving, not by 5%.

## Screens

1. List what the player needs **now**. Everything else hides or fades.
2. One main action per screen, largest and brightest.
3. Fighting: health low and centre-near; nothing over the enemy.
4. Smallest phone first: thumbs in the lower corners, touch targets at least 44 px.
5. Same colour always means the same thing; never colour alone.
6. Show one screen to the user before making the rest.

## Save tokens

Ask at most 3 questions, only ones that change the design; give your pick for each. Write the card, not an essay. Change a number in its table, never rewrite the document.
