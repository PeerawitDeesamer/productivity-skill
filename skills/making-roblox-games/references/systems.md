# Game systems

## Shape that scales

| Part | Rule |
|---|---|
| Numbers | One shared module per area (`Config`, `Goods`, `Guild`). Formulas in one shared module that both combat and menus call. |
| Server | Decides hits, damage, prices, rewards, distance. All damage to players goes through one function, which also checks safe zones. |
| Client | Sends intent. Draws models, effects, sound and UI. |
| State | Attributes on the player or model (`Stamina`, `State`, `Quests`). Late joiners see the right state and tests can read it. |
| Places | One module of positions as numbers. With StreamingEnabled the client may not have the model. |
| Shared time | Compute day/night, events and NPC schedules from `workspace:GetServerTimeNow()`. |

Add a test override for anything timed, such as a workspace attribute `ForceDay` or `ForceEvent`.

Setting one attribute several times in a frame delivers only the last value. For one-shot effects send a counter: `Fx = "Toll#3"`.

## Enemies and bosses

- Attacks are data: `Strike` time, range, area, damage. One generic attack runner handles normal attacks; only special ones need code.
- Server moves simple hitboxes and sets attributes. Client draws the body, animation, effects and sound from them.
- The strike time must match in server data, animation and effect. Allow about 0.12 s grace on the server.
- Every attack needs a visible wind-up. Check by dodging it yourself: a projectile that aims until release cannot be sidestepped, so lock the aim first.
- Cap how many are drawn at once, lower on phones (10 phone, 24 others worked).
- Night or buff multipliers switch only while the enemy is idle, never mid-fight.

## Saves

- Key is `User_<UserId>`. Studio uses a separate store name.
- Session lock with expiry. If loading fails, let them play but never write.
- Store a version and convert old saves. An old server must refuse to write over a newer version.
- Do not save what can be computed. Unspent points = points from level minus points spent; overspent means refund all. Balance changes then never break saves.
- A new saved value touches three places: capture, apply, and the load list. Test an old save without it.

## Shops and items

- Server checks price, ownership, distance and stock. Return a reason; the shopkeeper's line can show it.
- Test for data completeness: every item has a shape or icon, a price and an effect; every quest area has a real spawn.

## NPCs

- Precompute paths and schedules in Edit mode instead of pathfinding live.
- Anything a player needs (shop, quest hand-in) depends on the counter position, not on one NPC, so a substitute can stand there.

## UI

- One style module for all screens. HUD fades when nothing is happening.
- Roblox's player list eats clicks in the top right. Hide it while a menu is there.
- Ask once whether portrait is needed; landscape only saves a lot of work.
