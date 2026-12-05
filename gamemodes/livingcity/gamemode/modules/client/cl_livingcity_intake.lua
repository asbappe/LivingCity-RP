--[[
    Living City (client): Civil Intake

    For a new arrival: one line at the bottom of the screen saying what's
    next (register at Civil Intake, get work at Labor Assignment, or ask
    Housing Allocation for a room) and
    how far, and a marker over that terminal. While a terminal works on you,
    a bar: stay beside it. The terminals carry a sign of their own.
    The server side is sv_livingcity_intake.lua.
]]

LC_CL = LC_CL or {}

-- A block's numbers, short: who lives there and its beds at night (the owner, 23 November: "0 living there, but NPCs
-- flock there at night ... count the beds in the zone and show ... how many beds are left once everyone goes to sleep")
local function BlockTally(b)
    local s = string.format("%d live there", (b.residents or 0) + (b.npcs or 0))
    if (b.beds or 0) > 0 then s = s .. string.format(", %d beds, %d free at night", b.beds, b.free or 0) end
    return s .. (b.m and (", " .. b.m .. " m away") or "")
end
LC_CL.HousingBlockTally = BlockTally

local INK, DIM = Color(232, 226, 210), Color(160, 155, 142)
local BLUE = Color(120, 200, 255)
local OUTLINE = Color(0, 0, 0, 220)

surface.CreateFont("LCIntakeSign", { font = "Trebuchet MS", size = 52, weight = 700 })
surface.CreateFont("LCIntakeSignSmall", { font = "Trebuchet MS", size = 30, weight = 500 })

-- What's next for this person: "register", "labor", "housing", or nil.
function LC_CL.IntakeStep(ply)
    if not IsValid(ply) then return nil end
    if ply:GetNW2Bool("lc_unreg", false) then return "register" end
    if ply:GetNW2Bool("lc_unassigned", false) then return "labor" end
    if ply:GetNW2Bool("lc_unhoused", false) then return "housing" end
    return nil
end

