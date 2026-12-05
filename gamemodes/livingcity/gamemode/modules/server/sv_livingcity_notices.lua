--[[
    Living City: on the screen, not just in chat

    Chat is busy, and the lines that matter get lost in it. These go on the
    screen as well (chat still keeps a copy, to scroll back through; speech
    is the exception since 5 December: a subtitle only, never a chat line):

      Speech      someone talking to you: a rebel guarding the supplies, the
                  quartermaster, the scientist, an interrogator. A subtitle,
                  low in the middle of the screen.
      Warnings    Civil Protection, Overwatch, conduct strikes, custody, a
                  disguise slipping: a card at the top, edged in red.
      Notices     Civil Intake, Housing Allocation, your papers, rations, the
                  city: a card at the top, edged in blue.
      Events      what the city's loudspeakers just announced, and what it
                  means for you (sv_livingcity_events.lua).
      Waypoints   a marker on a place you asked the way to (the Civil
                  Protection Commissary, Housing Allocation, your block, the
                  lab). It's gone when you get there.

    A chat message to a player that starts with one of the tags below goes on
    screen by itself; LC.Notice puts anything else there. Each player can turn
    the cards off for themselves: the full menu's Settings (lc_notices 0).
]]

if CLIENT then return end

LC = LC or {}

util.AddNetworkString("lc_notice")
util.AddNetworkString("lc_waypoint")

-- [tag] = how it shows
local TAGS = {
    ["Rebel"] = "speech", ["Quartermaster"] = "speech", ["Interrogation"] = "speech", ["Scientist"] = "speech",
    ["Father Grigori"] = "speech",
    ["Civil Protection"] = "warn", ["Overwatch"] = "warn", ["Conduct"] = "warn", ["Custody"] = "warn",
    ["Dispatch"] = "warn", ["Disguise"] = "warn", ["Search"] = "warn",
    ["Civil Intake"] = "info", ["Housing Allocation"] = "info", ["Labor Assignment"] = "info", ["Papers"] = "info", ["Rations"] = "info",
    ["City"] = "info", ["Union"] = "info", ["CP Commissary"] = "info", ["Lab"] = "info",
}
LC.NoticeTags = TAGS

-- What a chat line shows on the screen: kind, title, text. Nil: chat only.
function LC.NoticeForChat(msg)
    local tag, rest = string.match(tostring(msg or ""), "^%[([^%]]+)%]%s*(.+)$")
    local kind = tag and TAGS[tag]
    if not kind then return nil end
    return kind, tag, rest
end

-- Sent a moment later, never in the middle of another net message being written.
local queue = {}

