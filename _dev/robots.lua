-- Robot players (run by the RobotTests unit in tests.lua; see _dev/README.md).
--
-- A robot is a fake player who takes a job and does it the way a player would: walks to
-- the place, uses the thing, makes the arrest, answers the choice, holds E on what is to
-- be searched. It never reaches into the job to move it on. A job passes when it finishes
-- and pays. It fails when it sticks (the robot did its part and nothing happened), runs
-- out of time, is called off by the game for want of something, or raises an error.
--
-- What a robot cannot do yet is said so ("the robot can't ..."), never counted as done.
--
-- returns function(T) -> report, where T = { ok, newPlayer, withRoll }
return function(T)
    local R = { rows = {}, lines = {} }
    -- T.only: only the jobs, stories and Union jobs whose name has this in it.
    -- T.modes: how choices are answered, one run each: "first" (the default), "second", "third", "last",
    --          "fail" (the first, with the worst roll), or digits ("132": option 1 at the first choice met,
    --          3 at the second, 2 at the third).
    -- T.budget: lc_npc_budget for the run (the owner's server keeps 10), given a minute to settle.
    local MODES = T.modes or { "first" }
    local function wanted(id) return not T.only or string.find(string.lower(id), string.lower(T.only), 1, true) ~= nil end
    if T.budget then
        _setcvar("lc_npc_budget", T.budget)
        _run(60)
    end
    -- Jobs that do not finish in the robot's city for a reason that is written down and waits on the owner
    -- (TODO.md, "What the robot players found"). They are shown as KNOWN, and do not fail the run. Take one
    -- out of here when it is settled.
    -- (the prison guard's four: a guard is an Overwatch rank, so his board is the Overwatch's ("ota"), and these are
    -- posted for Civil Protection ("cp") only. Made a guard and handed the job, the robot is told it is no longer
    -- available: on a server it never reaches a guard's board at all)
    local GUARD = "a Combine Prison Guard's board is the Overwatch's, and this job is posted for Civil Protection only: it never reaches a guard"
    local KNOWN = {
        pg_inspect = GUARD, pg_question = GUARD, pg_break = GUARD, pg_riot = GUARD,
    }
    local function say(fmt, ...) R.lines[#R.lines + 1] = string.format(fmt, ...) end
    local USE = IN_USE or 32

    ------------------------------------------------------------------
    -- What a player can do
    ------------------------------------------------------------------
    local function stand(p, pos, off)
        p:SetPos(pos + (off or Vector(0, 0, 0)))
    end
    local function use(p, e)
        stand(p, e:GetPos(), Vector(40, 0, 0))
        p.lookingAt = e
        return hook.Run("PlayerUse", p, e)
    end
    local function holdUse(p, e, secs)
        stand(p, e:GetPos(), Vector(40, 0, 0))
        p.lookingAt = e
        p.keys = p.keys or {}
        p.keys[USE] = true
        hook.Run("PlayerUse", p, e)
        _run(secs)
        p.keys[USE] = nil
    end
    local function kill(p, npc)
        stand(p, npc:GetPos(), Vector(120, 0, 0))
        if npc.SetHealth then npc:SetHealth(0) end
        hook.Run("OnNPCKilled", npc, p, p)
        if npc:IsValid() then npc:Remove() end
    end

    -- People a counting step would take, nearest first.
    local function matching(q, st, p)
        local out = {}
        local say0 = rawget(p, "ChatPrint")
        p.ChatPrint = function() end -- (a rule may say why someone doesn't count: only when E is really pressed)
        for npc, nst in pairs(LC.NPCs) do
            if IsValid(npc) and npc:Health() > 0 and not (st.seen and st.seen[npc]) then
                local okF, yes = pcall(function() return not st.filter or st.filter(q, p, npc, nst) end)
                if okF and yes then out[#out + 1] = npc end
            end
        end
        p.ChatPrint = say0
        local at = p:GetPos()
        table.sort(out, function(a, b)
            local da, db = a:GetPos():DistToSqr(at), b:GetPos():DistToSqr(at)
            if da ~= db then return da < db end
            return a:EntIndex() < b:EntIndex()
        end)
        return out
    end
    -- Everyone of a kind, in a fixed order.
    local function people(role)
        local out = {}
        for npc, nst in pairs(LC.NPCs) do
            if IsValid(npc) and npc:Health() > 0 and nst.role == role then out[#out + 1] = npc end
        end
        table.sort(out, function(a, b) return a:EntIndex() < b:EntIndex() end)
        return out
    end
    -- Places a player could walk to: the layout's own points and the middles of its zones.
    local function places()
        local out = {}
        for _, pt in ipairs(LC.Points or {}) do out[#out + 1] = pt.pos end
        for _, z in ipairs(LC.Zones or {}) do out[#out + 1] = z.pos end
        return out
    end
    -- What lies loose within reach is picked up, as a player would.
    local function gather(p, r)
        for _, e in ipairs(ents.FindInSphere(p:GetPos(), r or 200)) do
            if IsValid(e) and e:GetClass() == "lc_item" then
                p.lookingAt = e
                -- (E on it: the hook first, as in the game, then what the item's own Use does (lc_item.lua),
                -- which the fake game does not call)
                if hook.Run("PlayerUse", p, e) ~= false and IsValid(e) and not e.lcTaken
                    and LC.GiveItem(p, e:GetNW2String("lc_item", ""), 1, e.lcBornAt) then
                    e.lcTaken = true
                    e:Remove()
                end
            end
        end
    end

    -- A weapon of the gamemode's own in the robot's hands: its file loaded as the game loads it, so its keys can be
    -- pressed (PrimaryAttack, Reload). One per robot.
    local function weapon(p, class)
        p.lcRobotWeps = p.lcRobotWeps or {}
        if p.lcRobotWeps[class] then return p.lcRobotWeps[class] end
        local was = SWEP
        SWEP = {}
        assert(loadstring(_WEAPONSRC["weapons/" .. class .. ".lua"], class))()
        local t = SWEP
        SWEP = was
        local w = setmetatable({ GetOwner = function() return p end, SetNextPrimaryFire = function() end,
            SetNextSecondaryFire = function() end, SetHoldType = function() end }, { __index = t })
        p.lcRobotWeps[class] = w
        return w
    end
    local function blessing(p) return weapon(p, "weapon_lc_blessing") end
    -- While fn runs, what the robot looks at is what a line from its eyes hits (the fake game's lines hit only
    -- walls: a weapon's own trace for who is in front of it finds nobody otherwise).
    local function aimAt(p, e, fn)
        local realTrace = util.TraceLine
        util.TraceLine = function(t)
            if t and t.filter == p and IsValid(e) and t.start:DistToSqr(e:GetPos() + Vector(0, 0, 40)) < 100 * 100 then
                return { Hit = true, Entity = e, HitPos = e:GetPos(), HitNormal = Vector(0, 0, 1), Fraction = 0.5 }
            end
            return realTrace(t)
        end
        p.lookingAt = e
        local okF, err = pcall(fn)
        util.TraceLine = realTrace
        if not okF then error(err, 0) end
    end

    -- One thing done towards the step the job is on. -> nil (did or is doing it), or why the robot can't.
    local function act(p, q, st, now, mem)
        local k = st.kind
        if k == "goto" or k == "deliver" or k == "hold" then
            stand(p, st.pos)
            p.crouching = st.crouch and true or nil
        elseif k == "survive" then
            -- staying alive; where the job says it doesn't count, walk somewhere it does
            if st.cond and not st.cond(q, p) and now >= (mem.moveAt or 0) then
                mem.moveAt = now + 2
                for _, pos in ipairs(places()) do
                    local was = p:GetPos()
                    stand(p, pos)
                    if st.cond(q, p) then break end
                    stand(p, was)
                end
            end
        elseif k == "choice" then
            if now < (mem.choiceAt or 0) then return end
            -- (the loyalty test: put in the cell first, in front of the prisoner, as a player is before he answers)
            if q.data and q.data.cell and q.data.wait ~= nil and not q.data.setUp then return end
            mem.choiceAt = now + 1
            local pick
            for i, o in ipairs(st.options) do
                if not o.when or o.when(q) then
                    pick = pick or i
                    if mem.want == "last" then pick = i end
                end
            end
            -- "second", "third": that one of those on offer, at every choice (the first when there are fewer).
            -- Digits ("132"): the first choice met takes option 1, the second option 3, the third option 2, then 1.
            local nth = ({ second = 2, third = 3 })[mem.want]
            if string.match(tostring(mem.want), "^%d+$") then
                R.choiceN = (R.choiceN or 0) + 1
                nth = tonumber(string.sub(mem.want, R.choiceN, R.choiceN)) or 1
            end
            if nth then
                local n = 0
                for i, o in ipairs(st.options) do
                    if not o.when or o.when(q) then n = n + 1 if n == nth then pick = i end end
                end
            end
            if not pick then return "no choice it offers can be taken" end
            T.withRoll(mem.roll or 20, function() LC.ResolveChoice(p, q.id, pick) end)
        elseif k == "target" then
            local npc = st.npc
            if not IsValid(npc) then return end -- (the job calls itself off)
            if st.action == "reach" then
                stand(p, npc:GetPos(), Vector(60, 0, 0))
            elseif st.action == "arrest" then
                stand(p, npc:GetPos(), Vector(60, 0, 0))
                if now >= (mem.arrestAt or 0) then mem.arrestAt = now + 2 LC.ArrestNPC(npc, p) end
            elseif st.action == "use" or st.action == "free" then
                if now >= (mem.useAt or 0) then mem.useAt = now + 3.5 use(p, npc) end
            else
                return "the robot can't do this to a person: " .. tostring(st.action)
            end
        elseif k == "escort" then
            local npc = st.npc
            if not IsValid(npc) then return end
            local npos, ppos = npc:GetPos(), p:GetPos()
            local to = st.pos - ppos
            to.z = 0
            if ppos:DistToSqr(npos) > 400 * 400 and not mem.fetched then
                mem.fetched = true
                stand(p, npos, Vector(60, 0, 0)) -- (walk up to them first)
            elseif ppos:DistToSqr(npos) < 220 * 220 and to:LengthSqr() > 1 then
                local step = math.min(to:Length(), 120)
                stand(p, ppos + to:GetNormalized() * step) -- (a few steps on, they follow)
            end
        elseif k == "tail" then
            local npc = st.npc
            if not IsValid(npc) then return end
            local back = npc:GetForward() * -1
            stand(p, npc:GetPos() + back * ((st.min + st.max) / 2))
        elseif k == "collect" then
            if now < (mem.useAt or 0) then return end
            mem.useAt = now + 0.5
            local e = st.items and next(st.items)
            if IsValid(e) then use(p, e) end
        elseif k == "pickup" then
            if now < (mem.useAt or 0) then return end
            mem.useAt = now + 0.5
            if IsValid(st.item) then use(p, st.item) end
        elseif k == "count" and st.search then
            local e
            for ent in pairs(st.search) do if IsValid(ent) and not st.searched[ent] then e = ent break end end
            if e then holdUse(p, e, (LC.SearchSecs or 2.5) + 0.3) end
        elseif k == "count" and st.event == "paymaster_robbed" then
            -- the Union paymaster (sv_livingcity_resistancemoney.lua): his escort put down, then E on him, or on the
            -- satchel he dropped
            if now < (mem.useAt or 0) then return end
            mem.useAt = now + 1
            local P = LC.Paymaster
            if not P then return end -- (it is over: the job is done, or calls itself off)
            for _, g in ipairs(P.escort or {}) do
                if IsValid(g) and g:Health() > 0 then kill(p, g) return end
            end
            local e = (IsValid(P.satchel) and P.satchel) or (IsValid(P.npc) and P.npc) or nil
            if e then use(p, e) end
        elseif k == "count" and st.event == "killed" then
            if now < (mem.killAt or 0) then return end
            mem.killAt = now + 1
            local list = matching(q, st, p)
            if list[1] then kill(p, list[1]) gather(p) end
        elseif k == "count" and st.event == "near_citizen" then
            -- walk up to someone not yet counted
            for _, npc in ipairs(people("citizen")) do
                if not (st.seen and st.seen[npc]) then stand(p, npc:GetPos(), Vector(60, 0, 0)) break end
            end
        elseif k == "count" and st.event == "weed_killed" then
            -- weedkiller on the nearest weed, and stand still while it works
            if now < (mem.busyUntil or 0) then return end
            local best, bd
            for _, e in ipairs(ents.FindByClass("lc_weed")) do
                local d = IsValid(e) and e:GetPos():DistToSqr(p:GetPos())
                if d and (not bd or d < bd) then best, bd = e, d end
            end
            if not best then return "there is no weed in the city to spray" end
            stand(p, best:GetPos(), Vector(30, 0, 0))
            p.lookingAt = best
            LC.SprayWeed(p, best)
            mem.busyUntil = now + 7
        elseif k == "count" and st.event == "nest_vacuumed" then
            -- a growth: weedkiller first, then the hoover on what is left
            if now < (mem.busyUntil or 0) then return end
            local best, bd
            for _, e in ipairs(ents.FindByClass("lc_nest")) do
                local d = IsValid(e) and e:GetPos():DistToSqr(p:GetPos())
                if d and (not bd or d < bd) then best, bd = e, d end
            end
            if not best then return "there is no growth in the city to clear" end
            stand(p, best:GetPos(), Vector(30, 0, 0))
            p.lookingAt = best
            if LC.NestDead(best) then
                LC.VacuumNest(p, best)
                mem.busyUntil = now + 1
            else
                LC.SprayNest(p, best)
                mem.busyUntil = now + 5
            end
        elseif k == "count" and st.event == "patched" then
            -- the wounded are treated with the game's own medkit (left click on them), which the fake game
            -- does not have: its effect is given to whoever the robot is standing over
            if now < (mem.useAt or 0) then return end
            mem.useAt = now + 2
            local list = q.data.patients or { q.data.actor }
            for _, npc in ipairs(list) do
                if IsValid(npc) and npc:Health() < npc:GetMaxHealth() * 0.9 then
                    stand(p, npc:GetPos(), Vector(40, 0, 0))
                    npc:SetHealth(npc:GetMaxHealth())
                    return
                end
            end
        elseif k == "count" and st.event == "nest_dumped" then
            -- the full hoover, emptied into an infestation control barrel (E on one)
            if now < (mem.useAt or 0) then return end
            mem.useAt = now + 1
            local barrel = LC.BarrelNear and LC.BarrelNear(p)
            if not barrel then return "the robot can't seal the hoover's bag yet, and no infestation control barrel is in reach" end
            -- (E on it: the hook first, as in the game, then the barrel's own Use, which the fake game does not call)
            if use(p, barrel) ~= false and LC.UseHazardBarrel then LC.UseHazardBarrel(p, barrel) end
        elseif k == "count" and st.event == "crab_meat" then
            -- the meat drops a moment after each kill, so the last piece is still lying where the crab died:
            -- short of meat, pick up what lies loose first, then hunt the headcrabs that crawl out for it
            local CH = LC.CrabHunt or {}
            local held = CH.MeatHeld and CH.MeatHeld(p) or 0
            if held + (st.got or 0) < st.need then
                local meat = {}
                for _, id in ipairs(CH.MEAT or {}) do meat[id] = true end
                local best, bd
                for _, e in ipairs(ents.FindByClass("lc_item")) do
                    local d = IsValid(e) and meat[e:GetNW2String("lc_item", "")] and e:GetPos():DistToSqr(p:GetPos())
                    if d and (not bd or d < bd) then best, bd = e, d end
                end
                if best then stand(p, best:GetPos(), Vector(30, 0, 0)) gather(p) return end
                if now < (mem.killAt or 0) then return end
                mem.killAt = now + 1
                for npc in pairs(LC.NPCs) do
                    if IsValid(npc) and npc:Health() > 0 and (CH.CRABS or {})[npc:GetClass()] then kill(p, npc) return end
                end
                return
            end
            if st.pos then stand(p, st.pos) end -- (by the crate, with the meat picked up on the way)
        elseif k == "count" and st.event == "supply_escort" then
            -- the Resistance's courier (or the boat): walk up to him, and keep beside him all the way in
            -- (sv_livingcity_supplylines.lua)
            local thing = LC.SupplyLines and LC.SupplyLines.Thing and LC.SupplyLines.Thing()
            if IsValid(thing) then stand(p, thing:GetPos(), Vector(80, 60, 0)) end
        elseif k == "count" and st.event == "supply_stop" then
            -- Stop the courier: shoot the boat till it sinks, or put the courier down
            if now < (mem.killAt or 0) then return end
            mem.killAt = now + 1
            local S = LC.SupplyLines
            local thing = S and S.Thing and S.Thing()
            if not IsValid(thing) then return end -- (not out yet; or it is over, and the job is done)
            if S.run and thing == S.run.boat then
                stand(p, thing:GetPos(), Vector(300, 0, 0))
                hook.Run("EntityTakeDamage", thing, _dmg(p, 120))
            else
                kill(p, thing)
            end
        elseif k == "count" and st.event == "thumper_started" then
            -- a thumper's own button (sv_livingcity_swarm.lua), pressed where it stands, as the map wires it: the button
            -- triggers the copy's start relay (which the gamemode stops while the thumper is still broken), and the relay
            -- starts the thumper
            if now < (mem.useAt or 0) then return end
            mem.useAt = now + 1
            if st.pos then stand(p, st.pos) end
            if not IsValid(st.thumper) then return end
            if not (IsValid(st.relay) and hook.Run("AcceptInput", st.relay, "Trigger", p, p) == true) then
                hook.Run("AcceptInput", st.thumper, "Enable", p, p)
            end
        elseif k == "count" and st.event == "core_started" then
            -- the suppression core's button (sv_livingcity_swarmcore.lua), pressed where it is: with every console
            -- mended it starts the core; with one still cut it only fizzles, and the job waits
            if now < (mem.useAt or 0) then return end
            mem.useAt = now + 1
            if not IsValid(st.button) then return "the robot can't find the core's button" end
            p.lcCorePressAt = 0
            use(p, st.button)
        elseif k == "count" and st.event == "supply_looted" then
            -- the Union's supply drop (sv_livingcity_convoy.lua). It is a raid: the guards and the porters are put down
            -- first (seen prying, the load is lost and the alarm raised), then E on the crate and eight seconds
            -- keeping still for each load
            local s = LC.Supply
            local crate = s and s.crate
            if not IsValid(crate) then mem.waiting = true return end -- (still on its way down; or over, and the job calls itself off)
            if LC.Busy and LC.Busy(p) then return end -- (prying a load out: keep still)
            if now < (mem.useAt or 0) then return end
            mem.useAt = now + 1
            for _, g in ipairs(s.guards or {}) do
                if IsValid(g) and g:Health() > 0 then kill(p, g) return end
            end
            -- (E on it: the hook first, as in the game, then the crate's own Use (lc_supply.lua), which the fake game does not call)
            if use(p, crate) ~= false then LC.LootSupply(p, crate) end
        elseif k == "count" and (st.event == "healed" or st.event == "preached") then
            -- The Blessing (weapon_lc_blessing.lua), its own code with the robot holding it: left click on someone
            -- wounded within arm's reach, reload to preach
            if now < (mem.useAt or 0) then return end
            mem.useAt = now + 4.5 -- (it heals once in four seconds)
            if not p:HasWeapon("weapon_lc_blessing") and not mem.kitted then
                mem.kitted = true
                hook.Run("PlayerLoadout", p) -- (the kit a spawn gives: the fake game's players are made, never spawned)
            end
            if not p:HasWeapon("weapon_lc_blessing") then return "the robot has no Blessing to do this with" end
            local w = blessing(p)
            if st.event == "preached" then
                local crowd = people("citizen")
                if crowd[1] then stand(p, crowd[1]:GetPos(), Vector(80, 0, 0)) end -- (where people can hear)
                w.nextPreach = 0
                w:Reload()
                return
            end
            local hurt
            for _, npc in ipairs(people("citizen")) do
                if not (st.seen and st.seen[npc]) and npc:Health() < npc:GetMaxHealth() then hurt = npc break end
            end
            if not hurt then return "nobody in the robot's city is wounded, so there is nobody to heal" end
            stand(p, hurt:GetPos(), Vector(40, 0, 0))
            aimAt(p, hurt, function() w:PrimaryAttack() end)
        elseif k == "count" and st.event == "screen_retaken" then
            -- the hijacked city screen (sv_livingcity_resistanceops.lua): in front of it, looking at it, E
            if now < (mem.useAt or 0) then return end
            mem.useAt = now + 1.5
            local screen = LC.LastHijack and LC.LastHijack.screen
            if not IsValid(screen) then return "no hijacked screen in the robot's city to cut" end
            stand(p, screen:GetPos(), Vector(-50, 0, 0))
            p.lookingAt = screen
            hook.Run("KeyPress", p, USE)
        elseif k == "count" and st.event == "vort_freed" then
            -- one of the kin, collared, sweeping the street: up close, looking at it, the unshackle action (F2), then
            -- ten seconds keeping still while the collar is cut. Never with a unit watching: the robot crouches on a
            -- side of it no unit is facing (the game's stealth), and tries again while one still looks its way.
            if LC.Busy and LC.Busy(p) then return end
            if now < (mem.useAt or 0) then return end
            mem.useAt = now + 2
            local v = q.data.target
            if not IsValid(v) then return "the collared vortigaunt is gone" end
            p.crouch = true
            for _, off in ipairs({ Vector(60, 0, 0), Vector(-60, 0, 0), Vector(0, 60, 0), Vector(0, -60, 0) }) do
                stand(p, v:GetPos(), off)
                if not LC.SeenBySecurity(p, 900) then break end
            end
            p.lookingAt = v
            local okU, why = LC.StartUnshackle(p)
            mem.tries = (mem.tries or 0) + 1
            if okU == false and mem.tries > 30 then return "the collar would not come off: " .. tostring(why) end
        elseif k == "count" and st.event == "loyalty_prisoner" then
            mem.waiting = true -- (carry on, and wait to be called to the cells: stories.lua, the loyalty test)
        elseif k == "count" and (st.event == "loyalty_hit" or st.event == "loyalty_kill") then
            -- the loyalty test's prisoner, in the cell the robot was put in (leaving it is refusing): punched six times,
            -- then finished, as the fists would do it (the hit, then the death)
            if now < (mem.useAt or 0) then return end
            mem.useAt = now + 1
            local who = q.data.target
            if not IsValid(who) then return end
            p.lookingAt = who
            if st.event == "loyalty_hit" then
                hook.Run("EntityTakeDamage", who, _dmg(p, 10))
            elseif who:IsPlayer() then
                -- (a real prisoner: the death as the game hears it; he is back on his feet a moment later, as after any death)
                who.alive = false
                hook.Run("PlayerDeath", who, p, p)
                timer.Simple(5, function() if IsValid(who) and not who:Alive() then who.alive = true who:Spawn() end end)
            else
                who:SetHealth(0)
                hook.Run("OnNPCKilled", who, p, p)
                if who:IsValid() then who:Remove() end
            end
        elseif k == "count" and st.poll and st.event ~= "served" and st.event ~= "used_npc" then
            -- a step the job watches for itself (meat in the crate, a wound patched): each needs its own doing
            return "the robot can't do this step yet: count / " .. tostring(st.event)
        elseif k == "count" and st.event == "used_npc" then
            if now < (mem.useAt or 0) then return end
            mem.useAt = now + 1
            local list = matching(q, st, p)
            if #list == 0 then
                -- nobody counts from here (a rule about where you stand, or who is watching): try by someone else
                mem.turn = (mem.turn or 0) + 1
                local all = people("citizen")
                if #all > 0 then stand(p, all[(mem.turn - 1) % #all + 1]:GetPos(), Vector(40, 0, 0)) end
                return
            end
            for _, npc in ipairs(list) do
                local nst = LC.NPCs[npc]
                if nst and now >= (nst.nextUse or 0) then use(p, npc) return end
            end
        elseif k == "count" and st.event == "served" then
            if st.pos then stand(p, st.pos) end -- (the line is served while you stand by it)
            mem.waiting = true
        elseif k == "count" and st.event == "admin_attempt" then
            -- her address: from the crowd, a shot at her, as the game runs one (the bullet, then the hit)
            if now < (mem.useAt or 0) then return end
            mem.useAt = now + 2
            local S = LC.SpeechSession and LC.SpeechSession()
            local her = S and ((IsValid(S.by) and S.by) or (IsValid(S.her) and S.her)) or nil
            if not her then return end -- (her guards have her, or it is over: the job is done or calls itself off)
            stand(p, S.crowd.pos)
            p.lcProtectUntil = 0 -- (no longer new in the city)
            local src = p:GetPos() + Vector(0, 0, 60)
            local to = her:GetPos() + Vector(0, 0, 40) - src
            hook.Run("EntityFireBullets", p, { Src = src, Dir = to:GetNormalized(), Distance = to:Length() + 50 })
            hook.Run("EntityTakeDamage", her, _dmg(p, 20))
        elseif k == "count" and st.event == "game_done" then
            mem.game = true
            local g = LC.JobGames and LC.JobGames[p]
            if g and now - (g.startT or now) >= 3 then
                mem.skipped = (mem.skipped or 0) + 1 -- (the games have their own robots: this one is ended as an admin's test ends it)
                LC.JobGameEnd(p, "test")
            elseif not g then
                mem.noGame = (mem.noGame or 0) + 0.5
                if mem.noGame > 10 then return "the step waits for a game that never started" end
            end
        else
            return "the robot can't do this step yet: " .. tostring(k) .. (st.event and (" / " .. tostring(st.event)) or "")
        end
    end

    ------------------------------------------------------------------
    -- One job, start to finish
    ------------------------------------------------------------------
    local function fresh(f, t)
        local special, xp = nil, 900
        if t.id == "res_ministry" then f, special, xp = "resistance", "chaplain", 200 end
        if t.id == "res_vort_sense" or t.id == "res_vort_kin" then special = "vortigaunt" end -- (a free vortigaunt's own jobs)
        R.n = (R.n or 0) + 1
        return T.newPlayer("Robot" .. R.n, f, special, xp)
    end
    local function xpOf(p)
        local f = p:GetNW2String("lcf_faction", "")
        return tonumber(p:GetPData("lcf_xp_" .. f, 0)) or 0
    end

    -- A supply run under way to the Resistance's headquarters (sv_livingcity_supplylines.lua): a territory of the
    -- robot's own with its crate, its flag up, a road route to it, and the courier setting out.
    local function supplyRun()
        local S, B = LC.SupplyLines, LC.Base
        if not (S and B and LC.SupplyLineStart) then error("no supply lines in this build") end
        if S.CallOff then S.CallOff() end
        local at = Vector(-120000, 120000, 0)
        local z = LC.AddZone(at, 500, "rebel", 0)
        local zone = LC.RebelLeader and LC.RebelLeader(z) or z
        local crate
        if not (LC.RebelProps[zone] and IsValid(LC.RebelProps[zone].cache)) then
            crate = ents.Create("prop_physics")
            crate:SetModel("models/items/item_item_crate.mdl") crate:SetPos(at + Vector(40, 0, 0)) crate:Spawn()
            crate.lcStock = 0
            LC.RebelProps[zone] = { cache = crate, pots = {} }
        end
        local was, running = B.S, LC.Running
        B.S, LC.Running = { state = "live", zone = zone, pos = at }, true
        local pts = {}
        for i, off in ipairs({ Vector(1800, 0, 0), Vector(1200, 200, 0), Vector(700, 0, 0) }) do pts[i] = LC.AddPoint(at + off, 0, "supplyroad", 1) end
        local okS, why = LC.SupplyLineStart("road")
        if not okS then error("the supply run would not set out: " .. tostring(why)) end
        return function()
            local courier = (S.run or S.last or {}).courier
            S.CallOff()
            if IsValid(courier) then courier:Remove() end
            for _, e in ipairs(ents.FindInSphere(at, 900)) do if IsValid(e) and e:GetClass() == "lc_item" then e:Remove() end end
            for _, pt in ipairs(pts) do LC.RemovePoint(pt) end
            if crate then crate:Remove() LC.RebelProps[zone] = nil end
            LC.RemoveZone(z)
            B.S, LC.Running, S.nextAt = was, running, nil
        end
    end

    -- The suppression core under the Nexus (sv_livingcity_swarmcore.lua), stopped, its three consoles cut, at a place of
    -- the robot's own: the machine, its two relays, the consoles' marks, the button and the Combine's way in.
    local function stoppedCore(at)
        local W = LC.Swarm
        if not (W and W.CoreStages) then error("no suppression core in this build") end
        local made = {}
        local function put(cls, name, off)
            local e = ents.Create(cls) e:SetName(name) e:SetPos(at + off) e:Spawn()
            made[#made + 1] = e
        end
        put("func_tracktrain", "lc_core_machine", Vector(0, 400, 96))
        put("info_target", "lc_core_room", Vector(0, 0, 0))
        put("logic_relay", "lc_core_stop", Vector(0, 0, -40))
        put("logic_relay", "lc_core_start", Vector(16, 0, -40))
        for i, off in ipairs({ Vector(-300, 0, 0), Vector(0, 300, 0), Vector(300, 0, 0) }) do put("info_target", "lc_core_panel_" .. i, off) end
        put("func_button", "lc_core_button", Vector(0, -300, 40))
        put("info_target", "lc_core_combine_way", Vector(0, -1400, 0))
        local was = W.core
        -- (cut long enough ago for the Combine to mend: their job is on the board only then, 45 minutes after the sabotage)
        local long = CurTime() - (W.CORE_MEND_AFTER or 0)
        W.core = { running = false, cut = { true, true, true }, cutAt = { long, long, long }, applied = true, posted = true }
        return function()
            for _, e in ipairs(made) do if IsValid(e) then e:Remove() end end
            W.core = was
            if W.CoreFx then W.CoreFx() end -- (nothing of the staged core's left smoking)
            if LC.CheckCityGrid then LC.CheckCityGrid() end
        end
    end

    -- Wounded people for someone with The Blessing to heal: n of the city's citizens, hurt.
    local function wounded(n)
        local hurt = {}
        for _, npc in ipairs(people("citizen")) do
            if #hurt >= n then break end
            if npc:GetClass() == "npc_citizen" and npc:Health() >= npc:GetMaxHealth() then
                hurt[#hurt + 1] = { npc = npc, hp = npc:Health() }
                npc:SetHealth(math.max(1, math.floor(npc:GetMaxHealth() * 0.4)))
            end
        end
        if #hurt < n then error("only " .. #hurt .. " citizens in the robot's city to be the wounded") end
        return function()
            for _, h in ipairs(hurt) do if IsValid(h.npc) and h.npc:Health() > 0 then h.npc:SetHealth(h.hp) end end
        end
    end

    -- One of the server's settings at another value while a job is played.
    local function setting(name, v)
        local cv = GetConVar(name)
        if not cv then error("no setting " .. name) end
        local was = cv.v
        cv.v = v
        return function() cv.v = was end
    end

    -- Overwatch soldiers coming down by dropship (sv_livingcity_resistanceops.lua), at a landing zone of the robot's own.
    local function drop()
        if LC.OverwatchDrop then LC.EndOverwatchDrop() end
        local okD, d = LC.StartOverwatchDrop(Vector(-60000, 60000, 0))
        if not okD then error("the dropship would not come: " .. tostring(d)) end
        return function()
            if LC.OverwatchDrop == d then LC.EndOverwatchDrop() end
            for _, s in ipairs(d.soldiers) do if IsValid(s) then LC.NPCs[s] = nil s:Remove() end end
        end
    end

    -- A Combine Prison Guard's board (sv_livingcity_prisonguard.lua): the robot is one while the job is played.
    local function prisonGuard(p)
        local f = LCF and LCF.ById and LCF.ById.cp
        local rank
        for i, r in ipairs(f and f.ranks or {}) do if r.name == "Combine Prison Guard" then rank = i end end
        if not rank then error("no Combine Prison Guard rank in this build") end
        if IsValid(p) then p:SetNW2Int("lcf_rank", rank) end
        return function() end
    end

    -- A job offered only while something is on in the city that is not one of its events: the robot's city
    -- is given it while the job is played. id -> function() -> what puts the city back. A story's part is
    -- given its own the same way, under "chain/part".
    local STAGED = {
        -- the chaplain's flock: wounded people to lay hands on
        res_ministry = function() return wounded(4) end,
        ["flock/lost"] = function() return wounded(3) end,
        -- the loyalty test waits (lc_loyalty_wait: 15 minutes) for a Resistance player to be caught and put in a
        -- cell before it uses an NPC: a minute of it here
        ["molehunt/hunt"] = function() return setting("lc_loyalty_wait", 1) end,
        -- the dropship on its way with Overwatch soldiers: the units hold the landing zone, the Resistance ambushes it
        cp_securelz = function() return drop() end,
        res_ambushlz = function() return drop() end,
        pg_inspect = prisonGuard, pg_question = prisonGuard, pg_break = prisonGuard, pg_riot = prisonGuard,
        -- ours shot against a wall, and the Resistance's answer up for the taking (sv_livingcity_rebelanswer.lua)
        res_revenge = function()
            local AM = LC.RebelAftermath
            local was = AM.revengeUntil
            if LC.RebelAftermathFor("reprisal") ~= "revenge" then error("the reprisal set no answer going") end
            return function() AM.revengeUntil = was end
        end,
        -- a city screen the Resistance has just wired into (LC.HijackStart): a minute to get there and cut it
        cp_retakescreen = function()
            local screen = ents.Create("lc_screen") screen:SetPos(Vector(-60000, 50000, 0)) screen:Spawn()
            if not LC.HijackStart(screen, nil) then screen:Remove() error("the screen would not be hijacked") end
            return function()
                if IsValid(screen) then screen:SetNW2Float("lc_hijacked_until", 0) screen:Remove() end
                LC.LastHijack = nil
            end
        end,
        -- the city fallen to the swarm, two copies of the thumper module left stopped and broken (sv_livingcity_swarm.lua)
        res_thumpers = function()
            local W, A = LC.Swarm, LC.Antlions
            if not (W and A and A.Set) then error("no swarm in this build") end
            local at, made = Vector(-80000, 80000, 0), {}
            for i, tag in ipairs({ "", "2" }) do
                local o = at + Vector(i * 3000, 0, 0)
                local th = ents.Create("prop_thumper") th:SetName("lc_thumper" .. tag .. "_head") th:SetPos(o) th:Spawn()
                local relay = ents.Create("logic_relay") relay:SetName("lc_thumper" .. tag .. "_start") relay:SetPos(o + Vector(200, 0, 0))
                local button = ents.Create("func_button") button:SetName("lc_thumper" .. tag .. "_button") button:SetPos(o + Vector(220, 0, 0))
                made[#made + 1], made[#made + 1], made[#made + 1] = th, relay, button
                A.Set(th, false)
                W.S.broken[th] = true
            end
            local ours, fallen = W.CityOurs, W.S.fallen
            W.CityOurs, W.S.fallen = function() return true end, true
            -- (and the suppression core, left stopped: one more of what the job starts again)
            local core = W.CoreStages and stoppedCore(at + Vector(0, 6000, 0))
            return function()
                for e in pairs(A.out) do if IsValid(e) and table.HasValue(made, e.lcThumper) then e:Remove() A.out[e] = nil end end
                for _, e in ipairs(made) do A.stopped[e] = nil if A.calm then A.calm[e] = nil end if IsValid(e) then e:Remove() end end
                W.CityOurs, W.S.fallen, W.S.broken = ours, fallen, {}
                if core then core() end
            end
        end,
        -- the suppression core stopped by the Resistance, its consoles cut (sv_livingcity_swarmcore.lua)
        cmb_core = function() return stoppedCore(Vector(-70000, 70000, 0)) end,
        res_supplyescort = function() return supplyRun() end,
        cp_supplystop = function() return supplyRun() end,
        -- the Union paymaster on his walk with the wages (sv_livingcity_resistancemoney.lua)
        res_paymaster = function()
            if LC.Paymaster then LC.EndPaymaster("silent") end
            local okP, why = LC.StartPaymaster()
            if not okP then error("the paymaster would not set out: " .. tostring(why)) end
            return function() if LC.Paymaster then LC.EndPaymaster("silent") end end
        end,
        -- her address (the city's own Administrator), at a stand and a crowd point of the robot's own
        res_regicide = function(p)
            if IsValid(p) then p:SetNW2Int("lcf_rank", 3) end -- (Fighters and up: the owner, 17 November)
            -- (and on the board only while nobody leads the Resistance, the owner, 18 November: a Commander or a
            -- Lieutenant playing in the robot's city is a Fighter while the job is played)
            local led = {}
            for _, o in ipairs(player.GetAll()) do
                if o ~= p and o:GetNW2String("lcf_faction", "") == "resistance" and o:GetNW2Int("lcf_rank", 1) >= 4 then
                    led[o] = o:GetNW2Int("lcf_rank", 1)
                    o:SetNW2Int("lcf_rank", 3)
                end
            end
            local at = Vector(-90000, 90000, 0)
            local stand0 = LC.AddPoint(at + Vector(0, 500, 0), 270, "speech", 0)
            local crowd0 = LC.AddPoint(at, 90, "speechcrowd", 0)
            if LC.SpeechSession() then LC.EndSpeech() end
            LC.CallSpeech(nil, nil)
            return function()
                if LC.AdminExfil() then
                    local guards = LC.AdminExfil().guards
                    LC.AdminExfilEnd(false)
                    for _, g in ipairs(guards) do if IsValid(g) then g:Remove() end end
                end
                if LC.SpeechSession() then LC.EndSpeech() end
                LC.AdminPlotEnd()
                if LC.Event == "lockdown" then LC.EndEvent(true) end
                LC.AdminAttemptSpoken()
                for _, e in ipairs(ents.FindByClass("lc_adminglass")) do e:Remove() end
                LC.RemovePoint(stand0)
                LC.RemovePoint(crowd0)
                for o, r in pairs(led) do if IsValid(o) then o:SetNW2Int("lcf_rank", r) end end
            end
        end,
    }

    local drive
    local function play(t, f, mode)
        R.choiceN = 0
        local row = { id = t.id, side = f, mode = mode }
        local p = fresh(f, t)
        -- a job posted only during one of the city's events: the event is on while the robot does it
        local event
        if t.during and not (LC.Event and table.HasValue(t.during, LC.Event)) then
            event = t.during[1]
            if not (LC.StartEvent and LC.StartEvent(event)) then
                row.result, row.why = "not offered", "the city's event it goes with (" .. tostring(event) .. ") would not start here"
                return row, p
            end
            _run(1)
        end
        row.event = event
        if STAGED[t.id] then
            local okS, undo = pcall(STAGED[t.id], p)
            if not okS then row.result, row.why = "ERROR", "setting the city up for it: " .. tostring(undo) return row, p end
            row.undo = undo
        end
        local okA, avail = pcall(function() return not t.available or t.available(p) end)
        if not okA then row.result, row.why = "ERROR", "available: " .. tostring(avail) return row, p end
        if not avail then row.result, row.why = "not offered", "its own conditions are not met in the robot's city" return row, p end
        local spec, err
        for _ = 1, 5 do
            local okB, s = pcall(t.build, p)
            if not okB then err = s break end
            if s then spec = s break end
        end
        if err then row.result, row.why = "ERROR", "build: " .. tostring(err) return row, p end
        if not spec then row.result, row.why = "not built", "nothing in the robot's city to build it from" return row, p end

        R.pid = (R.pid or 700000) + 1
        spec.id, spec.tmpl, spec.violent, spec.faction = R.pid, t, t.violent, f
        spec.squad, spec.during = spec.squad or t.squad, t.during
        spec.expiresPost, spec.data = CurTime() + 999, spec.data or {}
        LC.Postings[f] = LC.Postings[f] or {}
        table.insert(LC.Postings[f], spec)
        return drive(p, row, spec, mode), p
    end

    -- Take the posting and do it. Fills in the row: result, why, seconds, pay, how much was said.
    function drive(p, row, spec, mode)
        p.lcqNext = 0
        row.title, row.reward, row.limit = spec.title, spec.reward, spec.limit or 300
        R.pid = (R.pid or 700000) + 1

        local chat0, err0, hid0, xp0, t0 = #(p.chat or {}), #_errors, LC.ErrorsCount and LC.ErrorsCount() or 0, xpOf(p), CurTime()
        -- what its posting says it pays (LC.PostingPay: every job lists its credits, the owner, 19 November), and what it pays
        local okPay, said, saidFund, saidGames = pcall(LC.PostingPay, p, spec)
        if okPay then row.said, row.saidFund, row.saidGames = said, saidFund, saidGames end
        local cr0, fund0 = LC.Credits(p), LC.ResistanceFund and LC.ResistanceFund() or 0
        -- (a unit's ration coupons come every ten minutes whatever it is doing: not the job's pay, so none come while it plays)
        p.lcnRationAt = CurTime() + 1e6
        local notices, baseNotice = 0, LC.Notice
        LC.Notice = function(who, ...) if who == p then notices = notices + 1 end return baseNotice(who, ...) end
        local finished, success
        local hookId = "Robot" .. R.pid
        hook.Add("LivingCityQuestComplete", hookId, function(who) if who == p then finished, success = true, true end end)
        hook.Add("LivingCityQuestFailed", hookId, function(who) if who == p then finished, success = true, false end end)

        local okC, errC = pcall(LC.AcceptPosting, p, spec.id)
        local q = LC.QuestOf[p]
        local mem = { roll = (mode == "fail") and 1 or 20, want = (mode == "fail") and "first" or mode }
        local path, sig, sigAt, cant = {}, nil, CurTime(), nil
        if not okC then row.result, row.why = "ERROR", "accept: " .. tostring(errC)
        elseif not q then row.result, row.why = "FAILED", "taken, and it did not start"
        else
            local cap = row.limit + 150
            while not finished and CurTime() - t0 < cap do
                local st = q.stages[q.stage]
                if not st then break end
                local label = tostring(st.kind) .. (st.kind == "count" and (st.search and ":search" or (":" .. tostring(st.event))) or "")
                    .. (st.kind == "target" and (":" .. tostring(st.action)) or "")
                if path[#path] ~= label or mem.stage ~= q.stage then
                    path[#path + 1] = label
                    mem.stage, mem.useAt, mem.killAt, mem.arrestAt, mem.fetched, mem.waiting, mem.noGame = q.stage, nil, nil, nil, nil, nil, nil
                end
                local now = CurTime()
                local okD, why = pcall(act, p, q, st, now, mem)
                if not okD then row.result, row.why = "ERROR", "the robot's own step: " .. tostring(why) break end
                if why then cant = why break end
                _run(0.5)
                -- stuck: the same step, nothing counted, for a minute and a half of doing it
                local s2 = string.format("%d|%s|%s", q.stage, tostring(st.got), tostring(st.progress))
                if s2 ~= sig then sig, sigAt = s2, CurTime() end
                local patience = (mem.waiting or st.kind == "survive" or st.kind == "hold") and (row.limit + 100) or 90
                if CurTime() - sigAt > patience and not finished then
                    row.result = "STUCK"
                    row.why = string.format("step %d of %d (%s): \"%s\"", q.stage, #q.stages, label, tostring(st.text))
                    break
                end
            end
        end
        hook.Remove("LivingCityQuestComplete", hookId)
        hook.Remove("LivingCityQuestFailed", hookId)
        LC.Notice = baseNotice
        row.secs = CurTime() - t0
        row.path = table.concat(path, " > ")
        row.chat, row.notices, row.xp = #(p.chat or {}) - chat0, notices, xpOf(p) - xp0
        row.skipped = mem.skipped
        if os.getenv("ROBOT_DEBUG") then for i = chat0 + 1, #(p.chat or {}) do print("DBGCHAT " .. tostring(row.id) .. " " .. tostring(p.chat[i])) end end
        row.cr, row.fund = LC.Credits(p) - cr0, (LC.ResistanceFund and LC.ResistanceFund() or 0) - fund0
        if not row.result then
            if cant then row.result, row.why = "robot can't", cant
            elseif finished and success then row.result = "done"
            elseif finished then
                -- what the game said when it called the job off
                local said = ""
                for i = #(p.chat or {}), math.max(1, chat0), -1 do
                    local l = tostring(p.chat[i])
                    if string.find(l, "Failed:", 1, true) then said = l break end
                end
                row.result, row.why = "FAILED", said
            else row.result, row.why = "TIMED OUT", "still going after " .. math.floor(row.secs) .. " seconds" end
        end
        -- paid what its posting said? (a game ended as an admin's test pays what it had so far: it may be under the game's least)
        if row.result == "done" and row.said then
            local lo, hi = row.said[1], row.said[2]
            if row.skipped and row.saidGames then lo = lo - row.saidGames[1] end
            local f = row.saidFund
            if row.cr < lo or row.cr > hi then
                row.payOff = string.format("paid %d credits, its posting said %s", row.cr, row.said[1] == row.said[2] and tostring(hi) or (row.said[1] .. "-" .. hi))
            elseif row.fund > 0 and not f then
                row.payOff = string.format("the fund had %d, its posting said nothing", row.fund)
            elseif f and (row.fund < f[1] or row.fund > f[2]) then
                row.payOff = string.format("the fund had %d, its posting said %d-%d", row.fund, f[1], f[2])
            end
        end
        if KNOWN[row.id] and (row.result == "FAILED" or row.result == "STUCK" or row.result == "TIMED OUT") then
            row.was, row.result, row.why = row.result, "KNOWN", KNOWN[row.id]
        end
        if #_errors > err0 then row.errors = tostring(_errors[#_errors]) end
        if LC.ErrorsCount and LC.ErrorsCount() > hid0 then
            local e = LC.Err.list[#LC.Err.list]
            row.errors = (row.errors and (row.errors .. " | ") or "") .. tostring(e and e.msg)
        end
        if LC.QuestOf[p] then pcall(LC.AbandonQuest, p) end
        if LC.JobGames and LC.JobGames[p] then pcall(LC.JobGameEnd, p, "quit") end
        return row
    end
    local function playAndTidy(t, f, mode)
        local row, p = play(t, f, mode)
        if row.undo then
            local okU, errU = pcall(row.undo)
            if not okU then row.errors = "putting the city back: " .. tostring(errU) end
            row.undo = nil
        end
        if row.event and LC.Event == row.event and LC.EndEvent then pcall(LC.EndEvent, true) end
        if LC.QuestOf[p] then pcall(LC.AbandonQuest, p) end
        if p and p:IsValid() then pcall(hook.Run, "PlayerDisconnected", p) p:Remove() end
        return row
    end

    -- Did the job go differently the second time (the hooks in the other order)? Only when both
    -- times it was really played: one that wasn't offered, or that the robot can't do, says nothing.
    local PLAYED = { done = true, FAILED = true, STUCK = true, ["TIMED OUT"] = true, ERROR = true }
    local function differs(row, other)
        local a, b = row.was or row.result, other.was or other.result
        if not (PLAYED[a] and PLAYED[b]) or a == b then return nil end
        return b .. (other.why and (" (" .. other.why .. ")") or "")
    end

    ------------------------------------------------------------------
    -- Every job on the boards, for every side it is offered to
    ------------------------------------------------------------------
    for _, t in ipairs(LC.QuestTemplates) do if wanted(t.id) then for _, MODE in ipairs(MODES) do
        local sides = {}
        for f in pairs(t.factions) do sides[#sides + 1] = f end
        table.sort(sides)
        for _, f in ipairs(sides) do
            local row = playAndTidy(t, f, MODE)
            R.rows[#R.rows + 1] = row
            -- The same job with the game's hooks answering in the other order. In the game the order two
            -- pieces of code hear of a key press in is not ours to choose, so a job must go the same either way.
            if row.result ~= "not offered" and row.result ~= "not built" then
                _HOOK_REVERSE = true
                local okR, other = pcall(playAndTidy, t, f, MODE)
                _HOOK_REVERSE = nil
                if not okR then row.other = "ERROR: " .. tostring(other) else row.other = differs(row, other) end
            end
        end
    end end end

    ------------------------------------------------------------------
    -- Stories: each chain from its first part to its end
    ------------------------------------------------------------------
    local function gone(p)
        if LC.QuestOf[p] then pcall(LC.AbandonQuest, p) end
        if p:IsValid() then pcall(hook.Run, "PlayerDisconnected", p) p:Remove() end
    end
    local function storyPlayer(chain)
        local sides = {}
        for f in pairs(chain.factions or {}) do sides[#sides + 1] = f end
        table.sort(sides)
        if #sides == 0 then sides = { "resistance", "cp", "citizen", "ota", "admin", "zombie" } end
        for _, f in ipairs(sides) do
            R.n = (R.n or 0) + 1
            local okP, p = pcall(T.newPlayer, "Robot" .. R.n, f, chain.special, 900)
            if okP and p and (not chain.special or p:GetNW2String("lcf_special", "") == chain.special) then return p, f end
            if okP and p then gone(p) end
        end
    end
    local function posting(p, id)
        for _, s in ipairs(LC.StoryPostings(p)) do if s.chain == id then return s end end
    end
    local function runChain(chain, mode)
        local rows = {}
        R.choiceN = 0
        local p, f = storyPlayer(chain)
        if not p then
            rows[1] = { id = chain.id, side = "?", result = "not offered", why = "the robot could not become who this story is for (" .. tostring(chain.special) .. ")" }
            return rows
        end
        -- (started as an admin starts one: lcq_startchain)
        local s = LC.Story(p)
        s.chains[chain.id] = { part = chain.start, data = {}, readyAt = 0 }
        LC.SaveStory(p)
        p.lcStoryPostings = nil
        local seen = {}
        for _ = 1, 14 do
            local cs = LC.ChainState(p, chain.id)
            if cs.done then break end
            local part = cs.part
            if part == nil then break end -- (turned down, or waiting to come round again: no part to play)
            local row = { id = chain.id .. "/" .. tostring(part), side = f, mode = mode }
            rows[#rows + 1] = row
            if seen[part] then row.result, row.why = "done", "(comes round again: " .. tostring(part) .. ")" row.again = true break end
            seen[part] = true
            local undo
            if STAGED[row.id] then
                local okS, u = pcall(STAGED[row.id], p)
                if not okS then row.result, row.why = "ERROR", "setting the city up for it: " .. tostring(u) break end
                undo = u
                p.lcStoryPostings = nil -- (built again, in the city as it now is)
            end
            local spec = posting(p, chain.id)
            if not spec then
                row.result, row.why = "not built", "this part gave the robot's city nothing to build it from (or its gate is shut)"
                if undo then pcall(undo) end
                break
            end
            drive(p, row, spec, mode)
            if undo then
                local okU, errU = pcall(undo)
                if not okU then row.errors = "putting the city back: " .. tostring(errU) end
            end
            if row.result ~= "done" then break end
            cs = LC.ChainState(p, chain.id)
            cs.readyAt = 0 -- (the wait between parts is real hours: skipped)
            p.lcqNext = 0
        end
        local cs = LC.ChainState(p, chain.id)
        if cs.done and rows[#rows] then rows[#rows].ended = tostring(cs.done) end
        gone(p)
        return rows
    end
    for _, chain in ipairs(LC.ChainList) do for _, MODE in ipairs(MODES) do
        if chain.id ~= "shift" and wanted(chain.id) then
            local rows = runChain(chain, MODE)
            _HOOK_REVERSE = true
            local okR, other = pcall(runChain, chain, MODE)
            _HOOK_REVERSE = nil
            for i, row in ipairs(rows) do
                local o = okR and other[i]
                if not okR then row.other = "ERROR: " .. tostring(other)
                elseif o and o.id == row.id and not row.again then
                    -- (a story that took another turn the second time is another story, not another order)
                    row.other = differs(row, o)
                end
                R.rows[#R.rows + 1] = row
            end
        end
    end end

    ------------------------------------------------------------------
    -- Union jobs: every kind of shift each job has
    ------------------------------------------------------------------
    local jobs = {}
    for id in pairs(LCJ and LCJ.ById or {}) do jobs[#jobs + 1] = id end
    table.sort(jobs)
    local shift = LC.Chains and LC.Chains.shift
    for _, jid in ipairs(shift and jobs or {}) do if wanted("shift/" .. jid) then
        local played = {}
        for _, reverse in ipairs({ false, true }) do
            for _ = 1, 10 do
                R.n = (R.n or 0) + 1
                local p = T.newPlayer("Robot" .. R.n, "citizen", nil, 900)
                local okJ = LC.SetJob(p, jid, true)
                p.lcStoryPostings = nil
                local spec = okJ ~= false and posting(p, "shift")
                local key = spec and tostring(spec.title)
                if not spec then
                    if not played["none"] and not reverse then
                        played["none"] = true
                        R.rows[#R.rows + 1] = { id = "shift/" .. jid, side = "citizen", result = "not built",
                            why = "no shift of this job could be built in the robot's city" }
                    end
                elseif not reverse and not played[key] then
                    local row = { id = "shift/" .. jid, side = "citizen", mode = "first" }
                    played[key] = row
                    R.rows[#R.rows + 1] = row
                    row.id = "shift/" .. jid .. " " .. string.gsub(key, "^.-: .-: ", "")
                    drive(p, row, spec, "first")
                elseif reverse and played[key] and not played[key].checked then
                    played[key].checked = true
                    local row = { id = played[key].id, side = "citizen", mode = "first" }
                    _HOOK_REVERSE = true
                    local okD = pcall(drive, p, row, spec, "first")
                    _HOOK_REVERSE = nil
                    if not okD then played[key].other = "ERROR" else played[key].other = differs(played[key], row) end
                end
                gone(p)
            end
        end
    end end

    ------------------------------------------------------------------
    -- The report
    ------------------------------------------------------------------
    local counts, order = {}, { "done", "FAILED", "STUCK", "TIMED OUT", "ERROR", "KNOWN", "robot can't", "not offered", "not built" }
    local twoWays = 0
    for _, row in ipairs(R.rows) do
        counts[row.result] = (counts[row.result] or 0) + 1
        if row.other then twoWays = twoWays + 1 end
    end
    say("ROBOT PLAYERS: %d jobs (every job on the boards for each side it is offered to, every part of every story, every Union shift)", #R.rows)
    for _, k in ipairs(order) do if counts[k] then say("  %-12s %d", k, counts[k]) end end
    say("  %-12s %d (a different result with the hooks answering in the other order)", "ORDER", twoWays)
    local off = {}
    for _, row in ipairs(R.rows) do if row.payOff then off[#off + 1] = row end end
    say("  %-12s %d (paid other than its posting on the board said)", "PAY", #off)
    for _, row in ipairs(off) do say("    %-11s %-34s %s", row.side, string.sub(row.id, 1, 34), row.payOff) end
    say("")
    say("%-11s %-34s %-11s %5s %4s %4s %4s %3s  %s", "side", "job", "result", "secs", "xp", "cr", "chat", "ntc", "steps, and why")
    for _, row in ipairs(R.rows) do
        if row.mode and row.mode ~= "first" then row.id = row.id .. " [" .. row.mode .. "]" end
        say("%-11s %-34s %-11s %5s %4s %4s %4s %3s  %s%s%s%s", row.side, string.sub(row.id, 1, 34), row.result,
            row.secs and string.format("%d", row.secs) or "", row.xp and tostring(row.xp) or "", row.cr and tostring(row.cr) or "", row.chat and tostring(row.chat) or "",
            row.notices and tostring(row.notices) or "", row.path or "", row.why and ((row.path and "  << " or "") .. row.why) or "",
            row.skipped and "  (game ended as a test)" or "", row.errors and ("  !! " .. row.errors) or "")
        if row.other then say("%-11s %-34s %-11s %s", "", "", "ORDER", "the other way round: " .. row.other) end
        if row.payOff then say("%-11s %-34s %-11s %s", "", "", "PAY", row.payOff) end
    end
    R.counts = counts
    R.text = table.concat(R.lines, "\n")
    return R
end
