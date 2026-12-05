--[[
    Living City: after an incident (4 December)

    When somebody dies in the street, the street notices, once it is quiet again:

      Lookers    up to LOOKERS (4) calm citizens within HEAR (900) units with nothing else on walk to a
                 spot a few steps from the body, face it and stand a while (12 to 25 seconds). The first
                 to arrive says a word. Nobody is held to it: they walk and stand as on any errand of
                 their own, so a shot still frightens them, a unit can still stop them and curfew still
                 sends them home.
      The unit   one free Civil Protection unit within UNIT_HEAR (2000) walks over, looks down at the
                 body a few seconds and goes back to its round.

    The dampers (docs/dev/npc-ai-lessons.md, "Crowd dampers" and "After an incident"), so a street never turns into a crowd scene:
      * nobody comes while it is still going on: a hostile NPC within 800 of the body or a frightened
        citizen within 500 puts it off, and after WAIT (40) seconds of that the death is forgotten;
      * the frightened never come, and a looker who takes fright or is taken for something else is let go;
      * four lookers and one unit to a death, never more;
      * one gathering to a place (AREA, 600 units) a minute: a massacre draws one knot of people.

    lc_aftermath (1; 0: nobody comes). Nothing is written on anybody's screen.
]]

LC = LC or {}

local FLAGS = bit.bor(FCVAR_ARCHIVE, FCVAR_REPLICATED)
local cvOn = CreateConVar("lc_aftermath", "1", FLAGS, "After a death in the street, once it is quiet, a few calm citizens nearby come to look and a free unit walks over (0: nobody comes)")

local LOOKERS = 4
local HEAR, UNIT_HEAR = 900, 2000
local AREA, AREA_GAP = 600, 60
local SETTLE, WAIT = 5, 40
local RING_MIN, RING_MAX = 150, 280
local WALK = 35
local UNIT_STAND = 70
local ROLES = { citizen = true, cop = true, soldier = true, rebel = true }
local SHOCK = { "gordead_ques10", "gordead_ques06", "gordead_ans04", "goodgod", "ohno" }

LC.Aftermaths = LC.Aftermaths or {}
LC.AftermathStats = LC.AftermathStats or { deaths = 0, merged = 0, gathered = 0, forgotten = 0 }
LC.AftermathLookers, LC.AftermathArea = LOOKERS, AREA

local function Up(npc) return IsValid(npc) and npc:Health() > 0 end

local function Walking(st) return st.state == "idle" or st.state == "moving" end

local function FreeCitizen(st)
    return st.role == "citizen" and Walking(st) and not st.fear and not st.test and not st.questLock and not st.leaving
        and not st.subject and not st.snitchReport and not st.mindErrand and not st.npcWork and not st.unmanaged
        and not st.looking
end

local function FreeUnit(st)
    return st.role == "cop" and Walking(st) and not st.test and not st.questLock and not st.marching and not st.arrestDuty
        and not st.raid and not st.escortee and not st.subject and not st.workEscort and not st.holdPos and not st.npcWork
        and not st.skirmish and not st.guardZone and not st.exUnit and not st.unmanaged and not st.looking
end

-- Is it over? Nobody fighting near the body, nobody still frightened beside it.
local function Calm(pos)
    for npc, st in pairs(LC.NPCs or {}) do
        if Up(npc) then
            local d = npc:GetPos():DistToSqr(pos)
            if (st.state == "hostile" and d < 800 * 800) or (st.fear and d < 500 * 500) then return false end
        end
    end
    return true
end

local function CityQuiet()
    return not (LC.EndingAny and LC.EndingAny()) and LC.Event ~= "curfew" and LC.Event ~= "lockdown"
end

local function LetGo(st, inc)
    if st and st.looking == inc then st.looking = nil end
end

-- The death is noted. Returns what came of it: the incident (new, or the one already at that place).
function LC.AftermathAt(pos, now)
    if not cvOn:GetBool() or not pos then return nil end
    now = now or CurTime()
    local S = LC.AftermathStats
    S.deaths = S.deaths + 1
    for _, inc in ipairs(LC.Aftermaths) do
        if now - inc.at < AREA_GAP and inc.pos:DistToSqr(pos) < AREA * AREA then
            -- one gathering to a place: another death there only puts off a gathering that hasn't begun
            if not inc.started then inc.at = now end
            S.merged = S.merged + 1
            return inc
        end
    end
    local inc = { pos = pos, born = now, at = now, lookers = {} }
    table.insert(LC.Aftermaths, inc)
    return inc
end