-- The terminals, looked for once a second.
local desks, desksAt = {}, -1
local function Desks()
    local now = CurTime()
    if now - desksAt > 1 or now < desksAt then
        desks = {}
        for _, e in ipairs(ents.FindByClass and ents.FindByClass("lc_intake") or {}) do
            if IsValid(e) then desks[#desks + 1] = e end
        end
        desksAt = now
    end
    return desks
end

local function DeskKind(e) local k = e:GetNW2String("lc_ikind", "") return k ~= "" and k or "register" end

-- The nearest terminal of a kind, and how far (in units).
function LC_CL.NearestDesk(kind)
    local me = LocalPlayer()
    if not IsValid(me) then return nil end
    local best, bd
    for _, e in ipairs(Desks()) do
        if IsValid(e) and DeskKind(e) == kind then
            local d = e:GetPos():DistToSqr(me:GetPos())
            if not bd or d < bd then best, bd = e, d end
        end
    end
    return best, bd and math.sqrt(bd) or nil
end

local function Meters(units) return math.max(1, math.floor(units / 40 + 0.5)) end

-- (made once here, not every frame)
local C_10_14_20_225 = Color(10, 14, 20, 225)
local C_40_44_50_230 = Color(40, 44, 50, 230)
local V_0_0_96 = Vector(0, 0, 96)
hook.Add("HUDPaint", "LivingCityIntake", function()
    local ply = LocalPlayer()
    if not IsValid(ply) or not ply:Alive() then return end
    local now = CurTime()
    local W, H = ScrW(), ScrH()

    -- the terminal working on you
    local untilT = ply:GetNW2Float("lc_intake_until", 0)
    local working = untilT > now
    if working then
        local secs = math.max(1, ply:GetNW2Float("lc_intake_secs", 8))
        local frac = math.Clamp(1 - (untilT - now) / secs, 0, 1)
        local cx, cy = W / 2, H * 0.64
        draw.RoundedBox(4, cx - 190, cy - 28, 380, 58, C_10_14_20_225)
        draw.SimpleText(ply:GetNW2String("lc_intake_doing", "Processing") .. "...", "DermaDefaultBold", cx, cy - 13, BLUE, TEXT_ALIGN_CENTER, TEXT_ALIGN_CENTER)
        draw.RoundedBox(2, cx - 170, cy + 2, 340, 10, C_40_44_50_230)
        draw.RoundedBox(2, cx - 170, cy + 2, 340 * frac, 10, BLUE)
        draw.SimpleText("Stay next to the terminal", "DefaultSmall", cx, cy + 20, DIM, TEXT_ALIGN_CENTER, TEXT_ALIGN_CENTER)
    end

    local step = LC_CL.IntakeStep(ply)
    if not step then return end
    local desk, dist = LC_CL.NearestDesk(step)
    local STEP_TEXT = { register = "NEW ARRIVAL: register at Civil Intake", labor = "NO WORK YET: get your assignment at Labor Assignment",
        housing = "NO ROOM YET: ask Housing Allocation" }
    local text = STEP_TEXT[step] or STEP_TEXT.housing
    if dist then text = text .. string.format("   %d m", Meters(dist)) end
    draw.SimpleTextOutlined(text, "DermaDefaultBold", W / 2, H - 150, BLUE, TEXT_ALIGN_CENTER, TEXT_ALIGN_CENTER, 1, OUTLINE)

    -- a marker over the terminal (unless a waypoint already marks it: cl_livingcity_notices.lua)
    local way = LC_CL.Waypoint and LC_CL.Waypoint()
    local marked = way and IsValid(desk) and way.pos:DistToSqr(desk:GetPos()) < 100 * 100
    if IsValid(desk) and not working and not marked then
        local sp = (desk:GetPos() + V_0_0_96):ToScreen()
        if sp and sp.visible then
            local label = step == "register" and "CIVIL INTAKE" or step == "labor" and "LABOR ASSIGNMENT" or "HOUSING ALLOCATION"
            draw.SimpleTextOutlined(label, "DefaultSmall", sp.x, sp.y - 14, BLUE, TEXT_ALIGN_CENTER, TEXT_ALIGN_CENTER, 1, OUTLINE)
            draw.RoundedBox(2, sp.x - 4, sp.y - 2, 8, 8, BLUE)
        end
    end
end)

-- A terminal's sign: a title and a line under it, the Civil Intake style. The Commissaries (Union and
-- Civil Protection: lc_terminal.lua, lc_cpsupply.lua) wear the same one (the owner, 7 November: they
-- "just look like static map props").
-- (made once here, not every frame)
local C_8_16_26_230 = Color(8, 16, 26, 230)
-- (a hologram, the owner, 12 November: a little see-through, a faint flicker and jump, scanlines:
-- LC_CL.HoloFlicker and the rest, cl_livingcity_screens.lua). seed: each sign its own rhythm.
function LC_CL.DrawTerminalSign(title, line, seed)
    local holo = LC_CL.HoloFlicker ~= nil and surface.SetAlphaMultiplier ~= nil
    local dx = holo and LC_CL.HoloJitter(seed) or 0
    if holo then surface.SetAlphaMultiplier(0.78 * LC_CL.HoloFlicker(seed, 1)) end
    draw.RoundedBox(6, -300 + dx, -70, 600, 140, C_8_16_26_230)
    surface.SetDrawColor(BLUE.r, BLUE.g, BLUE.b, 180)
    surface.DrawOutlinedRect(-300 + dx, -70, 600, 140, 3)
    draw.SimpleText(title, "LCIntakeSign", dx, -24, BLUE, TEXT_ALIGN_CENTER, TEXT_ALIGN_CENTER)
    draw.SimpleText(line, "LCIntakeSignSmall", dx, 30, INK, TEXT_ALIGN_CENTER, TEXT_ALIGN_CENTER)
    if holo then
        LC_CL.HoloLines(-297 + dx, -67, 594, 134, 12)
        surface.SetAlphaMultiplier(1)
    end