-- kind: "speech", "warn", "info" or "event". secs: how long (0: by length).
function LC.Notice(ply, kind, title, text, secs)
    if not IsValid(ply) or not ply:IsPlayer() then return end
    text = tostring(text or "")
    if text == "" then return end
    for _, q in ipairs(queue) do
        if q.ply == ply and q.title == title and q.text == text then return end -- (the same line, twice in a tick)
    end
    queue[#queue + 1] = { ply = ply, kind = kind or "info", title = tostring(title or ""), text = string.sub(text, 1, 400), secs = secs or 0 }
end

-- A spoken line as a subtitle, low in the middle of the screen (the owner, 30 November: "voice line subtitles should
-- NOT show in chat ... like the HL2 subtitles"). Never in chat. who: the speaker's name; secs: how long the voice
-- takes (nil: by its words). A long line goes up a sentence or two at a time, one after another, timed to the voice.
-- Each player keeps the last few (ply.lcSubs: { who, text }) for the tests.
local SUB_CHARS = 150
function LC.SubtitleChunks(text)
    text = tostring(text or "")
    local sentences, pos = {}, 1
    while true do
        local _, b = string.find(text, "[%.%!%?]+[\"']?%s+", pos)
        if not b then break end
        sentences[#sentences + 1] = string.Trim(string.sub(text, pos, b))
        pos = b + 1
    end
    local tail = string.Trim(string.sub(text, pos))
    if tail ~= "" then sentences[#sentences + 1] = tail end
    local out, cur = {}, ""
    for _, x in ipairs(sentences) do
        if cur ~= "" and #cur + 1 + #x > SUB_CHARS then out[#out + 1] = cur cur = x else cur = cur == "" and x or (cur .. " " .. x) end
    end
    if cur ~= "" then out[#out + 1] = cur end
    return out
end

function LC.Subtitle(to, who, text, secs)
    text = tostring(text or "")
    if text == "" then return end
    if not istable(to) or to.IsPlayer then to = { to } end -- (one player, or a list of them)
    local n = 0
    for _ in string.gmatch(text, "%S+") do n = n + 1 end
    secs = (secs and secs > 0.2) and secs or math.max(3, n / 2.6)
    local chunks = LC.SubtitleChunks(text)
    local at = 0
    for _, c in ipairs(chunks) do
        local d = math.max(1.5, secs * #c / #text)
        local function Show()
            for _, p in ipairs(to) do
                if IsValid(p) and p:IsPlayer() then
                    LC.Notice(p, "speech", who, c, d + 0.3)
                    p.lcSubs = p.lcSubs or {}
                    p.lcSubs[#p.lcSubs + 1] = { who = who, text = c }
                    if #p.lcSubs > 30 then table.remove(p.lcSubs, 1) end
                end
            end
        end
        if at <= 0 then Show() else timer.Simple(at, Show) end
        at = at + d
    end
end

function LC.FlushNotices()
    if #queue == 0 then return end
    local q = queue
    queue = {}
    for _, n in ipairs(q) do
        if IsValid(n.ply) then
            net.Start("lc_notice")
            net.WriteString(n.kind)
            net.WriteString(n.title)
            net.WriteString(n.text)
            net.WriteFloat(n.secs)
            net.Send(n.ply)
        end
    end
end
timer.Create("LivingCityNotices", 0.1, 0, function() LC.FlushNotices() end)

------------------------------------------------------------------------
-- The text gate (the owner, 14 November: "I can only read one at a time"; 25 November, to "one gate every chat
-- line passes through ... minor lines that pile up are dropped, important ones always get through": "sure?").
--
-- Minor lines are the game's own voice: hints, reminders and instructions ("[Miscount] ...", "[Tips] ...").
-- One of them reaches a player every lc_text_gate seconds (3; 0 turns the gate off). One that comes sooner
-- waits its turn; when more than two wait, the oldest is dropped; the same line again within 20 seconds is
-- never repeated. Everything else passes untouched and at once: what a person says, the radio, Civil
-- Protection, the city's notices, a search, an interrogation.
------------------------------------------------------------------------

local cvGate = CreateConVar("lc_text_gate", "3", bit.bor(FCVAR_ARCHIVE, FCVAR_REPLICATED),
    "Seconds between the game's own hint lines in a player's chat ([Miscount], [Tips]); ones that pile up are dropped (0: every line at once, as before)")
local MINOR = { ["Miscount"] = true, ["Tips"] = true }
local WAIT_MAX, SAME_SECS = 2, 20
LC.TextGateMinor = MINOR

-- What becomes of a chat line to ply: "show" (now), "hold" (it waits its turn) or "drop".
function LC.TextGate(ply, msg)
    local gap = cvGate:GetFloat()
    if gap <= 0 or type(msg) ~= "string" then return "show" end
    local tag = string.match(msg, "^%[([^%]]+)%]")
    if not (tag and MINOR[tag]) then return "show" end
    local now = CurTime()
    local g = ply.lcGate
    if not g then g = { last = -1e9, wait = {}, seen = {} } ply.lcGate = g end
    if g.seen[msg] and now - g.seen[msg] < SAME_SECS then return "drop" end
    for _, w in ipairs(g.wait) do if w == msg then return "drop" end end
    if #g.wait == 0 and now - g.last >= gap then
        g.last, g.seen[msg] = now, now
        return "show"
    end
    g.wait[#g.wait + 1] = msg
    while #g.wait > WAIT_MAX do table.remove(g.wait, 1) end
    return "hold"
end

-- The lines that waited: one each, when its turn has come.
function LC.TextGateFlush()
    local gap = cvGate:GetFloat()
    local now = CurTime()
    for _, ply in ipairs(player.GetAll()) do
        local g = ply.lcGate
        if g and #g.wait > 0 and (gap <= 0 or now - g.last >= gap) then
            local msg = table.remove(g.wait, 1)
            g.last, g.seen[msg] = now, now
            ply.lcGatePass = true
            ply:ChatPrint(msg)
            ply.lcGatePass = nil
        end
        if g and g.seen and next(g.seen) and (g.swept or 0) < now then -- (forget old lines now and then)
            g.swept = now + 60
            for m, t in pairs(g.seen) do if now - t >= SAME_SECS then g.seen[m] = nil end end
        end
    end
end
timer.Create("LivingCityTextGate", 0.5, 0, function() LC.Try(LC.TextGateFlush) end)

-- Every tagged chat line to a player goes on the screen too. What one line becomes (base: the game's own ChatPrint):
-- held back or dropped by the text gate, a subtitle and nothing else when it is someone speaking (5 December, the
-- owner: "yes to all three"; these were a subtitle AND a chat line, and with cards turned off the client puts
-- them in chat instead), otherwise the chat line, and a card as well when it carries one of the tags.
function LC.ChatLine(ply, msg, base)
    if not ply.lcGatePass and LC.TextGate(ply, msg) ~= "show" then return end
    local kind, title, text = LC.NoticeForChat(msg)
    if kind == "speech" then return LC.Subtitle(ply, title, text) end
    base(ply, msg)
    if kind then LC.Notice(ply, kind, title, text) end
end
local meta = FindMetaTable and FindMetaTable("Player")
if meta and meta.ChatPrint and not meta.lcNoticeBase then
    local base = meta.ChatPrint
    meta.lcNoticeBase = base
    meta.ChatPrint = function(self, msg) return LC.ChatLine(self, msg, base) end
end

------------------------------------------------------------------------
-- Waypoints
------------------------------------------------------------------------

-- A marker on their screen at pos, until they're within `near` of it. No pos clears it.
function LC.SetWaypoint(ply, pos, label, near)
    if not IsValid(ply) then return end
    ply.lcWaypoint = pos and { pos = pos, label = label, near = near or 160 } or nil
    net.Start("lc_waypoint")
    net.WriteBool(pos ~= nil)
    net.WriteVector(pos or Vector(0, 0, 0))
    net.WriteString(label or "")
    net.WriteFloat(near or 160)
    net.Send(ply)
end

local function NearestEnt(pos, classes, test)
    local best, bd
    for _, cls in ipairs(classes) do
        for _, e in ipairs(LC.EntsOf and LC.EntsOf(cls) or {}) do
            if IsValid(e) and (not test or test(e)) then
                local d = e:GetPos():DistToSqr(pos)
                if not bd or d < bd then best, bd = e, d end
            end
        end
    end
    return best
end
LC.NearestEntOf = NearestEnt

-- The middle of a housing block (its zones, averaged).
function LC.BlockCenter(n)
    local sum, k = Vector(0, 0, 0), 0
    for _, z in ipairs(LC.ZonesOfKind and LC.ZonesOfKind("block") or {}) do
        if (z.group or 0) == n then
            local c = z.box and ((z.box.mins + z.box.maxs) * 0.5) or z.pos
            sum = sum + c
            k = k + 1
        end
    end
    return k > 0 and (sum / k) or nil
end

-- Where each kind of place is, for this person: pos, label (or nil and why not).
local PLACES = {
    cpsupply = function(ply)
        local e = NearestEnt(ply:GetPos(), { "lc_cpsupply" })
        if IsValid(e) then return e:GetPos(), "Civil Protection Commissary" end
        e = NearestEnt(ply:GetPos(), { "lc_terminal" })
        if IsValid(e) then return e:GetPos(), "Commissary (Civil Protection units are issued supplies here)" end
        return nil, "There's no Civil Protection Commissary in this city yet. Your grenades are topped up when you go on duty. (Staff: Miscount Editor > Fixture: Civil Protection Commissary.)"
    end,
    intake = function(ply)
        local e = LC.NearestIntake and LC.NearestIntake(ply:GetPos(), "register")
        if IsValid(e) then return e:GetPos(), "Civil Intake" end
        return nil, "This city has no Civil Intake desk."
    end,
    housing = function(ply)
        local e = LC.NearestIntake and LC.NearestIntake(ply:GetPos(), "housing")
        if IsValid(e) then return e:GetPos(), "Housing Allocation" end
        return nil, "This city has no Housing Allocation desk."
    end,
    labor = function(ply)
        local e = LC.NearestIntake and LC.NearestIntake(ply:GetPos(), "labor")
        if IsValid(e) then return e:GetPos(), "Labor Assignment" end
        return nil, "This city has no Labor Assignment terminal: ask for work on your board (F4)."
    end,
    home = function(ply)
        local n = LC.PlayerBlock and LC.PlayerBlock(ply)
        local c = n and LC.BlockCenter(n)
        if c then return c, LC.BlockName(n) end
        return nil, n and "Your block isn't on the map." or "You have no room yet."
    end,
    speech = function(ply) -- (the Administrator's address, while the city gathers: sv_livingcity_speech.lua)
        local s = LC.SpeechSession and LC.SpeechSession()
        if s and s.crowd then return s.crowd.pos, "The Administrator's address" end
        return nil, "There's no address right now."
    end,
    lab = function(ply)
        local e = NearestEnt(ply:GetPos(), { "lc_workbench" })
        if IsValid(e) then return e:GetPos(), "The lab" end
        return nil, "No cell has a lab yet. (Staff: Miscount Editor > Fixture: Resistance lab.)"
    end,
}
LC.WaypointPlaces = PLACES

-- Point them at a place by kind. True, or false and why not.
function LC.WaypointTo(ply, what, quiet) -- (quiet: no "it's marked" notice, the caller's own line says so)
    local find = PLACES[tostring(what or "")]
    if not IsValid(ply) or not find then return false end
    if what == "lab" and ply:GetNW2String("lcf_faction", "") ~= "resistance" then return false end
    local pos, label = find(ply)
    if not pos then
        if label then ply:ChatPrint("[Miscount] " .. label) end
        return false, label
    end
    LC.SetWaypoint(ply, pos, label, what == "home" and 260 or 170)
    -- a block's middle can be in mid air or between wings: being inside the block is arriving
    if what == "home" and ply.lcWaypoint then ply.lcWaypoint.block = LC.PlayerBlock and LC.PlayerBlock(ply) end
    if not quiet then LC.Notice(ply, "info", "Waypoint", label .. ": it's marked on your screen.") end
    return true
end

-- Clear a home marker once they're in their block (the client clears the
-- others itself, within reach of the spot).
timer.Create("LivingCityWaypointHome", 1, 0, function()
    if not LC.InBlock then return end
    for _, ply in ipairs(player.GetAll()) do
        local w = ply.lcWaypoint
        if w and ply:GetPos():DistToSqr(w.pos) < w.near * w.near then
            ply.lcWaypoint = nil -- reached: their own screen has already cleared it
        elseif w and w.block and LC.InBlock(ply:GetPos(), w.block) then
            LC.SetWaypoint(ply, nil)
            LC.Notice(ply, "info", "Waypoint", "You're here: " .. (w.label or "home") .. ".")
        end
    end
end)
