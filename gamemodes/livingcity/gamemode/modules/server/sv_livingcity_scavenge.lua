--[[
    Living City: getting by

      Scavenging    press E on a bin or dumpster and go through it: scrap,
                    bottles, cans, now and then a tin of food or a seed
                    packet. Each bin has to fill up again before it's worth
                    another look. Units don't go through bins.
      Fishing       a fishing line (Commissary) and the canal: stand in the
                    water or look at it, keep still, and wait for a bite.
                    Raw fish needs cooking.
      Gardens       pots in rebel territory. Plant a seed packet, come back
                    in a few minutes, harvest real vegetables. Anyone can
                    harvest a ripe pot (so watch yours). Units uproot them.
      Supplies      every rebel zone keeps a supply crate the Resistance eat
                    from: one tin each every 15 minutes. Supplies come in
                    every lc_food_restock_minutes or so, sized to how many
                    Resistance are online, enough for about half of what they
                    eat (lc_food_availability): it runs out regularly whether
                    two are fighting or forty. Supply runs (a Resistance job),
                    donations (!donate next to it) and the rebels' scavenging
                    runs fill it too. A unit who finds it confiscates the lot.
      Graffiti      a spray can and a wall: the lambda goes up for everyone to
                    see. Seen doing it, you're wanted for vandalism. Tags near
                    rebel ground help it spread. Units and loyal citizens scrub
                    them off (E on the tag) for XP or standing.

      lc_scavenge_refill <s>   seconds before a bin is worth searching again (1800)
      lc_garden_minutes <m>    minutes for a pot to ripen (8)
      lc_cache_max <n>         most meals a supply crate holds (12; more when many Resistance are online)
      lc_cache_trickle <m>     minutes per meal the crate gains by itself (5; only with lc_food_scaling 0)
      lc_food_scaling <0/1>    supplies sized to the Resistance online (1)
      lc_food_availability <f> share of what they eat that the crates bring in (0.5)
      lc_food_restock_minutes <m> minutes between supplies, give or take a quarter (20)
      lc_tag_minutes <m>       how long a tag stays up if nobody cleans it (60)
]]

if CLIENT then return end

util.AddNetworkString("lc_tags")
util.AddNetworkString("lc_art")

LC = LC or {}

local FLAGS = bit.bor(FCVAR_ARCHIVE, FCVAR_REPLICATED)
local cvRefill  = CreateConVar("lc_scavenge_refill", "1800", FLAGS, "Seconds before a searched bin is worth searching again")
local cvFridge  = CreateConVar("lc_fridge_refill", "900", FLAGS, "Seconds before a searched fridge has anything in it again")
local cvGarden  = CreateConVar("lc_garden_minutes", "8", FLAGS, "Minutes for a planted pot to ripen")
local cvCacheMax = CreateConVar("lc_cache_max", "12", FLAGS, "Most meals a Resistance supply crate holds")
local cvTrickle = CreateConVar("lc_cache_trickle", "5", FLAGS, "Minutes per meal a supply crate gains on its own (only with lc_food_scaling 0)")
local cvFoodScale = CreateConVar("lc_food_scaling", "1", FLAGS, "Resistance supply crates are restocked for how many Resistance players are online (0: the old fixed trickle, lc_cache_trickle)")
local cvFoodShare = CreateConVar("lc_food_availability", "0.5", FLAGS, "Share of what the Resistance online eat that their supply crates bring in (0.5: food about half the time; the rest is fishing, hunting, the pots, citizens and the quartermaster)")
local cvFoodEvery = CreateConVar("lc_food_restock_minutes", "20", FLAGS, "Minutes between supplies reaching a Resistance supply crate (give or take a quarter)")
local cvTagLife = CreateConVar("lc_tag_minutes", "60", FLAGS, "Minutes a graffiti tag stays up if nobody cleans it")