local function Nearest(pos, range, ok, max)
    local found = {}
    for npc, st in pairs(LC.NPCs or {}) do
        if Up(npc) and ok(st) then
            local d = npc:GetPos():DistToSqr(pos)
            if d < range * range then found[#found + 1] = { npc = npc, st = st, d = d } end
        end
    end
    table.sort(found, function(a, b) return a.d < b.d end)
    while #found > max do table.remove(found) end
    return found
end

-- They set off. Each looker comes to the side of the body they are already on, spread a little.
local function Gather(inc, now)
    inc.started = now
    LC.AftermathStats.gathered = LC.AftermathStats.gathered + 1
    for i, f in ipairs(Nearest(inc.pos, HEAR, FreeCitizen, LOOKERS)) do
        local npc, st = f.npc, f.st
        local away = npc:GetPos() - inc.pos
        away.z = 0
        if away:LengthSqr() < 1 then away = Vector(1, 0, 0) end
        away:Normalize()
        local ang = away:Angle()
        ang:RotateAroundAxis(Vector(0, 0, 1), (i - 2.5) * 22)
        local spot = inc.pos + ang:Forward() * math.Rand(RING_MIN, RING_MAX)
        if f.d < RING_MAX * RING_MAX then spot = npc:GetPos() end -- (already beside it: they only turn to look)
        if f.d < RING_MAX * RING_MAX or LC.GoTo(npc, st, spot, false) then
            st.looking = inc
            inc.lookers[npc] = { spot = spot, at = now }
        end
    end
    local u = Nearest(inc.pos, UNIT_HEAR, FreeUnit, 1)[1]
    if u then
        local away = u.npc:GetPos() - inc.pos
        away.z = 0
        if away:LengthSqr() < 1 then away = Vector(1, 0, 0) end
        away:Normalize()
        local spot = inc.pos + away * UNIT_STAND
        if u.d < 120 * 120 or LC.GoTo(u.npc, u.st, spot, false) then
            u.st.looking = inc
            inc.unit = { npc = u.npc, spot = spot, at = now }
        end
    end
end

local function Murmur(npc, st)
    local path = "vo/npc/" .. (st.gender or "male") .. "01/" .. SHOCK[math.random(#SHOCK)] .. ".wav"
    if LC.OwnVoice and LC.OwnVoice(npc, st, path) then return end -- (their recorded lines are their only voice)
    npc:EmitSound(path, 65)
end

-- One who came: are they there yet, and when have they seen enough? False when they are done with it.
local function Step(inc, l, npc, near, stand, now)
    local st = LC.NPCs and LC.NPCs[npc]
    if not Up(npc) or not st or st.looking ~= inc or st.fear or st.questLock or not Walking(st) then return false end
    if l.untilT then
        -- (if the city has given them something else to do meanwhile, that is theirs to do)
        return now < l.untilT and st.state == "idle"
    end
    local d = npc:GetPos():DistToSqr(l.spot)
    if d < 70 * 70 or (st.state ~= "moving" and npc:GetPos():DistToSqr(inc.pos) < near * near) then
        if st.state == "moving" and npc.ClearSchedule then npc:ClearSchedule() end
        LC.SetState(npc, st, "idle")
        l.untilT = now + stand
        st.untilT = l.untilT
        if LC.Face then LC.Face(npc, inc.pos) end
        if st.role == "citizen" and not inc.said then inc.said = true Murmur(npc, st) end
        return true
    end
    if st.state ~= "moving" or now - l.at > WALK then return false end -- (couldn't get there, or it is too far to bother)
    return true
end

function LC.AftermathTick(now)
    now = now or CurTime()
    local list = LC.Aftermaths
    for i = #list, 1, -1 do
        local inc = list[i]
        if not inc.started then
            if now - inc.born > WAIT then
                table.remove(list, i)
                LC.AftermathStats.forgotten = LC.AftermathStats.forgotten + 1
            elseif now - inc.at >= SETTLE and cvOn:GetBool() and CityQuiet() and Calm(inc.pos) then
                Gather(inc, now)
            end
        else
            local left = false
            for npc, l in pairs(inc.lookers) do
                if Step(inc, l, npc, RING_MAX + 150, l.stand or math.Rand(12, 25), now) then
                    left = true
                else
                    LetGo(LC.NPCs and LC.NPCs[npc], inc)
                    inc.lookers[npc] = nil
                end
            end
            local u = inc.unit
            if u then
                if Step(inc, u, u.npc, 200, 6, now) then
                    left = true
                else
                    LetGo(LC.NPCs and LC.NPCs[u.npc], inc)
                    inc.unit = nil
                end
            end
            if not left and now - inc.at > AREA_GAP then table.remove(list, i) end
        end
    end
end

-- Who is looking at what, for the tests and the debug report.
function LC.AftermathCount(inc)
    local n = 0
    for _ in pairs(inc and inc.lookers or {}) do n = n + 1 end
    return n, inc and inc.unit and inc.unit.npc or nil
end

hook.Add("OnNPCKilled", "LivingCityAftermath", function(npc)
    local st = IsValid(npc) and LC.NPCs and LC.NPCs[npc]
    if st and ROLES[st.role] and not st.test then LC.Try(LC.AftermathAt, npc:GetPos(), CurTime()) end
end)

hook.Add("PlayerDeath", "LivingCityAftermath", function(ply)
    if IsValid(ply) then LC.Try(LC.AftermathAt, ply:GetPos(), CurTime()) end
end)

timer.Create("LivingCityAftermath", 0.5, 0, function()
    if #LC.Aftermaths == 0 then return end
    local ok, err = LC.Try(LC.AftermathTick, CurTime())
    if not ok and LC.Error then LC.Error("after an incident", err) end
end)
