# What three NPC addons do, and what is worth recreating (25 November)

The owner asked for these to be read for ideas. Ideas only: VJ Base's code is all rights reserved, Background NPCs is Apache 2.0, the Jeff bot has no licence. Nothing of theirs is in the repo.

## Built from them

- **One noise rule** (`sv_livingcity_noise.lua`, `docs/features/contraband.md`): range from the engine's loudness (Jeff, VJ), the heard spot up to 60 units off (Jeff), go and look then give up (Jeff), a unit who can see the source does not walk to it (VJ), sneaking is silent (all three).

- **The fight is the engine's** (26 November; `docs/features/civil-protection-tools.md`): Background NPCs' whole way of handing a fight over: capabilities from the start, never an order while the engine shoots or reloads, one decision every 3 seconds (advance over 700, back off under 500, hold between), a run given at most twice a second.
- **A fright that lasts** (26 November; `docs/features/city-people.md`, "Under fire"): Background NPCs' three: head down only while the gunman is close and facing them, a flight that picks a new farthest place every 5 seconds, stopping out of breath.
- **After an incident** (4 December, the owner: "yes I approve it all"; `sv_livingcity_aftermath.lua`, `docs/features/city-people.md`, "After a death"): Background NPCs' gathering, up to 4 calm citizens in a ring 150 to 280 units off for 12 to 25 s and one unit within 2000 who comes to look at the body. Ours waits until the fight is over, and nobody is held to it.
- **Crowd dampers** (4 December; the same files, and `sv_livingcity_snitches.lua`): Background NPCs' caps, fitted to this city. Nobody here joins a fight uninvited and fear was never passed from one person to the next, so there was nothing of that to cap: the caps are on what could pile up, four lookers and one unit to a death, one gathering to a place (600 units) a minute, the frightened never gather, and at most `lc_snitch_cap` (2) informants set off to report from one place (800 units) within a minute.
- **Talk paced by the line** (4 December; `TryChat` in `sv_livingcity.lua`, `lc_talk_paced`): VJ's rule: the answer starts 0.3 s after the question ends, both stay put until the answer is out plus half a second, and nobody mid-exchange is asked a second thing. A line whose length is not known keeps the old 2.5 to 4 s.

## Worth recreating, best first (not built: ask the owner before each, they change how people behave)

1. **Heavy work staggered** (VJ, Background NPCs): each NPC's costly pass once a second at its own random offset, and a shared few-milliseconds budget for all background loops, so nothing spikes.
2. **Losing someone, as a ladder** (VJ): unseen 15 s (7.5 s when far) -> take a nearby ally's target -> walk to where they were last seen -> stay alert 14 to 16 s -> back to rounds.
3. **Danger only interrupts calm** (Background NPCs): states in groups (calm, danger, guarded); a fright cannot interrupt a fight or an arrest. Stops people flapping between reactions.
4. **"Am I covered?" in one trace** (VJ): body to the enemy's eyes, world hit within 200 units; covered -> crouch and reload, not covered -> run to cover first.
5. **Help with a cap** (VJ): hurt with no target calls up to 4 allies within 800, every 9 to 12 s; they come to the caller, 50 units off, not onto the same spot.
6. **Unseen means three traces** (Background NPCs): at 10, 40 and 64 units up the body, all blocked, before someone is spawned or moved out of a player's sight.

## Gunfire and fights in Background NPCs, looked at closely (26 November)

The owner saw its page show people running from shots and police strafing. What the code does:

- **The strafing, crouching, reloading and shooting are the engine's own.** The addon only gives the NPC its enemy and switches on moving while shooting, ducking and squads, and never interrupts the engine's fight. Ours does the same and more (`sv_livingcity_combat.lua`: stops a march to fight, goes for a line of fire, takes cover when hurt).
- Its own rule on top, every 3 s: enemy over 700 away, run at them; under 500, back off to a spot 500 behind; between, hold and let the engine fight; out of sight, run to where they were last seen.
- **Reacting to the sound of a shot is off by default there.** What is on: seeing someone actually hit (2500 units, in front, in sight), being hit, and a calm person within 1000 who sees both a frightened person and what frightened them.
- **Fear:** cower only while the threat is within 200 and looking at them, else 1 chance in 4 each pass to break and run; the run picks, every 5 s, the walkable point 700 to 1000 away that is farthest from the threat; past 1000 they stop and pant 5 to 15 s; calm again 20 s after the threat stops fighting, or 60 s unseen.

Three things there that ours lacks (`LC.GunfireFear` picks cower 35 in 100 or one run, once): cowering that depends on the gunman being close and facing them; a flight that keeps choosing a new farthest point while the danger lasts; stopping out of breath once far enough.

## Not to copy

- Jeff: timers 50 times a second per bot; the player's own game telling the server what was heard (a cheat could steer it).
- Background NPCs: switching the engine's thinking off on a sleeping NPC (one killed asleep never finishes dying); a "field of view" test that is really the whole front half; scans of every entity each second.
- VJ: only the newest sound is kept per source, so a quiet one hides a loud one; "alerted by a noise" never times out.
- The talking heard in the owner's game (25 November) is Background NPCs: recorded lines made offline, a 15 in 100 chance every 10 s per person. No speech service is called while playing.