end

-- Where a terminal's sign floats, and how it faces (the same for every terminal that has one).
function LC_CL.TerminalSign(ent, title, line)
    if LocalPlayer():GetPos():DistToSqr(ent:GetPos()) > 700 * 700 then return end
    if LC_CL.ScreenHidesSign and LC_CL.ScreenHidesSign(ent) then return end -- (its menu stands there instead)
    local ang = ent:GetAngles()
    ang:RotateAroundAxis(ang:Up(), 90)
    ang:RotateAroundAxis(ang:Forward(), 90)
    local maxs = ent:OBBMaxs()
    local up = math.max(78, ((maxs and maxs.z) or 60) + 14)
    cam.Start3D2D(ent:GetPos() + ent:GetUp() * up + ent:GetForward() * 4, ang, 0.08)
        LC_CL.DrawTerminalSign(title, line, ent:EntIndex())
    cam.End3D2D()
end

-- The sign on the terminal itself (lc_intake.lua draws it, in 3D).
function LC_CL.DrawIntakeSign(ent)
    if LC_CL.ScreenHidesSign and LC_CL.ScreenHidesSign(ent) then return end -- (its menu stands there instead)
    local seed = IsValid(ent) and ent:EntIndex() or 0
    if DeskKind(ent) == "labor" then return LC_CL.DrawTerminalSign("LABOR ASSIGNMENT", "Your Union work is assigned here", seed) end
    local housing = DeskKind(ent) == "housing"
    LC_CL.DrawTerminalSign(housing and "HOUSING ALLOCATION" or "CIVIL INTAKE",
        housing and "Registered? Ask for a room here" or "New here? Register here", seed)
end

------------------------------------------------------------------------
-- The terminals' screens (sv_livingcity_intake.lua, LC.SendDesk)
--   Civil Intake, registered: your record; replacing lost papers or a card.
--   Housing Allocation: the housing register. Apply for a block (or any),
--   or, housed, see where and how, find the way, and ask for a transfer.
------------------------------------------------------------------------

local function ReadCompressed()
    local len = net.ReadUInt(32)
    local data = net.ReadData(len)
    local json = util.Decompress(data or "")
    return json and util.JSONToTable(json) or nil
end

surface.CreateFont("LCDeskTitle", { font = "Trebuchet MS", size = 26, weight = 700 })
surface.CreateFont("LCDeskHead", { font = "Trebuchet MS", size = 18, weight = 700 })
surface.CreateFont("LCDeskText", { font = "Trebuchet MS", size = 16, weight = 500 })

local PANEL, ROW = Color(8, 14, 22, 245), Color(18, 28, 40, 235)
local GOOD, BAD = Color(120, 210, 140), Color(230, 110, 90)

-- How you came to have the room you have.
local HOW = {
    allocation = "Allocated here, at Housing Allocation.",
    transfer = "Transferred here at your request.",
    papers = "Given to you with your papers (there was no Housing Allocation desk then).",
    staff = "Given to you by the city's staff.",
    auto = "Given to you when you first arrived in the city.",
}

local desk
function LC_CL.DeskAct(action, arg)
    net.Start("lc_intake_act")
    net.WriteString(action)
    net.WriteInt(arg or 0, 16)
    net.SendToServer()
end

