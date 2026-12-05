# The robot players

Asked for by the owner on 14 November 2026: they have little time to play, so a fake player does every job from start to payout, and each must finish, pay and never stick.

    python3 _dev/robots.py            the table, and what stuck, failed or errored (about a minute and a half)
    python3 _dev/robots.py --quiet    only the summary and the problems

## What a robot does

A robot (`_dev/robots.lua`) is a fake player in the test harness. It takes a job the real way (`LC.AcceptPosting`) and does each step as a player would: walks to the place, presses E on the thing or the person, makes the arrest (`LC.ArrestNPC`), holds E on what is to be searched or worked on by hand, kills what a counter asks for, walks an escort home, answers a choice (the first one offered, with a good roll). It never reaches into the job to move it on.

A job passes when it finishes and pays. Otherwise it is one of:

- **STUCK**: the robot did its part for a minute and a half and nothing was counted.
- **FAILED**: the game called the job off (the line says why).
- **TIMED OUT**, **ERROR**: as they say.
- **robot can't**: a step the robot has not been taught. Never counted as done.
- **not offered**, **not built**: the job's own conditions are not met in the robot's city (the city the first 505 lines of `tests.lua` build), or the city has nothing to build it from.
- **KNOWN**: it does not finish, the reason is written in `TODO.md` and waits on the owner (the `KNOWN` table at the top of `robots.lua`).

For each job the table also gives the seconds it took, the XP paid, and how many chat lines and notices the player was sent (house rule 10).

## Both ways round

Every job is done twice, the second time with the game's hooks answering in the other order (`_HOOK_REVERSE` in `_dev/gmod_stub.lua`). In the game, when two pieces of code both listen for the same key press, which hears it first is not ours to choose, and the first to answer wins. A job that goes differently the second time depends on that order: it works on one server and is dead on another. The first run found five (below).

## One job, every way

    python3 _dev/robots.py --only inside --modes 111,112,113,121,131 --budget 10

`--only` takes part of a job's, story's or Union job's name. `--modes` says how choices are answered, one run each: `first` (the default), `second`, `third`, `last`, `fail` (the first, with the worst roll), or digits (`132`: option 1 at the first choice met, 3 at the second, 2 at the third). `--budget 10` runs it in a city of ten NPCs, as the owner's server has.

## What is covered (5 December 2026)

About 160 jobs: every job on the boards for each side it is offered to, every part of every story chain, and every kind of shift of the twelve Union jobs. About 113 finish and pay, both ways round; none fails or sticks. The count of "not offered" moves a little from run to run (about 37 to 41): a few jobs depend on what earlier jobs left in the city (a rebel in a cell for the prison break) or on chance (the crab hunt).

Taught on 5 December: healing and preaching with The Blessing (wounded citizens are set in the robot's city, and the robot holds the weapon's own code), looting the Union's supply drop (the guards put down first, then E on the crate for each load), the mole hunt's loyalty test (and with it the rest of that story), holding and ambushing a dropship's landing zone, cutting a hijacked city screen, answering a reprisal, and a free vortigaunt's two jobs (reading a checkpoint, and cutting a collared one of its kin loose, crouched where no unit is facing).

Not yet: about 37 jobs that need a situation in the city (a data heist and its breach, a smuggler on the move, a sweep or a raid under way, the Resistance's headquarters found, night, a broken lab, the special roles of Smuggler and Hacker), dreams, endings, and the job games themselves (a game inside a job is ended the way an admin's test ends it; the games have their own tests). A wound is patched with the game's own medkit, which the fake game does not have: the robot gives its effect to whoever it stands over.

**KNOWN (waits on the owner):** nothing at present. The prison guard's four jobs were here until 5 December: posted for Civil Protection only, they never reached a guard, whose board is the Overwatch's; the owner had them posted there too. The robot now plays them on that board: `pg_inspect` and `pg_break` to the end, while `pg_question` (the questioning) and `pg_riot` are "robot can't" yet. Playing them showed a gap in the fake game (its entities had no `IsWeapon`, which a cell search asks of whatever lies near): filled in `gmod_stub.lua`.

`ROBOT_DEBUG=1 python3 _dev/robots.py --only NAME` also prints every chat line each robot was sent (`grep DBGCHAT /tmp/livingcity_sections/RobotTests.out.txt`).

A job that needs something on in the city that is not one of its events can be given it while the robot plays it (the `STAGED` table in `robots.lua`). The first is `res_regicide` (17 November, Kill the Administrator): the city's own Administrator is called to an address at a stand and a crowd point of the robot's own, the robot fires at her from the crowd (the bullet, then the hit), and the city is put back afterwards. The supply lines' two jobs (22 November, `res_supplyescort` and `cp_supplystop`, sv_livingcity_supplylines.lua) are given a rebel territory of the robot's own with its crate, its flag up and a road route to it, and a courier setting out: the escort walks up to him and keeps beside him to the crate; the unit puts him down (or shoots the boat till it sinks).

## What the first runs found

1. **Five "hold E on it" steps depended on which code heard E first** (fixed the same day, with the owner's yes): posting flyers (`res_propaganda`), patching the leak (`cit_pipe`), counting the ration packs and scrubbing graffiti and emptying bins (Union shifts). The things those steps put down carry the job's mark, and the older hook for job items (`LivingCityQuestItems`, sv_livingcity_quests.lua) swallowed the key press whenever it ran before the search hook (`LivingCityQuestSearch`). It now leaves a thing that is being searched to the search hook.
2. **The Union kitchen shift "The counter"** waited at the counter until three citizens had been handed rations. In the robot's city nobody came in ten minutes and the shift failed (fixed 15 November, the owner's choice: the papers game, ration cards).
3. **The Man Inside, part 2** was called off at once in one run ("the job's target couldn't be found"): see 5.
5. **The Man Inside, part 2** needs a prisoner, and with nobody in the cells and no citizen free to arrest it was called off at once (fixed 15 November: the story brings its own).
6. **The robots' own run had the job games off** without anyone having asked: a test's put-back line was replayed blank (fixed in the runners, 15 November).
4. The fake game ran hooks and timers in a random order from one run to the next, which is why a job (or a test) could pass one time and stick the next. They now run in the order they were made.