local UP = Vector(0, 0, 50)
local function Pick(t) return t[math.random(#t)] end
local function IsResistance(ply) return ply:GetNW2String("lcf_faction", "") == "resistance" end

------------------------------------------------------------------------
-- A few seconds of doing something, keeping still
------------------------------------------------------------------------

local tasks = {} -- [ply] = { untilT, anchor, maxMove, done, cancel, text }

function LC.StartTask(ply, secs, text, opts)
    if tasks[ply] then return false, "You're busy." end
    opts = opts or {}
    local now = CurTime()
    tasks[ply] = { untilT = now + secs, anchor = ply:GetPos(), maxMove = opts.maxMove or 48, done = opts.done, cancel = opts.cancel,
        hp = ply:Health(), cancelText = opts.cancelText }
    ply:SetNW2String("lcu_progress", text)
    ply:SetNW2Float("lcu_pick_start", now)
    ply:SetNW2Float("lcu_pick_until", now + secs)
    return true
end

function LC.Busy(ply) return tasks[ply] ~= nil end

local function EndTask(ply, ok)
    local t = tasks[ply]
    tasks[ply] = nil
    if IsValid(ply) then ply:SetNW2Float("lcu_pick_until", 0) end
    if not t then return end
    if ok then
        if t.done then t.done(ply) end
    else
        if IsValid(ply) and ply:Alive() and t.cancelText then ply:ChatPrint(t.cancelText) end
        if t.cancel then t.cancel(ply) end
    end
end

-- Stop what they're doing (as if they'd walked off).
function LC.CancelTask(ply) if tasks[ply] then EndTask(ply, false) end end

timer.Create("LivingCityTasks", 0.25, 0, function()
    local now = CurTime()
    for ply, t in pairs(tasks) do
        if not IsValid(ply) then
            tasks[ply] = nil
        elseif not ply:Alive() then
            -- died mid-task: cancelled, so anything held for it is settled
            local ok, err = LC.Try(EndTask, ply, false)
            if not ok then LC.Error("task", err) end
        elseif ply:GetPos():DistToSqr(t.anchor) > t.maxMove * t.maxMove or ply:Health() < t.hp then
            EndTask(ply, false)
        elseif now >= t.untilT then
            local ok, err = LC.Try(EndTask, ply, true)
            if not ok then LC.Error("task", err) end
        end
    end
end)

------------------------------------------------------------------------
-- Scavenging
------------------------------------------------------------------------

local searched = {} -- [key] = time it's worth searching again

local LOOT = {
    { nil, 30 }, { "scrap", 18 }, { "can_empty", 9 }, { "bottle_empty", 8 }, { "canned_food", 8 },
    { "cloth", 9 }, { "chemicals", 6 }, { "bread", 4 }, { "seeds", 5 }, { "gun_parts", 2 }, { "keepsake", 2 }, { "spraypaint", 2 },
    { "civvies", 3 }, { "cwu_overalls", 2 }, { "uniform_cp", 0.4 }, { "paper", 5 },
}
local REBEL_LOOT = {
    { nil, 18 }, { "scrap", 18 }, { "canned_food", 16 }, { "seeds", 10 }, { "cloth", 8 }, { "chemicals", 8 },
    { "gun_parts", 5 }, { "bottle_empty", 6 }, { "spraypaint", 6 }, { "can_empty", 6 },
    { "civvies", 4 }, { "rebel_gear", 3 },
}

local function Roll(tbl)
    local total = 0
    for _, e in ipairs(tbl) do total = total + e[2] end
    local r = math.random() * total
    for _, e in ipairs(tbl) do
        r = r - e[2]
        if r <= 0 then return e[1] end
    end
    return nil
end
LC.RollScavenge = function(rebel) return Roll(rebel and REBEL_LOOT or LOOT) end

local function IsFridge(model)
    model = string.lower(model or "")
    return string.find(model, "fridge", 1, true) ~= nil or string.find(model, "refrigerator", 1, true) ~= nil
end
LC.IsFridgeModel = IsFridge

-- Is the aim on a map prop at `pos` (its origin, on the floor): close across
-- the floor, and between its foot and about head height?
local function Aimed(pos, hit, r)
    local dx, dy = hit.x - pos.x, hit.y - pos.y
    return dx * dx + dy * dy < r * r and hit.z > pos.z - 10 and hit.z < pos.z + 96
end
local function Flat2(a, b) local dx, dy = a.x - b.x, a.y - b.y return dx * dx + dy * dy end

-- The bin (or fridge) you're looking at: a prop, the editor's bin point, or one
-- of the map's static ones. Only what you're actually aiming at: not the fridge
-- beside the sink you're looking at. Returns key, pos, and "fridge" or "bin".
function LC.BinAt(ply)
    local tr = ply:GetEyeTrace()
    if not tr or not tr.HitPos or tr.HitPos:DistToSqr(ply:EyePos()) > 110 * 110 then return nil end
    local e = tr.Entity
    if IsValid(e) and not (e.IsWorld and e:IsWorld()) then
        -- a prop: it's a bin or it isn't (never the one next to it)
        if not e.lcQuest and not e.lcDressing and LC.IsBinModel and LC.IsBinModel(e:GetModel()) then
            return "e" .. e:EntIndex(), e:GetPos(), IsFridge(e:GetModel()) and "fridge" or "bin"
        end
        return nil
    end
    local hit = tr.HitPos
    local bp = LC.BinPointAt and LC.BinPointAt(hit, 60) -- the editor's bin points (sv_livingcity_salvage.lua)
    if bp then
        return string.format("p%d:%d:%d", math.floor(bp.pos.x), math.floor(bp.pos.y), math.floor(bp.pos.z)), bp.pos, "bin"
    end
    -- the map's static props: the nearest one under your aim, unless a sink or stove is nearer
    local best, bd
    for _, b in ipairs(LC.StaticBins or {}) do
        if Aimed(b.pos, hit, 48) then
            local d = Flat2(b.pos, hit)
            if not bd or d < bd then best, bd = b, d end
        end
    end
    if not best then return nil end
    for _, f in ipairs(LC.StaticFixtures or {}) do
        if Aimed(f.pos, hit, 48) and Flat2(f.pos, hit) < bd then return nil end
    end
    -- (one key per spot, so a prop the map lists twice is still one fridge)
    local p = best.pos
    return string.format("s%d:%d:%d", math.floor(p.x / 48), math.floor(p.y / 48), math.floor(p.z / 48)), p,
        IsFridge(best.model) and "fridge" or "bin"
end

function LC.Scavenge(ply, key, pos, kind)
    local fridge = kind == "fridge"
    -- a fridge at home is yours: your stash, like the stove (not a rummage through someone else's)
    if fridge and LC.PlayerInOwnBlock and LC.PlayerInOwnBlock(ply) and not LC.PlayerIsCP(ply) then
        if LC.OpenStashAt then LC.OpenStashAt(ply, pos) elseif LC.SendInv then LC.SendInv(ply, true) end
        ply:ChatPrint("[Home] Your fridge: your stash is open (F3) while you stand by it.")
        return true
    end
    if LC.PlayerIsCP(ply) then return false, fridge and "Civil Protection units don't rummage through people's fridges." or "Civil Protection units don't go through bins." end
    if LC.Busy(ply) then return false end
    local now = CurTime()
    if (searched[key] or 0) > now then
        return false, fridge and "Somebody's cleared it out already. Nothing but the smell." or "Somebody's been through this one already. Nothing left."
    end
    if LC.InvSpace(ply) < 1 then return false, "Your pockets are full." end
    return LC.StartTask(ply, 3, fridge and "Going through the fridge..." or "Going through the rubbish...", {
        cancelText = "You leave it.",
        done = function(p)
            searched[key] = CurTime() + (fridge and cvFridge or cvRefill):GetFloat()
            local rebel = LC.InRebelZone and LC.InRebelZone(pos)
            local id = Roll(rebel and REBEL_LOOT or LOOT)
            p:EmitSound("physics/cardboard/cardboard_box_impact_soft" .. math.random(1, 7) .. ".wav", 60)
            if not id then
                p:ChatPrint("Nothing worth having.")
            elseif LC.GiveItem(p, id) then
                p:ChatPrint("Found: " .. LCS.Items[id].name .. ".")
                hook.Run("LivingCityScavenged", p, id)
            end
        end,
    })
end

------------------------------------------------------------------------
-- Fishing
------------------------------------------------------------------------

local function WaterAhead(ply)
    if ply:WaterLevel() >= 1 then return true end
    local eye = ply:EyePos()
    local tr = util.TraceLine({ start = eye, endpos = eye + ply:GetAimVector() * 300, mask = MASK_WATER, filter = ply })
    return tr and tr.Hit and not tr.StartSolid
end
LC.WaterAhead = WaterAhead

-- (7 November, the owner: food scarcity, docs/dev/scarcity-audit.md: a fish 30%, was 58%.)
local CATCH = { { "raw_fish", 30 }, { nil, 58 }, { "can_empty", 6 }, { "scrap", 4 }, { "keepsake", 2 } }

-- A fishing line is good for four to eight casts, fish or no fish, then snaps
-- (the owner, 7 November: two casts for 15 credits was bonkers). The count
-- is the line in use; it's forgotten when you have no line left.
local function LineCast(ply)
    local left = ply.lcLineUses or tonumber(ply:GetPData("lci_line_uses", "")) or 0
    if left <= 0 then left = math.random(4, 8) end
    left = left - 1
    if left <= 0 then
        ply.lcLineUses = nil
        ply:SetPData("lci_line_uses", "")
        LC.TakeItem(ply, "fishing_line", 1)
        ply:ChatPrint("Your fishing line frays and snaps." .. (LC.HasItem(ply, "fishing_line") and " You have another." or ""))
    else
        ply.lcLineUses = left
        ply:SetPData("lci_line_uses", tostring(left))
        if left == 1 then ply:ChatPrint("The line's fraying. One more cast in it, maybe.") end
    end
end
LC.LineCast = LineCast
hook.Add("LivingCityInventoryChanged", "LivingCityLineUses", function(ply)
    if ply.lcLineUses and not LC.HasItem(ply, "fishing_line") then ply.lcLineUses = nil ply:SetPData("lci_line_uses", "") end
end)

local function Fish(ply)
    if not WaterAhead(ply) then return false, "You need water: stand in the canal, or look at it." end
    if LC.InvSpace(ply) < 1 then return false, "Your pockets are full." end
    local secs = math.Rand(25, 45) -- (7 November, scarcity audit: was 10 to 22)
    ply:EmitSound("ambient/water/water_splash" .. math.random(1, 3) .. ".wav", 55)
    return LC.StartTask(ply, secs, "Fishing... keep still", {
        maxMove = 40, cancelText = "You reel in. The fish can wait.",
        done = function(p)
            local id = Roll(CATCH)
            if not id then
                p:ChatPrint("Nothing bites. The canal keeps its secrets.")
            elseif LC.GiveItem(p, id) then
                p:EmitSound("ambient/water/water_splash1.wav", 60)
                p:ChatPrint(id == "raw_fish" and "A bite! A fish, of a kind. Cook it." or ("You reel in... " .. string.lower(LCS.Items[id].name) .. "."))
                hook.Run("LivingCityFished", p, id)
            end
            LineCast(p)
        end,
    })
end

------------------------------------------------------------------------
-- Rebel gardens and supply crates
------------------------------------------------------------------------

LC.RebelProps = LC.RebelProps or {} -- [zone] = { cache = ent, pots = { ents }, bank = ent (the monitors) }

local function Prop(model, pos, kind)
    local e = ents.Create("prop_physics")
    if not IsValid(e) then return nil end
    e:SetModel(model)
    local ground = LC.GroundAt and LC.GroundAt(pos) or pos
    local lift = e.OBBMins and -e:OBBMins().z or 0
    e:SetPos(ground + Vector(0, 0, math.max(0, lift) + 1))
    e:SetAngles(Angle(0, math.random(0, 359), 0))
    e:Spawn()
    local phys = e.GetPhysicsObject and e:GetPhysicsObject()
    if IsValid(phys) then phys:EnableMotion(false) end
    e.lcRebelProp = kind
    e:SetNW2String("lc_label_kind", kind)
    return e
end

local function SetPot(e, state, readyAt)
    e.lcPot = e.lcPot or {}
    e.lcPot.state, e.lcPot.readyAt = state, readyAt or 0
    e:SetNW2String("lc_pot_state", state)
    e:SetNW2Float("lc_pot_ready", readyAt or 0)
end

-- the most a crate holds: lc_cache_max, or twice what a restock fills it to when many Resistance are online
local function HardCap(e)
    if not cvFoodScale:GetBool() then return cvCacheMax:GetInt() end
    return math.max(cvCacheMax:GetInt(), 2 * (e.lcFoodCap or 0))
end
LC.CacheHardCap = HardCap

local function SetStock(e, n)
    -- (a crate already over its cap, from when more were online, keeps what it has)
    e.lcStock = math.Clamp(n, 0, math.max(HardCap(e), e.lcStock or 0))
    e:SetNW2Int("lc_cache_stock", e.lcStock)
end

-- A sweep team at work (sv_livingcity_rebels.lua): a pot's plant torn up, a supply crate emptied.
function LC.SweepPot(pot)
    if not IsValid(pot) or not pot.lcPot or pot.lcPot.state == "empty" then return false end
    SetPot(pot, "empty")
    pot:EmitSound("physics/glass/glass_pottery_break" .. math.random(1, 4) .. ".wav", 70)
    return true
end
function LC.SweepCache(cache)
    if not IsValid(cache) or (cache.lcStock or 0) <= 0 then return false end
    SetStock(cache, 0)
    cache:EmitSound("physics/wood/wood_box_break" .. math.random(1, 2) .. ".wav", 70)
    if LC.RadioNotice then LC.RadioNotice("resistance", "The Combine found our supplies. Everything's gone.") end
    return true
end

-- Pots stand on the camp's tables and dressers, not on the floor (the owner, 14 November: "In
-- rebel zones, please make the pots spawn on top of tables and the dressers"). The furniture is the
-- camp's own dressing (sv_livingcity_war.lua: LC.Dressed, any zone of the territory): a table
-- (furnituretable...) or a dresser (furnituredrawer...), one pot on each.
local function IsPotFurniture(e)
    local m = IsValid(e) and string.lower(e:GetModel() or "") or ""
    return string.find(m, "furnituretable", 1, true) ~= nil or string.find(m, "furnituredrawer", 1, true) ~= nil
end
LC.IsPotFurniture = IsPotFurniture
-- The top of a piece of furniture: the middle of it, at its highest.
local function TopOf(e)
    if e.WorldSpaceAABB then
        local mins, maxs = e:WorldSpaceAABB()
        if mins and maxs then return Vector((mins.x + maxs.x) / 2, (mins.y + maxs.y) / 2, maxs.z) end
    end
    return e:GetPos() + Vector(0, 0, e.OBBMaxs and e:OBBMaxs().z or 30)
end
-- A table or dresser of z's territory with no pot on it yet, or nil.
function LC.PotSeat(z, pots)
    local taken = {}
    for _, p in ipairs(pots or {}) do if IsValid(p) and IsValid(p.lcSeat) then taken[p.lcSeat] = true end end
    local parts = LC.RebelPartsOf and LC.RebelPartsOf(z) or { z }
    for _, part in ipairs(parts) do
        local d = LC.Dressed and LC.Dressed[part]
        for _, e in ipairs(d and d.ents or {}) do
            if IsPotFurniture(e) and not taken[e] then return e end
        end
    end
    return nil
end
-- Stand a pot on it. (It remembers which, and where that was: if the furniture goes or is moved,
-- the pot is seated again or set down on the floor, never left in the air.)
function LC.SeatPot(pot, furn)
    if not (IsValid(pot) and IsValid(furn)) then return false end
    local lift = pot.OBBMins and -pot:OBBMins().z or 0
    pot:SetPos(TopOf(furn) + Vector(0, 0, math.max(0, lift) + 0.5))
    pot.lcSeat, pot.lcSeatAt = furn, furn:GetPos()
    return true
end
-- Every pot of a camp: one whose furniture has gone or moved comes down to the floor; one on the
-- floor that nobody set there by hand goes up on a free table or dresser, when no one is looking.
function LC.SeatPots(z, r)
    for _, pot in ipairs(r.pots or {}) do
        if IsValid(pot) then
            if pot.lcSeat and (not IsValid(pot.lcSeat) or pot.lcSeat:GetPos():DistToSqr(pot.lcSeatAt or pot.lcSeat:GetPos()) > 16 * 16) then
                local furn = pot.lcSeat
                pot.lcSeat, pot.lcSeatAt = nil, nil
                if not (IsValid(furn) and LC.SeatPot(pot, furn)) then
                    local ground = LC.GroundAt and LC.GroundAt(pot:GetPos()) or pot:GetPos()
                    pot:SetPos(ground + Vector(0, 0, math.max(0, pot.OBBMins and -pot:OBBMins().z or 0) + 1))
                end
            end
            -- (a pot a player carried and set down stays where they put it: sv_livingcity_campmove.lua)
            if not pot.lcSeat and not pot.lcPlacedByHand and not (LC.IsSeen and LC.IsSeen(pot:GetPos() + Vector(0, 0, 30))) then
                local furn = LC.PotSeat(z, r.pots)
                if furn and not (LC.IsSeen and LC.IsSeen(TopOf(furn) + Vector(0, 0, 10))) then LC.SeatPot(pot, furn) end
            end
        end
    end
end

local function EnsureRebelProps()
    if not LC.Running then return end
    local live = {}
    for _, z in ipairs(LC.ZonesOfKind and LC.ZonesOfKind("rebel") or {}) do
        if not z.grown and (not LC.RebelIsLeader or LC.RebelIsLeader(z)) then -- (one crate for a whole territory)
            live[z] = true
            local r = LC.RebelProps[z] or { pots = {} }
            LC.RebelProps[z] = r
            for i = #r.pots, 1, -1 do if not IsValid(r.pots[i]) then table.remove(r.pots, i) end end
            local need = (IsValid(r.cache) and 0 or 1) + math.max(0, 2 - #r.pots)
            if need > 0 then
                -- where the players last set them down (sv_livingcity_campmove.lua)
                for _, it in ipairs(LC.CampSaved and LC.CampSaved(z) or {}) do
                    local p = Vector(it.x, it.y, it.z)
                    if it.prop == "cache" and not IsValid(r.cache) then
                        r.cache = Prop("models/items/item_item_crate.mdl", p, "cache")
                        if IsValid(r.cache) then SetStock(r.cache, r.stock or 4) r.cache:SetAngles(Angle(0, it.yaw or 0, 0)) end
                    elseif it.prop == "pot" and #r.pots < 2 then
                        local pot = Prop("models/props_junk/terracotta01.mdl", p, "pot")
                        if IsValid(pot) then SetPot(pot, "empty") pot.lcPlacedByHand = it.hand or nil r.pots[#r.pots + 1] = pot end
                    end
                end
                need = (IsValid(r.cache) and 0 or 1) + math.max(0, 2 - #r.pots)
            end
            -- (a new pot goes straight onto a table or dresser of the camp, when there is one free)
            while #r.pots < 2 do
                local furn = LC.PotSeat(z, r.pots)
                if not furn or (LC.IsSeen and LC.IsSeen(TopOf(furn) + Vector(0, 0, 10))) then break end
                local pot = Prop("models/props_junk/terracotta01.mdl", furn:GetPos(), "pot")
                if not IsValid(pot) then break end
                SetPot(pot, "empty")
                LC.SeatPot(pot, furn)
                r.pots[#r.pots + 1] = pot
            end
            need = (IsValid(r.cache) and 0 or 1) + math.max(0, 2 - #r.pots)
            if need > 0 then
                -- on the zone's own floor (a rooftop camp keeps its crate on the roof: sv_livingcity_war.lua)
                local spots = LC.ZoneFloorSpots and LC.ZoneFloorSpots(z, need * 2)
                    or (LC.QB and LC.QB.HideSpots and LC.QB.HideSpots(z.pos, need * 2, z.r * 0.7, true)) or {}
                for _, p in ipairs(spots) do
                    if LCZ.Within(z, p, 0.8) and not LC.IsSeen(p + Vector(0, 0, 30))
                        and (not LC.DressingClear or LC.DressingClear(p, 35)) then -- not inside the dressing, or each other
                        if not IsValid(r.cache) then
                            r.cache = Prop("models/items/item_item_crate.mdl", p, "cache")
                            if IsValid(r.cache) then SetStock(r.cache, r.stock or 4) end
                        elseif #r.pots < 2 then
                            local pot = Prop("models/props_junk/terracotta01.mdl", p, "pot")
                            if IsValid(pot) then SetPot(pot, "empty") r.pots[#r.pots + 1] = pot end
                        end
                    end
                end
            end
            if IsValid(r.cache) then r.stock = r.cache.lcStock end
            LC.SeatPots(z, r)
            -- the headquarters' security monitors (the owner, 19 November: "a good setting for the Resistance
            -- Leader"): where the players last left them, else by the notice board (sv_livingcity_sceneprops.lua)
            -- (with one headquarters at a time, sv_livingcity_base.lua, the monitors are part of its office: not in every camp)
            if LC.BaseOn and LC.BaseOn() then
                if IsValid(r.bank) then r.bank:Remove() end
                r.bank = nil
            elseif not IsValid(r.bank) and LC.SecurityBankFor and CurTime() >= (r.bankNext or 0) then
                r.bankNext = CurTime() + 30
                r.bank = LC.SecurityBankFor(z, LC.CampSaved and LC.CampSaved(z))
                if IsValid(r.bank) then r.bank.lcCampZone = z end -- (carried, it's saved with this camp's things)
            end
        end
    end
    for z, r in pairs(LC.RebelProps) do
        if not live[z] then
            if IsValid(r.cache) then r.cache:Remove() end
            for _, p in ipairs(r.pots) do if IsValid(p) then p:Remove() end end
            if IsValid(r.bank) then r.bank:Remove() end
            LC.RebelProps[z] = nil
        end
    end
end
LC.EnsureRebelProps = EnsureRebelProps

function LC.CacheNear(pos, r)
    for _, rp in pairs(LC.RebelProps) do
        if IsValid(rp.cache) and rp.cache:GetPos():DistToSqr(pos) < (r or 200) ^ 2 then return rp.cache end
    end
    return nil
end

function LC.AddToCache(cache, n)
    if not IsValid(cache) then return 0 end
    local before = cache.lcStock or 0
    SetStock(cache, before + n)
    return cache.lcStock - before
end

------------------------------------------------------------------------
-- Feeding the Resistance, sized to how many there are (the owner, 7 November:
-- playing solo the crate was an endless feast, with 32 or 64 on the server it
-- would be a famine). Every lc_food_restock_minutes (20, give or take a
-- quarter) a crate gets what its share of the Resistance online would eat in
-- that time, times lc_food_availability (0.5), give or take half. So it's
-- empty about half the time whether two are fighting or forty, and the rest
-- comes from fishing, headcrabs and birds, the pots, citizens and the
-- quartermaster. A restock tops a crate up to one period's full need at most
-- (so food doesn't pile up while nobody eats it); what players and rebels bring
-- in can go past that. NPC rebels don't eat from it: they bring food in from
-- their scavenging runs (sv_livingcity_rebellife.lua).
------------------------------------------------------------------------

local MEAL = 35 -- the hunger a tin gives

-- Meals one fighter eats in this many minutes.
function LC.FoodNeedPerHead(minutes)
    local cv = GetConVar("lc_hunger_minutes")
    local full = math.max(1, cv and cv:GetFloat() or 60)
    return (minutes or 1) * 100 / (full * MEAL)
end

function LC.ResistanceHeadcount()
    local n = 0
    for _, p in ipairs(player.GetAll()) do if IsResistance(p) then n = n + 1 end end
    return n
end

local function Every() return math.max(1, cvFoodEvery:GetFloat()) end

-- What a restock fills a crate to, at most, for this many fighters: one period's full need.
function LC.FoodRestockCap(heads)
    return math.max(2, math.ceil(LC.FoodNeedPerHead(Every()) * math.max(0, heads or 0)))
end

-- Meals one restock brings a camp feeding this many fighters (random: the average is
-- lc_food_availability of what they'd eat in that time).
function LC.FoodRestockSize(heads, minutes)
    if (heads or 0) <= 0 then return 0 end
    local want = LC.FoodNeedPerHead(minutes or Every()) * heads * math.Clamp(cvFoodShare:GetFloat(), 0, 1)
    want = want * (0.5 + math.random())
    return math.floor(want + math.random())
end

local function RebelCrates()
    local out = {}
    for _, r in pairs(LC.RebelProps) do if IsValid(r.cache) then out[#out + 1] = r.cache end end
    return out
end

local function SetCap(c, share)
    c.lcFoodCap = LC.FoodRestockCap(share)
    c:SetNW2Int("lc_cache_cap", c.lcFoodCap)
end

local function NextRestock(c, now)
    c.lcFoodNext = now + Every() * 60 * (0.75 + 0.5 * math.random())
    c:SetNW2Float("lc_cache_next", c.lcFoodNext)
end

-- One delivery to these crates (default: every camp's), for `heads` Resistance (default:
-- those online) shared among `camps` camps (default: every camp). Returns the meals added.
function LC.FoodRestock(heads, crates, camps)
    local all = RebelCrates()
    crates = crates or all
    if #crates == 0 then return 0 end
    heads = heads or LC.ResistanceHeadcount()
    local share = heads / math.max(1, camps or #all)
    local now, added = CurTime(), 0
    for _, c in ipairs(crates) do
        if IsValid(c) then
            SetCap(c, share)
            local before = c.lcStock or 0
            local n = math.min(LC.FoodRestockSize(share), math.max(0, c.lcFoodCap - before))
            if n > 0 then SetStock(c, before + n) added = added + (c.lcStock - before) end
            NextRestock(c, now)
        end
    end
    return added
end

-- What the crate says when it's empty: where else to find food.
function LC.CacheEmptyText(cache)
    local t = "The crate's empty: supplies come in slower than the Resistance eat. Fish the canal, hunt headcrabs or birds "
        .. "(cook them first), pick the vegetable pots, ask citizens to bring food (anyone can donate it here), or trade with the quartermaster."
    local due = IsValid(cache) and cvFoodScale:GetBool() and cache.lcFoodNext and (cache.lcFoodNext - CurTime()) or nil
    if due and due > 0 then
        local m = math.max(1, math.ceil(due / 60))
        t = t .. string.format(" More supplies due in about %d minute%s.", m, m == 1 and "" or "s")
    end
    return t
end

local function UseCache(ply, cache)
    if LC.PlayerIsCP(ply) then
        local n = cache.lcStock or 0
        SetStock(cache, 0)
        if n > 0 then
            if LC.AddXP then LC.AddXP(ply, 10, "confiscated Resistance supplies") end
            ply:ChatPrint(string.format("[Civil Protection] Confiscated: %d meals' worth of hoarded supplies.", n))
            if LC.RadioNotice then LC.RadioNotice("resistance", "The Combine found our supplies. Everything's gone.") end
            hook.Run("LivingCityCacheRaided", ply, cache, n)
        else
            ply:ChatPrint("[Civil Protection] Empty. They've eaten it already.")
        end
        return
    end
    if not IsResistance(ply) then
        ply:ChatPrint("The crate is nailed shut. Whoever it belongs to isn't here.")
        return
    end
    local now = CurTime()
    if (ply.lcCacheNext or 0) > now then
        ply:ChatPrint(string.format("[Resistance] Everyone eats. Come back in %d minute%s.", math.ceil((ply.lcCacheNext - now) / 60), math.ceil((ply.lcCacheNext - now) / 60) == 1 and "" or "s"))
        return
    end
    if (cache.lcStock or 0) <= 0 then
        local t = LC.CacheEmptyText(cache)
        ply:ChatPrint("[Resistance] " .. t)
        if LC.Notice then LC.Notice(ply, "info", "Resistance supplies", t) end
        return
    end
    if not LC.GiveItem(ply, "canned_food") then ply:ChatPrint("Your pockets are full.") return end
    SetStock(cache, cache.lcStock - 1)
    ply.lcCacheNext = now + 900 -- (7 November, the owner: food scarcity, one tin per 15 minutes; was 240 s)
    ply:ChatPrint(string.format("[Resistance] A tin from the stores. %d left.", cache.lcStock))
end

local function UsePot(ply, pot)
    local s = pot.lcPot or {}
    local now = CurTime()
    if LC.PlayerIsCP(ply) then
        if s.state ~= "empty" then
            SetPot(pot, "empty")
            if LC.AddXP then LC.AddXP(ply, 3, "uprooted an illegal garden") end
            ply:ChatPrint("[Civil Protection] Unlicensed agriculture. You pull it up by the roots.")
        else
            ply:ChatPrint("An empty pot.")
        end
        return
    end
    if s.state == "empty" then
        if not LC.HasItem(ply, "seeds") then
            ply:ChatPrint("An empty pot. Plant a seed packet in it (the black market, or rubbish bins, if you're lucky).")
            return
        end
        LC.TakeItem(ply, "seeds")
        SetPot(pot, "growing", now + cvGarden:GetFloat() * 60)
        pot.lcPot.planter = ply
        ply:ChatPrint(string.format("You plant the seeds. Back in %d minutes.", math.ceil(cvGarden:GetFloat())))
        hook.Run("LivingCityPlanted", ply, pot)
    elseif s.state == "growing" then
        if now >= s.readyAt then
            SetPot(pot, "ripe")
            return UsePot(ply, pot)
        end
        ply:ChatPrint(string.format("Green shoots. Ripe in %d:%02d.", math.floor((s.readyAt - now) / 60), math.floor((s.readyAt - now) % 60)))
    elseif s.state == "ripe" then
        if LC.InvSpace(ply) < 1 then ply:ChatPrint("Your pockets are full.") return end
        local n = math.min(3, LC.InvSpace(ply, "vegetables"))
        LC.GiveItem(ply, "vegetables", n)
        local planter = s.planter
        SetPot(pot, "empty")
        ply:ChatPrint(string.format("You pick %d lot%s of vegetables.%s", n, n == 1 and "" or "s",
            (IsValid(planter) and planter ~= ply) and " Not your pot. Somebody will be annoyed." or ""))
        if IsValid(planter) and planter ~= ply then planter:ChatPrint("Someone's harvested your pot in rebel territory.") end
        hook.Run("LivingCityHarvested", ply, pot, n)
    end
end

-- pots ripen, crates refill
local nextTrickle = 0
timer.Create("LivingCityRebelSupplies", 5, 0, function()
    local ok, err = LC.Try(function()
        EnsureRebelProps()
        local now = CurTime()
        for _, r in pairs(LC.RebelProps) do
            for _, pot in ipairs(r.pots) do
                if IsValid(pot) and pot.lcPot and pot.lcPot.state == "growing" and now >= pot.lcPot.readyAt then SetPot(pot, "ripe") end
            end
        end
        if cvFoodScale:GetBool() then
            -- each crate's next delivery (LC.FoodRestock), for the Resistance online, shared among the camps
            local all, due = RebelCrates(), {}
            for _, c in ipairs(all) do
                if not c.lcFoodNext then
                    SetCap(c, LC.ResistanceHeadcount() / #all)
                    NextRestock(c, now)
                elseif now >= c.lcFoodNext then
                    due[#due + 1] = c
                end
            end
            if #due > 0 then LC.FoodRestock(nil, due, #all) end
            nextTrickle = 0
        elseif now >= nextTrickle then
            if nextTrickle > 0 then
                for _, r in pairs(LC.RebelProps) do if IsValid(r.cache) then SetStock(r.cache, (r.cache.lcStock or 0) + 1) end end
            end
            nextTrickle = now + math.max(0.5, cvTrickle:GetFloat()) * 60
        end
    end)
    if not ok then LC.Error("rebel supplies", err) end
end)

hook.Add("LivingCityStopped", "LivingCityRebelSupplies", function()
    for _, r in pairs(LC.RebelProps) do
        if IsValid(r.cache) then r.cache:Remove() end
        for _, p in ipairs(r.pots) do if IsValid(p) then p:Remove() end end
        if IsValid(r.bank) then r.bank:Remove() end
    end
    LC.RebelProps = {}
end)

local FOOD = {}
for id, it in pairs(LCS and LCS.Items or {}) do if it.hunger and it.hunger >= 25 then FOOD[id] = true end end

function LC.Donate(ply)
    local cache = LC.CacheNear(ply:GetPos(), 200)
    if not cache then return false, "Stand by a Resistance supply crate to donate food." end
    if LC.PlayerIsCP(ply) then return false, "That's not how confiscation works." end
    local given = 0
    for id in pairs(FOOD) do
        while LC.HasItem(ply, id) and (cache.lcStock or 0) < HardCap(cache) do
            LC.TakeItem(ply, id)
            LC.AddToCache(cache, 1)
            given = given + 1
        end
    end
    if given == 0 then
        return false, (cache.lcStock or 0) >= HardCap(cache) and "The crate's full. Eat something." or "You've no proper food to give (rations, tins, bread, vegetables, cooked fish, birds or headcrabs)."
    end
    if IsResistance(ply) and LC.AddXP then LC.AddXP(ply, 2 * given, "fed the Resistance") end
    if LC.AddTrait then LC.AddTrait(ply, "sympathy", 1) end
    ply:ChatPrint(string.format("[Resistance] You add %d meal%s to the stores. %d in the crate.", given, given == 1 and "" or "s", cache.lcStock))
    return true
end

------------------------------------------------------------------------
-- Graffiti
------------------------------------------------------------------------

LC.Tags = LC.Tags or {}
local MAX_TAGS = 60

local function SendTags(target)
    local list = {}
    for _, t in ipairs(LC.Tags) do
        list[#list + 1] = { x = t.pos.x, y = t.pos.y, z = t.pos.z, nx = t.normal.x, ny = t.normal.y, nz = t.normal.z,
            k = t.kind ~= "lambda" and t.kind or nil } -- (which mark it is; none means the lambda)
    end
    -- (and the layout's own way marks, which never fade and aren't scrubbed: sv_livingcity_waymarks.lua)
    for _, t in ipairs(LC.WayMarks and LC.WayMarks() or {}) do
        list[#list + 1] = { x = t.pos.x, y = t.pos.y, z = t.pos.z, nx = t.normal.x, ny = t.normal.y, nz = t.normal.z, k = t.kind }
    end
    LC.SendCompressed("lc_tags", { tags = list }, IsValid(target) and { target } or player.GetAll())
end
LC.SendTags = SendTags

-- Rain washes marks (blood, scorch marks, bullet holes) off open ground, in each player's game
-- (cl_livingcity_war.lua); never graffiti, which rain doesn't take off a wall. 0 turns it off.
CreateConVar("lc_rain_wash", "1", bit.bor(FCVAR_ARCHIVE, FCVAR_REPLICATED), "Rain washes blood and other marks off open ground (1), or doesn't (0). Graffiti stays either way")

local function WallAhead(ply)
    local eye = ply:EyePos()
    local tr = util.TraceLine({ start = eye, endpos = eye + ply:GetAimVector() * 110, mask = MASK_SOLID, filter = ply })
    if not tr or not tr.Hit or not tr.HitNormal or math.abs(tr.HitNormal.z) > 0.4 then return nil end
    if IsValid(tr.Entity) and (tr.Entity:IsPlayer() or tr.Entity:IsNPC()) then return nil end
    return tr.HitPos, Vector(tr.HitNormal.x, tr.HitNormal.y, tr.HitNormal.z)
end

local function TagNear(pos, r)
    for i, t in ipairs(LC.Tags) do
        if t.pos:DistToSqr(pos) < r * r then return t, i end
    end
    return nil
end
LC.TagNear = TagNear

-- What a spray can can put on a wall (the owner, 13 November: "the player chooses which tag from the
-- spray can's menu"). The lambda is the game's own decal; the others are the owner's pictures in
-- materials/livingcity/graffiti/<id>.png, painted as decals too (cl_livingcity_war.lua). A mark whose
-- picture isn't on the server isn't offered; with none of them there, the can sprays the lambda
-- without asking, as it always did.
LC.TagKinds = {
    { id = "lambda", label = "The lambda", doing = "Spraying the lambda" },
    { id = "tally", label = "The tally, with one too many", doing = "Spraying the tally", art = "graffiti/tally.png" },
    { id = "norecord", label = "NO RECORD", doing = "Stencilling NO RECORD", art = "graffiti/norecord.png" },
    -- (the owner's pictures, 4 December)
    { id = "eye", label = "The closed eye", doing = "Spraying the closed eye", art = "graffiti/eye.png" },
    { id = "shield", label = "The broken shield", doing = "Spraying the broken shield", art = "graffiti/shield.png" },
    { id = "lambdatally", label = "The lambda of tallies", doing = "Spraying the lambda of tallies", art = "graffiti/lambdatally.png" },
    -- (drawn by code, 4 December, at the owner's asking: _dev/posters/marks.js)
    { id = "resident", label = "RESIDENT 0431 HAS A NAME", doing = "Spraying HAS A NAME", art = "graffiti/resident.png" },
    { id = "counted", label = "THEY COUNTED WRONG", doing = "Painting THEY COUNTED WRONG", art = "graffiti/counted.png" },
    { id = "window", label = "The lit window", doing = "Stencilling the lit window", art = "graffiti/window.png" },
    { id = "who", label = "WHO IS 0398?", doing = "Writing WHO IS 0398?", art = "graffiti/who.png" },
    { id = "ration", label = "The ration line", doing = "Stencilling the ration line", art = "graffiti/ration.png" },
}
-- Is one of the gamemode's pictures on the server (materials/livingcity/<rel>)?
function LC.HasArt(rel)
    return file and file.Exists and file.Exists("materials/livingcity/" .. rel, "GAME") or false
end

-- The marks' pictures reach every player, whatever the downloads do (the owner, 14 November: the
-- editor's Resistance marks "all just spray a lambda ... never the proper graffiti texture we
-- implemented"). A player's game painted the lambda whenever it had not the picture, and it had it
-- only if the picture was loose in the server's garrysmod/materials/ AND the FastDL had been
-- synced since. So the gamemode now carries a copy of each mark (gamemodes/livingcity/content/
-- graffiti/, 190 KB in all), and a game that lacks one asks for it (lc_art) and keeps it in its
-- data folder. The owner's own loose picture, where there is one, is the one sent.
LC.ArtCarried = "gamemodes/livingcity/content/"
LC.MarkArt = { tally = "graffiti/tally.png", norecord = "graffiti/norecord.png", arrow_left = "graffiti/arrow_left.png",
    arrow_right = "graffiti/arrow_right.png", arrow_up = "graffiti/arrow_up.png", arrow_down = "graffiti/arrow_down.png",
    freedom = "graffiti/freedom.png", eye = "graffiti/eye.png", shield = "graffiti/shield.png", lambdatally = "graffiti/lambdatally.png",
    resident = "graffiti/resident.png", counted = "graffiti/counted.png", window = "graffiti/window.png",
    who = "graffiti/who.png", ration = "graffiti/ration.png" }
-- Where that picture is on this server (the owner's loose one first, else the gamemode's copy), or nil.
function LC.ArtFile(rel)
    if not (rel and file and file.Exists) then return nil end
    if file.Exists("materials/livingcity/" .. rel, "GAME") then return "materials/livingcity/" .. rel end
    if file.Exists(LC.ArtCarried .. rel, "GAME") then return LC.ArtCarried .. rel end
    return nil
end
-- Which pictures these are, as one word: a game that kept older ones asks again (lc_art_ver).
function LC.ArtVersion()
    local parts = {}
    for kind, rel in SortedPairs(LC.MarkArt) do
        local path = LC.ArtFile(rel)
        local size = 0
        if path then size = file.Size and file.Size(path, "GAME") or #(file.Read(path, "GAME") or "") end
        parts[#parts + 1] = kind .. ":" .. tostring(size)
    end
    return util.CRC and util.CRC(table.concat(parts, ",")) or tostring(#parts)
end
-- For the debug report: how many of the marks' pictures the server has, and from where.
function LC.ArtReport()
    local loose, carried, none = 0, 0, {}
    for kind, rel in SortedPairs(LC.MarkArt) do
        local path = LC.ArtFile(rel)
        if not path then none[#none + 1] = kind
        elseif string.sub(path, 1, 10) == "materials/" then loose = loose + 1 else carried = carried + 1 end
    end
    return string.format("mark pictures (spray can, way marks): %d loose in materials/livingcity/graffiti/, %d from the gamemode's own copies%s (sent to a player whose game lacks one)",
        loose, carried, #none > 0 and (", MISSING: " .. table.concat(none, ", ")) or "")
end
-- Send one to a player, in pieces (a net message holds 64 KB). True if it is on its way.
LC.ArtChunk = 30000
function LC.SendArt(ply, kind)
    local rel = LC.MarkArt[kind or ""]
    local path = rel and LC.ArtFile(rel)
    if not path or not IsValid(ply) then return false end
    ply.lcArtSent = ply.lcArtSent or {}
    if (ply.lcArtSent[kind] or -100) > CurTime() - 20 then return false end -- (asked a moment ago: one copy is enough)
    local bytes = file.Read(path, "GAME")
    if not bytes or #bytes == 0 then return false end
    ply.lcArtSent[kind] = CurTime()
    local n = math.ceil(#bytes / LC.ArtChunk)
    for i = 1, n do
        local piece = string.sub(bytes, (i - 1) * LC.ArtChunk + 1, i * LC.ArtChunk)
        timer.Simple((i - 1) * 0.3, function()
            if not IsValid(ply) then return end
            net.Start("lc_art")
            net.WriteString(kind)
            net.WriteUInt(i, 8)
            net.WriteUInt(n, 8)
            net.WriteUInt(#piece, 16)
            net.WriteData(piece, #piece)
            net.Send(ply)
        end)
    end
    return true
end
net.Receive("lc_art", function(_, ply) LC.SendArt(ply, net.ReadString()) end)
hook.Add("Initialize", "LivingCityMarkArt", function() if SetGlobal2String then SetGlobal2String("lc_art_ver", LC.ArtVersion()) end end)

function LC.TagKindsOffered()
    local out = {}
    for _, k in ipairs(LC.TagKinds) do
        if not k.art or LC.ArtFile(k.art) then out[#out + 1] = k end
    end
    return out
end

local function Spray(ply, kind)
    local pos, normal = WallAhead(ply)
    if not pos then return false, "Look at a wall, up close." end
    -- a poster on this wall: paint over it instead (entities/lc_civposter.lua, LC.DefacePoster)
    local poster = LC.PosterAt and LC.PosterAt(pos, 55)
    if poster then
        if poster:GetNW2Bool("lc_defaced", false) then return false, "Someone has seen to this one already." end
        if string.sub(poster:GetNW2String("lc_notice", ""), 1, 6) == "rebel_" then return false, "That one is ours." end
        return LC.StartTask(ply, 2.5, "Painting over the poster... keep looking at it", {
            maxMove = 30, cancelText = "You stop, half done, and the paint runs.",
            done = function(p)
                if not IsValid(poster) or not LC.HasItem(p, "spraypaint") then return end
                if not LC.DefacePoster(p, poster) then return end
                LC.TakeItem(p, "spraypaint")
                p:EmitSound("ambient/water/water_spray3.wav", 60)
                if LC.SeenBySecurity and LC.SeenBySecurity(p, 900) then
                    LC.ReportCrime(p, "Vandalism", 90)
                    p:ChatPrint("[Civil Protection] A Civil Protection unit saw that.")
                elseif IsResistance(p) and LC.AddXP then
                    LC.AddXP(p, 3, "graffiti")
                end
            end,
        })
    end
    if TagNear(pos, 60) then return false, "There's already one here." end
    local offered = LC.TagKindsOffered()
    if not kind and #offered > 1 and LC.OpenDialog then
        local options = {}
        for _, k in ipairs(offered) do options[#options + 1] = { k.id, k.label } end
        options[#options + 1] = { "no", "Never mind" }
        LC.OpenDialog(ply, "spraytag", nil, { title = "Spray can", sub = "One can, one mark", text = "What goes on the wall?", options = options })
        return true
    end
    local what = offered[1]
    for _, k in ipairs(offered) do if k.id == kind then what = k end end
    return LC.StartTask(ply, 2.5, what.doing .. "... keep looking at the wall", {
        maxMove = 30, cancelText = "You stop, half done, and the paint runs.",
        done = function(p)
            if not LC.TakeItem(p, "spraypaint") then return end
            p:EmitSound("ambient/water/water_spray3.wav", 60)
            local t = { pos = pos + normal * 0.5, normal = normal, owner = p, at = CurTime(), kind = what.id }
            table.insert(LC.Tags, t)
            while #LC.Tags > MAX_TAGS do table.remove(LC.Tags, 1) end
            SendTags()
            if LC.SeenBySecurity and LC.SeenBySecurity(p, 900) then
                LC.ReportCrime(p, "Vandalism", 90)
                p:ChatPrint("[Civil Protection] A Civil Protection unit saw that.")
            elseif IsResistance(p) and LC.AddXP then
                LC.AddXP(p, 3, "graffiti")
            end
            -- near rebel ground it rallies people: it spreads sooner (grown ground: near any of its cells)
            for _, z in ipairs(LC.ZonesOfKind and LC.ZonesOfKind("rebel") or {}) do
                if LCZ.Near(z, pos, 1500) then
                    local seed = z.grown and z.seed or z
                    local s = LC.TerritoryState and LC.TerritoryState[seed]
                    if s then s.nextGrow = math.max(CurTime() + 30, s.nextGrow - 120) end
                    break
                end
            end
            hook.Run("LivingCityTagged", p, t)
        end,
    })
end

LC.SprayTag = Spray
LC.DialogHandlers = LC.DialogHandlers or {}
LC.DialogHandlers.spraytag = function(ply, _, id)
    ply.lcDialog = nil
    if LC.CloseDialog then LC.CloseDialog(ply) end
    if id == "no" then return end
    if not LC.HasItem(ply, "spraypaint") then return end
    local ok, why = Spray(ply, id)
    if not ok and why then LC.Notice(ply, "warn", "Spray can", why, 4) end
    return ok
end

-- A Resistance paste-up from your pockets, onto a bare wall (the owner, 10 November). One of their four,
-- not the same as the last one you put up. Anyone holding one can paste it: sympathisers too.
local function Paste(ply)
    local pos, normal = WallAhead(ply)
    if not pos then return false, "Look at a wall, up close." end
    if LC.PosterAt and LC.PosterAt(pos, 60) then return false, "There's a poster here already. A spray can would deal with it." end
    return LC.StartTask(ply, 2.5, "Pasting it up... keep looking at the wall", {
        maxMove = 30, cancelText = "You stop, and the paper curls off the wall.",
        done = function(p)
            if not LC.HangPoster or not LC.HasItem(p, "pasteup") then return end
            local kinds = { "rebel_watch", "rebel_leash", "rebel_water", "rebel_home" }
            local kind = kinds[math.random(#kinds)]
            if kind == p.lcLastPaste then kind = kinds[(table.KeyFromValue(kinds, kind) % #kinds) + 1] end
            local e, why = LC.HangPoster(p, kind, pos, normal, true)
            if not e then p:ChatPrint(why or "It won't stick.") return end
            p.lcLastPaste = kind
            LC.TakeItem(p, "pasteup")
            p:EmitSound("physics/cardboard/cardboard_box_impact_soft2.wav", 60, 110)
            if LC.SeenBySecurity and LC.SeenBySecurity(p, 900) then
                LC.ReportCrime(p, "Vandalism", 90)
                p:ChatPrint("[Civil Protection] A Civil Protection unit saw that.")
            elseif IsResistance(p) and LC.AddXP then
                LC.AddXP(p, 3, "graffiti")
            end
        end,
    })
end
LC.PasteUp = Paste

function LC.CleanTag(ply, tag)
    if IsResistance(ply) then return false, "Paint over our own? No." end
    return LC.StartTask(ply, 3, "Scrubbing it off...", {
        maxMove = 40, cancelText = "You leave it half scrubbed.",
        done = function(p)
            -- (one of the layout's way marks: off the wall until it's painted again)
            local mark = tag.permanent and LC.ScrubWayMark and LC.ScrubWayMark(tag.point)
            for i, t in ipairs(mark and { tag } or LC.Tags) do
                if t == tag then
                    if not mark then
                        table.remove(LC.Tags, i)
                        SendTags()
                    end
                    p:EmitSound("ambient/water/water_spray1.wav", 55)
                    if LC.PlayerIsCP(p) then
                        if LC.AddXP then LC.AddXP(p, 4, "cleaned up anticitizen graffiti") end
                        p:ChatPrint("[Civil Protection] Gone. As if it never was.")
                    else
                        if LC.AddStanding then LC.AddStanding(p, 3) end
                        if LC.AddTrait then LC.AddTrait(p, "loyalty", 1) end
                        p:ChatPrint("You scrub it off. Someone from the Union nods at you. +3 standing.")
                    end
                    hook.Run("LivingCityTagCleaned", p, t)
                    return
                end
            end
        end,
    })
end

timer.Create("LivingCityTags", 30, 0, function()
    local life = cvTagLife:GetFloat() * 60
    local changed = false
    for i = #LC.Tags, 1, -1 do
        if CurTime() - LC.Tags[i].at > life then table.remove(LC.Tags, i) changed = true end
    end
    if changed then SendTags() end
end)

hook.Add("PlayerInitialSpawn", "LivingCityTags", function(ply)
    timer.Simple(4, function() if IsValid(ply) and (#LC.Tags > 0 or (LC.WayMarks and #LC.WayMarks() > 0)) then SendTags(ply) end end)
end)

------------------------------------------------------------------------
-- Using things from your pockets, and pressing E on things
------------------------------------------------------------------------

function LC.ItemUse(ply, id)
    local it = LCS.Items[id]
    if not it or not it.use then return false end
    if LC.ItemUseHandlers and LC.ItemUseHandlers[it.use] then return LC.ItemUseHandlers[it.use](ply, id) end -- (new kinds of use register here: fine clothes, decor, a pet bird...)
    if it.use == "fish" then return Fish(ply) end
    if it.use == "vice" and LC.ViceUse then return LC.ViceUse(ply, id) end -- cigarettes, alcohol, stimulants (sv_livingcity_vices.lua)
    if it.use == "foilhat" and LC.FoilHatUse then return LC.FoilHatUse(ply, id) end -- sv_livingcity_bedtime.lua
    if it.use == "spray" then return Spray(ply) end
    if it.use == "pasteup" then return Paste(ply) end
    if it.use == "write" and LC.OpenWriter then return LC.OpenWriter(ply) end -- sv_livingcity_writing.lua
    if it.use == "papers" and LC.ShowPapers then return LC.ShowPapers(ply) end -- sv_livingcity_intake.lua
    if it.use == "pamphlet" and LC.ReadPamphlet then return LC.ReadPamphlet(ply) end -- sv_livingcity_pamphlet.lua
    if it.use == "rebelpamphlet" and LC.ReadRebelPamphlet then return LC.ReadRebelPamphlet(ply) end -- sv_livingcity_rebelpamphlet.lua
    if it.use == "listen" and LC.RadioListen then return LC.RadioListen(ply, id) end -- sv_livingcity_moregames.lua
    if it.use == "read" and LC.ReadItem then return LC.ReadItem(ply, id) end -- sv_livingcity_moregames.lua (a Freq 7 sheet)
    if it.use == "plant" then
        local tr = ply:GetEyeTrace()
        local pot = tr and tr.Entity
        -- the walled garden's soil, aimed at or within reach (sv_livingcity_garden.lua)
        local plot = (IsValid(pot) and pot.lcPlot) and pot or (LC.Garden and LC.Garden.Near and LC.Garden.Near(ply))
        if IsValid(plot) and plot.lcPlot.state == "empty" and not (IsValid(pot) and pot.lcRebelProp == "pot") then
            return LC.Garden.Plant(ply, plot)
        end
        if not (IsValid(pot) and pot.lcRebelProp == "pot") then
            for _, r in pairs(LC.RebelProps) do
                for _, p in ipairs(r.pots) do
                    if IsValid(p) and p:GetPos():DistToSqr(ply:GetPos()) < 120 * 120 then pot = p end
                end
            end
        end
        if not (IsValid(pot) and pot.lcRebelProp == "pot") then return false, "Find an empty pot in rebel territory." end
        if pot.lcPot.state ~= "empty" then return false, "Something's already growing in that one." end
        UsePot(ply, pot)
        return true
    end
    if LC.ArmsUse then return LC.ArmsUse(ply, id) end -- bandages, ammo, guns, grenades (sv_livingcity_crafting.lua)
    return false
end

hook.Add("PlayerUse", "LivingCityRebelProps", function(ply, ent)
    if not ent.lcRebelProp then return end
    if (ply.lcPropUseNext or 0) > CurTime() then return false end
    ply.lcPropUseNext = CurTime() + 0.6
    if ent.lcRebelProp == "cache" then UseCache(ply, ent) elseif ent.lcRebelProp == "pot" then UsePot(ply, ent) end
    return false
end)

-- E on a bin, or on a tag on the wall
hook.Add("KeyPress", "LivingCityScavenge", function(ply, key)
    if key ~= IN_USE or not ply:Alive() or LC.Busy(ply) then return end
    if (ply.lcScavNext or 0) > CurTime() then return end
    local tr = ply:GetEyeTrace()
    if tr and tr.HitPos and tr.HitPos:DistToSqr(ply:EyePos()) < 110 * 110 then
        local tag = TagNear(tr.HitPos, 50) or (LC.WayMarkNear and LC.WayMarkNear(tr.HitPos, 50)) -- (a way mark scrubs off too, and comes back: sv_livingcity_waymarks.lua)
        if tag then
            ply.lcScavNext = CurTime() + 0.6
            local ok, why = LC.CleanTag(ply, tag)
            if not ok and why then ply:ChatPrint(why) end
            return
        end
    end
    local key2, pos, kind = LC.BinAt(ply)
    if not key2 then return end
    ply.lcScavNext = CurTime() + 0.6
    local ok, why = LC.Scavenge(ply, key2, pos, kind)
    if not ok and why then ply:ChatPrint(why) end
end)

hook.Add("PlayerSay", "LivingCityScavengeChat", function(ply, text)
    local t = string.lower(string.Trim(text))
    if t == "!donate" then
        local ok, why = LC.Donate(ply)
        if not ok and why then ply:ChatPrint(why) end
        return ""
    end
    if t == "!fish" then
        if not LC.HasItem(ply, "fishing_line") then ply:ChatPrint("You need a fishing line (the Commissary sells them).") return "" end
        local ok, why = Fish(ply)
        if not ok and why then ply:ChatPrint(why) end
        return ""
    end
end)

hook.Add("LivingCityTagged", "LivingCityRumorsTags", function(ply, t)
    if LC.AddRumor then
        LC.AddRumor({ "Someone painted the lambda up " .. (LC.DescribePlace and LC.DescribePlace(t.pos) or "on a wall") .. ". Bold.",
            "There's a lambda on the wall " .. (LC.DescribePlace and LC.DescribePlace(t.pos) or "") .. ". Civil Protection will have it off by morning." }, t.pos)
    end
end)