function LC_CL.OpenDesk(t)
    if IsValid(desk) then desk:Remove() end
    if not t then return end
    local housing = t.kind == "housing" or t.kind == "labor" -- (the taller window)
    local TITLE = t.kind == "labor" and "LABOR ASSIGNMENT" or t.kind == "housing" and "HOUSING ALLOCATION" or "CIVIL INTAKE"
    -- on the terminal's own screen, if this player has them on (cl_livingcity_screens.lua); else a window
    local screenEnt = LC_CL.ScreenFor and LC_CL.ScreenFor({ "lc_intake" })
    local rows = {}
    local Close, Line, Head, Button
    if screenEnt then
        Close = function() if LC_CL.ScreenClose then LC_CL.ScreenClose() end end
        Line = function(text, col) for _, s in ipairs(LC_CL.ScreenWrap(text)) do rows[#rows + 1] = { kind = "line", text = s, col = col } end end
        Head = function(text) rows[#rows + 1] = { kind = "head", text = text } end
        Button = function(text, enabled, fn) rows[#rows + 1] = { kind = "button", text = text, enabled = enabled ~= false, fn = fn } return { DockMargin = function() end } end
    else
    local W, H = math.min(ScrW() - 40, 640), math.min(ScrH() - 40, housing and 600 or 420)
    desk = vgui.Create("DFrame")
    if LC_CL.SetTheme then LC_CL.SetTheme(desk, "combine") end -- (Civil Intake, Housing, Labor: the Combine's desks, whoever stands at them)
    desk:SetTitle("")
    desk:SetSize(W, H)
    desk:Center()
    desk:MakePopup()
    desk.Paint = function(self, w, h)
        draw.RoundedBox(6, 0, 0, w, h, PANEL)
        surface.SetDrawColor(BLUE.r, BLUE.g, BLUE.b, 160)
        surface.DrawOutlinedRect(0, 0, w, h, 2)
        draw.SimpleText(TITLE, "LCDeskTitle", 16, 10, BLUE)
        draw.SimpleText((t.name or "?") .. "   citizen " .. (t.cid or "?"), "LCDeskText", w - 40, 20, INK, TEXT_ALIGN_RIGHT)
    end
    local scroll = vgui.Create("DScrollPanel", desk)
    scroll:Dock(FILL)
    scroll:DockMargin(8, 30, 8, 8)

    Close = function() if IsValid(desk) then desk:Remove() end end
    Line = function(text, col, font)
        local l = vgui.Create("DLabel", scroll)
        l:Dock(TOP)
        l:DockMargin(4, 2, 4, 2)
        l:SetFont(font or "LCDeskText")
        l:SetTextColor(col or INK)
        l:SetWrap(true)
        l:SetAutoStretchVertical(true)
        l:SetText(text)
        return l
    end
    Head = function(text) local l = Line(text, BLUE, "LCDeskHead") l:DockMargin(4, 10, 4, 4) end
    Button = function(text, enabled, fn, tip)
        local b = vgui.Create("DButton", scroll)
        b:Dock(TOP)
        b:DockMargin(4, 3, 4, 3)
        b:SetTall(30)
        b:SetText(text)
        b:SetEnabled(enabled ~= false)
        if tip then b:SetTooltip(tip) end
        b.DoClick = fn
        return b
    end
    end
    local function Way(n, label) Button(label, true, function() LC_CL.DeskAct("way", n) Close() end) end

    if t.kind == "labor" then
        if LC_CL.LaborRows then LC_CL.LaborRows(t, Line, Head, Button, Way, Close) end
    elseif not housing then
        Head("YOUR RECORD")
        Line("Housing: " .. (t.blockName or (t.awaiting and "none yet" or "none on file")))
        Line("Identity papers: " .. (t.papers and "on you" or "NOT on you"), t.papers and GOOD or BAD)
        Line(string.format("Ration cards: %d (you earn one for each Union shift you finish)", t.cards or 0), (t.cards or 0) > 0 and GOOD or BAD)
        Line(string.format("Credits: %d", t.credits or 0), DIM)
        if not t.papers then
            Button(string.format("Replace my identity papers (%d credits)", t.papersFee or 10), (t.credits or 0) >= (t.papersFee or 10),
                function() LC_CL.DeskAct("papers") Close() end, "Civil Protection units ask to see them, and Housing Allocation needs them to give you a room")
        end
        if t.papers then Line("Your papers are in order.", GOOD) end
        if t.needWork and t.laborDesk then
            Head("NEXT")
            Line("You have no Union work yet. Labor Assignment gives you some" .. (t.awaiting and t.housingDesk and ", then Housing Allocation a room." or "."))
            Way(4, "Show me the way to Labor Assignment")
        elseif t.awaiting and t.housingDesk then
            Head("NEXT")
            Line("You have no room yet. Housing Allocation gives you one.")
            Way(2, "Show me the way to Housing Allocation")
        elseif (t.block or 0) > 0 then
            Way(3, "Show me the way home")
        end
    elseif t.pending then
        Head("NO RECORD")
        Line("You're not registered yet. Register at Civil Intake first, then come back here with your papers.")
        Way(1, "Show me the way to Civil Intake")
    elseif t.awaiting and t.needWork then
        Head("NO WORK ASSIGNMENT")
        Line("The city only houses its workers. Go to Labor Assignment for your Union work first, then come back here with your papers.")
        Way(4, "Show me the way to Labor Assignment")
    elseif t.awaiting then
        Head("APPLICATION FOR HOUSING")
        Line("Show your papers and pick a block. \"Any block\" is approved at once and gives you the least crowded one. A crowded block needs Civil Standing "
            .. (t.good or 50) .. " or more. Yours is " .. (t.standing or 0) .. ".", DIM)
        Line("Papers: " .. (t.papers and "presented" or "NOT on you (Civil Intake replaces them)"), t.papers and GOOD or BAD)
        Button("Any block (approved at once)", t.papers, function() LC_CL.DeskAct("apply", 0) Close() end)
        local least
        for _, b in ipairs(t.blocks or {}) do least = math.min(least or b.residents, b.residents) end
        for _, b in ipairs(t.blocks or {}) do
            local crowded = b.residents > (least or 0) + 1
            Button(string.format("Ask for %s   (%s%s)", b.name, BlockTally(b), crowded and ", crowded" or ""), t.papers, function() LC_CL.DeskAct("apply", b.n) Close() end)
        end
        if #(t.blocks or {}) == 0 then Line("This city has no housing blocks.", BAD) end
    else
        Head("ASSIGNED: " .. string.upper(t.blockName or "no room"))
        Line(HOW[t.how or ""] or HOW.auto, DIM)
        if (t.block or 0) > 0 then Way(3, "Show me the way home") end
        Head("REQUEST A TRANSFER")
        if t.transfer then
            Line("Move to another block (once every half hour). A crowded block needs Civil Standing " .. (t.good or 50) .. ".", DIM)
            for _, b in ipairs(t.blocks or {}) do
                if b.n ~= t.block then
                    Button(string.format("Move to %s   (%s)", b.name, BlockTally(b)),
                        t.papers, function() LC_CL.DeskAct("transfer", b.n) Close() end)
                end
            end
            if not t.papers then Line("You need your papers to apply, and you have none on you.", BAD) end
        else
            Line(t.transferWhy or "Not now.", DIM)
        end
    end
    if screenEnt then
        LC_CL.ScreenOpen(screenEnt, TITLE, (t.name or "?") .. "   citizen " .. (t.cid or "?"), rows)
        return
    end
    local close = Button("Close", true, Close)
    close:DockMargin(4, 12, 4, 3)
end

net.Receive("lc_intake_ui", function() LC_CL.OpenDesk(ReadCompressed()) end)

------------------------------------------------------------------------
-- Papers, shown (yours, or someone holding theirs up for you)
------------------------------------------------------------------------

local card -- { info, untilT }
surface.CreateFont("LCPapersBig", { font = "Courier New", size = 22, weight = 700 })
surface.CreateFont("LCPapers", { font = "Courier New", size = 16, weight = 600 })
surface.CreateFont("LCPapersStamp", { font = "Impact", size = 58, weight = 800 })

-- A stalker's papers carry one word across them in red ink, tilted like a hand stamp.
function LC_CL.PapersStamp(x, y, word, a)
    local col = Color(170, 25, 20, 210 * (a or 1))
    local tilted = Matrix and cam and cam.PushModelMatrix
    if tilted then
        local m = Matrix()
        m:Translate(Vector(x, y, 0))
        m:Rotate(Angle(0, -14, 0))
        m:Translate(Vector(-x, -y, 0))
        cam.PushModelMatrix(m, true)
    end
    surface.SetFont("LCPapersStamp")
    local w, h = surface.GetTextSize(word)
    surface.SetDrawColor(col)
    surface.DrawOutlinedRect(x - w / 2 - 12, y - h / 2 - 4, w + 24, h + 8, 3)
    draw.SimpleText(word, "LCPapersStamp", x, y, col, TEXT_ALIGN_CENTER, TEXT_ALIGN_CENTER)
    if tilted then cam.PopModelMatrix() end
    return true
end

-- Their photograph on the card (the owner, 5 December: "use the NPC/player's real model in it"): the holder's own
-- model as they look right now, face on, in the box at the card's right (mdl and skin in what the card is sent).
-- A forged card has their real face too. The red NO RECORD card has none.
local cardPhoto
local PHOTO_X, PHOTO_Y, PHOTO_W, PHOTO_H = 270, 42, 76, 94
local function CardPhoto(t)
    if IsValid(cardPhoto) then cardPhoto:Remove() end
    cardPhoto = nil
    if not (t and t.mdl and t.mdl ~= "" and not t.none) then return end
    local photo = vgui.Create("DModelPanel")
    photo:SetSize(PHOTO_W, PHOTO_H)
    photo:SetModel(t.mdl)
    photo.LayoutEntity = function() end
    local ent = photo.Entity
    if IsValid(ent) then
        if ent.SetSkin then ent:SetSkin(t.skin or 0) end
        local head = ent.LookupBone and ent:LookupBone("ValveBiped.Bip01_Head1")
        local hp = head and ent:GetBonePosition(head) or Vector(0, 0, 64)
        photo:SetLookAt(hp)
        photo:SetCamPos(hp + Vector(24, 0, 0))
        photo:SetFOV(40)
    end
    local base = photo.Paint
    photo.Paint = function(self, w, h)
        surface.SetDrawColor(169, 167, 156, 255) surface.DrawRect(0, 0, w, h)
        if base then base(self, w, h) end
    end
    photo.PaintOver = function(_, w, h) surface.SetDrawColor(42, 42, 42, 255) surface.DrawOutlinedRect(0, 0, w, h) end
    if photo.ParentToHUD then photo:ParentToHUD() end
    if photo.SetMouseInputEnabled then photo:SetMouseInputEnabled(false) end
    photo:SetPos(ScrW() - 360 - 30 + PHOTO_X, ScrH() * 0.3 + PHOTO_Y)
    cardPhoto = photo
end
function LC_CL.PapersCardPhoto() return IsValid(cardPhoto) and cardPhoto or nil end

function LC_CL.ShowPapersCard(t)
    card = t and { info = t, untilT = CurTime() + 9 } or nil
    CardPhoto(t)
end
net.Receive("lc_papers_card", function()
    local t = ReadCompressed()
    if t then LC_CL.ShowPapersCard(t) end
end)

-- The card's own picture (4 December, drawn by _dev/posters/cards.js: a worn laminated card, a photograph's box at
-- the right; idcard_none.jpg is its red twin, NO RECORD): materials/livingcity/ui/idcard.jpg. Without it, the
-- plain card as before.
local cardMats = {}
function LC_CL.PapersCardBack(name)
    if cardMats[name] == nil then
        cardMats[name] = false
        local path = "livingcity/ui/" .. name .. ".jpg"
        if file.Exists("materials/" .. path, "GAME") then cardMats[name] = Material(path, "smooth") end
    end
    return cardMats[name]
end

hook.Add("HUDPaint", "LivingCityPapers", function()
    if not card or CurTime() > card.untilT then card = nil CardPhoto(nil) return end
    local t = card.info
    local W, H = 360, 190
    local x, y = ScrW() - W - 30, ScrH() * 0.3
    local a = math.Clamp((card.untilT - CurTime()) / 0.5, 0, 1)
    if IsValid(cardPhoto) then
        if a < 1 then CardPhoto(nil) else cardPhoto:SetPos(x + PHOTO_X, y + PHOTO_Y) end -- (a model can't fade: it goes as the card starts to)
    end
    local back = LC_CL.PapersCardBack(t.none and "idcard_none" or "idcard")
    back = back and not back:IsError() and back or nil
    if back then
        surface.SetDrawColor(255, 255, 255, 255 * a) surface.SetMaterial(back) surface.DrawTexturedRect(x, y, W, H)
    else
        draw.RoundedBox(4, x, y, W, H, Color(214, 206, 180, 245 * a))
        draw.RoundedBox(0, x, y, W, 30, t.none and Color(143, 42, 28, 245 * a) or Color(60, 80, 100, 245 * a))
    end
    local ink = Color(40, 36, 30, 255 * a)
    draw.SimpleText("CIVIL REGISTRY: IDENTITY", "LCPapers", x + 12, y + 15, Color(230, 235, 240, 255 * a), TEXT_ALIGN_LEFT, TEXT_ALIGN_CENTER)
    if t.none then -- (nobody the registry knows: the red card says so itself)
        if not back then LC_CL.PapersStamp(x + W / 2, y + H / 2 + 10, "NO RECORD", a) end
        return
    end
    draw.SimpleText(t.from and "SHOWN TO YOU" or "YOUR PAPERS", "DefaultSmall", x + W - 12, y + 15, Color(200, 210, 220, 255 * a), TEXT_ALIGN_RIGHT, TEXT_ALIGN_CENTER)
    draw.SimpleText(string.upper(t.name or "?"), "LCPapersBig", x + 14, y + 50, ink, TEXT_ALIGN_LEFT, TEXT_ALIGN_CENTER)
    draw.SimpleText("CID " .. (t.cid or "?"), "LCPapers", x + 14, y + 78, ink, TEXT_ALIGN_LEFT, TEXT_ALIGN_CENTER)
    draw.SimpleText("HOUSING  " .. string.upper(t.block or "?"), "LCPapers", x + 14, y + 100, ink, TEXT_ALIGN_LEFT, TEXT_ALIGN_CENTER)
    local desc = t.desc or ""
    local fit = (back or IsValid(cardPhoto)) and 38 or 44 -- (the photograph's box is at the right)
    if #desc > fit then desc = string.sub(desc, 1, fit - 2) .. "..." end
    draw.SimpleText(desc, "DefaultSmall", x + 14, y + 122, Color(70, 64, 56, 255 * a), TEXT_ALIGN_LEFT, TEXT_ALIGN_CENTER)
    draw.SimpleText((t.cards or 0) > 0 and string.format("RATION CARDS: %d", t.cards) or "NO RATION CARD", "DefaultSmall", x + 14, y + 142, ink, TEXT_ALIGN_LEFT, TEXT_ALIGN_CENTER)
    if t.stalker then LC_CL.PapersStamp(x + W / 2, y + H / 2 + 10, "STALKER", a)
    elseif t.model then LC_CL.PapersStamp(x + W / 2, y + H / 2 + 10, "MODEL CITIZEN", a) end
    if t.from then draw.SimpleText("Shown to you by the person in front of you", "DefaultSmall", x + 14, y + H - 16, Color(70, 64, 56, 255 * a), TEXT_ALIGN_LEFT, TEXT_ALIGN_CENTER) end
end)
