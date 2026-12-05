--[[
    Living City (client): how every window looks, by who you are and where you stand
    (the owner, 10 November: "artistic overhauls of all UI items that are consistent enough across the
    gamemode while still having flavours based on the faction and context").

    One place paints every window's back, title bar, buttons and menus:
      combine    Civil Protection, the Administration, stalkers, and every Combine machine (the
                 Commissary, Civil Intake, Housing, Labor, the records terminal, her tablet): black glass,
                 thin cyan lines, cut corners
      rebel      the Resistance, and their places whoever stands there (the quartermaster, the black
                 market, the lab): rust and scrap plate, rivets, a hazard stripe
      citizen    citizens and shackled vortigaunts: a grey concrete slab, heavy and plain
      custody    whoever you are, while they question you: black, a hard light, a red bar
    and, in the same four ways of drawing: office (the Administration: the glass in ivory and red), scrap (rust
    with nobody's mark: the black market dealer; the Resistance's own rust has a yellow lambda sprayed on it),
    vort and bound (free and shackled vortigaunts: green dark, the Vortessence's glow; the shackled wear the
    Combine's line), staff and ooc (staff tools, choosing a character: plain, nobody's side).

    How it reaches everything:
      - every DFrame made while lc_ui_theme is 1 gets the "LivingCity" Derma skin (plain buttons, combo
        boxes, scroll bars and menus follow), and a frame with its own Paint has that Paint run on top
        of the themed back, with its own full-window box and title strip left out (those are what the
        theme replaces);
      - a button that paints itself keeps its own colours (they often say something: chosen, can't
        afford) and gets the look's trim over them, when it drew itself a full back;
      - right-click menus (DMenu) get the skin too;
      - a popup that isn't a DFrame asks for it: LC_CL.ThemeWindow(panel, "DPanel");
      - what's drawn straight on the screen (the F1/F2 quick menu) asks for a back:
        LC_CL.PaintThemePanel(x, y, w, h, headHeight, name).
    A window can have a look of its own, whoever is looking: LC_CL.SetTheme(panel, "custody"); or opt out:
    panel.lcNoTheme = true (the pamphlet does).

    The backs are pictures when they're there (materials/livingcity/ui/<name>.jpg, made by
    _dev/posters/ui.js, sent to players at map start); without them, flat colour.

    Setting (client): lc_ui_theme (1; 0 and every window is as it was).

    The backs move, a little (the owner, 5 December: "can we animate them slightly (very slow animation, if
    appropriate, nothing fast or crazy; keep it subtle)"): light only, never the picture or anything under the
    words. Combine glass has a faint band of light going down it every fourteen seconds and one of its six
    status ticks lit in turn; the Resistance's plate sits under a lamp that sways; the Vortessence's glow
    breathes and its three eyes with it; the custody lamp wavers; the citizen's slab has a strip light that
    hums. Setting (client): lc_ui_motion (1; 0 and they are still).
]]

LC_CL = LC_CL or {}

local cvTheme = CreateClientConVar("lc_ui_theme", "1", true, false, "Windows are drawn in your faction's style (Combine, Resistance, citizen); 0: plain, as before")

local cvMotion = CreateClientConVar("lc_ui_motion", "1", true, false, "The windows' backs move a little (a slow light, a breathing glow); 0: still")

local THEMES = {
    combine = {
        bg = Color(9, 15, 22, 248), head = Color(13, 24, 34, 255), plate = Color(20, 34, 48, 255), plateHot = Color(28, 52, 70, 255),
        line = Color(72, 200, 222, 255), dim = Color(38, 104, 120, 255), text = Color(214, 236, 242, 255), accent = Color(72, 200, 222, 255),
        tint = Color(255, 255, 255, 255), tex = "livingcity/ui/combine.jpg", label = "OVERWATCH LINK  //  SECTOR ACTIVE", style = "combine",
    },
    -- her office: the same glass, in the posters' ivory and red
    office = {
        bg = Color(10, 15, 22, 248), head = Color(22, 32, 44, 255), plate = Color(26, 38, 52, 255), plateHot = Color(40, 56, 74, 255),
        line = Color(226, 220, 200, 255), dim = Color(110, 112, 108, 255), text = Color(236, 232, 220, 255), accent = Color(194, 59, 42, 255),
        tint = Color(235, 228, 215, 255), tex = "livingcity/ui/combine.jpg", label = "OFFICE OF THE CITY ADMINISTRATOR", style = "combine",
    },
    rebel = {
        bg = Color(36, 25, 18, 248), head = Color(74, 46, 26, 255), plate = Color(62, 41, 26, 255), plateHot = Color(88, 56, 30, 255),
        line = Color(226, 138, 44, 255), dim = Color(118, 72, 36, 255), text = Color(242, 228, 206, 255), accent = Color(232, 145, 42, 255),
        tint = Color(255, 255, 255, 255), tex = "livingcity/ui/rust.jpg", label = "NO MASTERS  NO BENEFACTORS", style = "rebel",
        lambda = 150, -- (the Resistance's own: a yellow lambda sprayed over the rust, this strong of 255)
    },
    -- rust with nobody's mark on it: the black market dealer, who isn't Resistance
    scrap = {
        bg = Color(34, 26, 20, 248), head = Color(60, 44, 30, 255), plate = Color(56, 42, 30, 255), plateHot = Color(78, 56, 36, 255),
        line = Color(188, 132, 70, 255), dim = Color(104, 72, 42, 255), text = Color(238, 226, 208, 255), accent = Color(204, 140, 60, 255),
        tint = Color(215, 205, 195, 255), tex = "livingcity/ui/rust.jpg", label = "NO QUESTIONS", style = "rebel",
    },
    -- vortigaunts: green dark, the Vortessence's glow (shackled ones wear the Combine's line: bound)
    vort = {
        bg = Color(10, 22, 16, 248), head = Color(16, 40, 28, 255), plate = Color(20, 46, 32, 255), plateHot = Color(30, 70, 46, 255),
        line = Color(120, 232, 140, 255), dim = Color(44, 110, 66, 255), text = Color(222, 244, 226, 255), accent = Color(150, 240, 120, 255),
        tint = Color(255, 255, 255, 255), tex = "livingcity/ui/vort.jpg", label = "THE VORTESSENCE", style = "vort",
    },
    bound = {
        bg = Color(10, 22, 16, 248), head = Color(13, 24, 34, 255), plate = Color(20, 46, 32, 255), plateHot = Color(30, 70, 46, 255),
        line = Color(72, 200, 222, 255), dim = Color(44, 110, 66, 255), text = Color(222, 244, 226, 255), accent = Color(150, 240, 120, 255),
        tint = Color(190, 205, 200, 255), tex = "livingcity/ui/vort.jpg", label = "COLLARED.  PROPERTY OF THE COMBINE.", style = "vort",
    },
    -- out of character: staff tools, choosing a character. Plain on purpose: nobody's side
    staff = {
        bg = Color(24, 24, 26, 250), head = Color(40, 40, 44, 255), plate = Color(46, 46, 50, 255), plateHot = Color(66, 66, 72, 255),
        line = Color(236, 186, 70, 255), dim = Color(84, 84, 90, 255), text = Color(238, 238, 236, 255), accent = Color(236, 186, 70, 255),
        tint = Color(255, 255, 255, 255), tex = "", label = "STAFF  //  OUT OF CHARACTER", style = "plain",
    },
    ooc = {
        bg = Color(24, 24, 26, 250), head = Color(40, 40, 44, 255), plate = Color(46, 46, 50, 255), plateHot = Color(66, 66, 72, 255),
        line = Color(190, 190, 196, 255), dim = Color(84, 84, 90, 255), text = Color(238, 238, 236, 255), accent = Color(190, 190, 196, 255),
        tint = Color(255, 255, 255, 255), tex = "", label = "OUT OF CHARACTER", style = "plain",
    },
    citizen = {
        bg = Color(50, 52, 54, 248), head = Color(84, 87, 89, 255), plate = Color(72, 75, 77, 255), plateHot = Color(92, 96, 99, 255),
        line = Color(126, 130, 132, 255), dim = Color(34, 35, 36, 255), text = Color(228, 228, 222, 255), accent = Color(112, 140, 170, 255),
        tint = Color(255, 255, 255, 255), tex = "livingcity/ui/concrete.jpg", label = "UNION RESIDENT SERVICES", style = "citizen", form = "FORM 27-B",
    },
    custody = {
        bg = Color(5, 7, 9, 252), head = Color(124, 22, 18, 255), plate = Color(22, 26, 30, 255), plateHot = Color(44, 50, 56, 255),
        line = Color(232, 236, 240, 255), dim = Color(110, 116, 122, 255), text = Color(236, 238, 240, 255), accent = Color(206, 52, 42, 255),
        tint = Color(150, 160, 170, 255), tex = "livingcity/ui/combine.jpg", label = "DETAINED.  ANSWER.  COMPLY.", style = "custody",
    },
}
LC_CL.Themes = THEMES

local FACTION_THEME = { cp = "combine", admin = "office", stalker = "combine", resistance = "rebel", citizen = "citizen", vort = "bound" }

-- The look for you, now.
function LC_CL.ThemeName()
    local me = LocalPlayer and LocalPlayer()
    local f = IsValid(me) and me.GetNW2String and me:GetNW2String("lcf_faction", "") or ""
    -- (a free vortigaunt is of the Resistance, and of the Vortessence first)
    if f == "resistance" and me:GetNW2String("lcf_special", "") == "vortigaunt" then return "vort" end
    return FACTION_THEME[f] or "citizen"
end

function LC_CL.ThemeOn() return cvTheme:GetBool() and not LC_CL.ThemeBroken end

-- A window with a look of its own, whoever is looking ("custody", "rebel", "combine", "citizen").
function LC_CL.SetTheme(panel, name)
    if IsValid(panel) and THEMES[name] then panel.lcTheme = name end
end

-- The look a panel is drawn in: its own, else its window's, else yours.
local function ThemeOf(panel)
    local p, n = panel, 0
    while p and n < 12 do
        if type(p.lcTheme) == "string" and THEMES[p.lcTheme] then return THEMES[p.lcTheme], p.lcTheme end
        p = p.GetParent and p:GetParent() or nil
        n = n + 1
    end
    local name = LC_CL.ThemeName()
    return THEMES[name], name
end
LC_CL.ThemeOf = ThemeOf

local mats = {}
local function Mat(path)
    if mats[path] == nil then
        mats[path] = false
        if file and file.Exists and file.Exists("materials/" .. path, "GAME") then mats[path] = Material(path, "smooth") end
    end
    return mats[path]
end

if surface and surface.CreateFont then
    surface.CreateFont("LCThemeTiny", { font = "Arial", size = 11, weight = 800 })
end

local SHADE, LIGHT = Color(0, 0, 0, 120), Color(255, 255, 255, 26)
local SCAN, SCRATCH_D, SCRATCH_L = Color(255, 255, 255, 5), Color(0, 0, 0, 60), Color(255, 255, 255, 14)
local GLARE = {}
for i = 0, 9 do GLARE[i] = Color(255, 255, 255, 22 - i * 2) end

-- (everything below draws at OX, OY: 0, 0 in a panel, the corner of the box on the screen)
local OX, OY = 0, 0
local function Rect(c, x, y, w, h) surface.SetDrawColor(c.r, c.g, c.b, c.a) surface.DrawRect(OX + x, OY + y, w, h) end
local function Outline(c, x, y, w, h) surface.SetDrawColor(c.r, c.g, c.b, 255) surface.DrawOutlinedRect(OX + x, OY + y, w, h) end
local function Rivet(t, x, y)
    Rect(SHADE, x - 3, y - 2, 7, 7)
    Rect(t.dim, x - 3, y - 3, 6, 6)
    Rect(t.line, x - 2, y - 2, 2, 2)
end

-- The backs' slow motion (lc_ui_motion): 0 to 1 and back, once every `period` seconds. Still: `still`.
local function Sway(period, phase, still)
    if not cvMotion:GetBool() or not RealTime then return still or 0.5 end
    return 0.5 + 0.5 * math.sin((RealTime() / period + (phase or 0)) * math.pi * 2)
end
local function Moving() return cvMotion:GetBool() and RealTime ~= nil end
LC_CL.ThemeSway, LC_CL.ThemeMoving = Sway, Moving
local function Glow(c, a, x, y, w, h)
    if a < 1 or w < 1 or h < 1 then return end
    surface.SetDrawColor(c.r, c.g, c.b, a) surface.DrawRect(OX + x, OY + y, w, h)
end
local BAND = { 2, 4, 7, 9, 7, 4, 2 }

-- The back of a window: its picture (or flat colour), its title bar, its edges.
local function PaintBack(t, name, w, h, HEAD)
    HEAD = HEAD or 24
    local m = t.tex ~= "" and Mat(t.tex) or nil
    if m and not m:IsError() then
        surface.SetDrawColor(t.tint.r, t.tint.g, t.tint.b, 255)
        surface.SetMaterial(m)
        surface.DrawTexturedRect(OX, OY, w, h)
        if draw and draw.NoTexture then draw.NoTexture() end
    else
        Rect(t.bg, 0, 0, w, h)
    end
    Rect(t.head, 0, 0, w, HEAD)
    local wide = w >= 430
    if t.style == "combine" then
        -- thin light, cut corners, a faint scan
        for y = HEAD + 2, h - 2, 4 do Rect(SCAN, 1, y, w - 2, 1) end
        Outline(t.dim, 0, 0, w, h)
        Rect(t.line, 0, HEAD - 2, w, 2)
        Rect(t.line, 0, 0, 16, 2) Rect(t.line, 0, 0, 2, 16) Rect(t.line, w - 16, h - 2, 16, 2) Rect(t.line, w - 2, h - 16, 2, 16)
        Rect(t.line, 0, h - 2, 5, 2) Rect(t.line, w - 5, 0, 5, 2)
        for i = 0, 5 do Rect(i % 2 == 0 and t.line or t.dim, 8 + i * 7, h - 7, 5, 3) end
        if Moving() then
            -- a band of light goes down the glass, slowly, and one status tick is lit in turn
            local top = HEAD + ((RealTime() / 14) % 1) * (h - HEAD + 70) - 70
            for i, a in ipairs(BAND) do
                local y = math.floor(top + (i - 1) * 10)
                if y >= HEAD and y + 10 <= h - 2 then Glow(t.line, a, 1, y, w - 2, 10) end
            end
            Glow(LIGHT, 150, 8 + (math.floor(RealTime() / 2.5) % 6) * 7, h - 7, 5, 3)
        end
    elseif t.style == "rebel" then
        -- welded plate: a heavy edge, rivets, a hazard end to the title bar
        Rect(SHADE, 0, 0, w, 3) Rect(SHADE, 0, h - 3, w, 3) Rect(SHADE, 0, 0, 3, h) Rect(SHADE, w - 3, 0, 3, h)
        Rect(t.dim, 3, HEAD, w - 6, 1) Rect(LIGHT, 3, 3, w - 6, 1)
        Rect(t.line, 0, HEAD - 2, w, 2)
        Rect(SHADE, 3, HEAD, w - 6, 3)
        if wide and draw and draw.NoTexture and surface.DrawPoly then
            for x = w - 124, w - 108, 16 do
                draw.NoTexture()
                surface.SetDrawColor(t.accent.r, t.accent.g, t.accent.b, 230)
                surface.DrawPoly({ { x = OX + x, y = OY + HEAD - 3 }, { x = OX + x + 8, y = OY + 3 }, { x = OX + x + 14, y = OY + 3 }, { x = OX + x + 6, y = OY + HEAD - 3 } })
            end
        end
        Rivet(t, 9, HEAD + 9) Rivet(t, w - 9, HEAD + 9) Rivet(t, 9, h - 9) Rivet(t, w - 9, h - 9)
        for x = 90, w - 90, 120 do Rivet(t, x, h - 9) end
        Rect(SCRATCH_D, 20, h - 22, math.floor(w * 0.3), 1) Rect(SCRATCH_L, 40, HEAD + 16, math.floor(w * 0.22), 1)
        if Moving() then
            -- a lamp on a cord over the plate: its light sways from side to side
            local cx = w * (0.5 + (Sway(17) - 0.5) * 0.5)
            for i = 1, 5 do
                local half = w * (0.07 + i * 0.05)
                Glow(LIGHT, 3, math.max(3, math.floor(cx - half)), HEAD + 3, math.floor(math.min(w - 3, cx + half) - math.max(3, cx - half)), h - HEAD - 6)
            end
        end
        -- the Resistance's own: a yellow lambda, sprayed by hand over the plate (not on a dealer's)
        local lm = t.lambda and h - HEAD >= 90 and Mat("livingcity/ui/lambda.png") or nil
        if lm and not lm:IsError() then
            local sz = math.Clamp(h - HEAD - 30, 60, 190)
            surface.SetDrawColor(255, 255, 255, t.lambda)
            surface.SetMaterial(lm)
            surface.DrawTexturedRect(OX + w - sz - 14, OY + h - sz - 14, sz, sz)
            if draw and draw.NoTexture then draw.NoTexture() end
        end
    elseif t.style == "vort" then
        -- a glow rising from the foot, a line of light, three eyes
        -- (it breathes: the glow rises and sinks, and the eyes with it)
        local breath = Sway(8, 0, 1)
        for i = 0, 7 do Glow(t.accent, (4 + i * 4) * (0.55 + 0.45 * breath), 1, h - 34 + i * 4, w - 2, 4) end
        if Moving() then for i = 0, 5 do Glow(t.accent, (1 + i) * breath, 1, h - 58 + i * 4, w - 2, 4) end end
        Outline(t.dim, 0, 0, w, h)
        Rect(t.line, 0, HEAD - 2, w, 2)
        Rect(t.accent, 10, h - 4, w - 20, 2)
        if wide then
            local eye = 150 + 105 * breath
            Glow(t.accent, eye, w - 116, 7, 9, 9) Glow(t.accent, eye, w - 130, 10, 5, 5) Glow(t.accent, eye, w - 102, 10, 5, 5)
        end
    elseif t.style == "custody" then
        -- a hard light from above, a red bar, nothing else
        -- (the lamp wavers, slowly)
        local lamp = 0.8 + 0.2 * Sway(6, 0, 1)
        for i = 0, 9 do Glow(GLARE[i], GLARE[i].a * lamp, 0, HEAD + i * 5, w, 5) end
        Outline(t.line, 0, 0, w, h)
        Rect(t.accent, 0, HEAD, w, 2) Rect(t.accent, 0, h - 4, w, 4)
    else
        -- a slab: lighter on top, a dark foot, a form number
        Rect(LIGHT, 0, 0, w, 1) Rect(t.dim, 0, HEAD - 1, w, 1)
        Rect(t.dim, 0, h - 3, w, 3) Rect(t.dim, w - 2, 0, 2, h) Rect(LIGHT, 0, 0, 1, h)
        if Moving() then
            -- a strip light over the counter: it hums
            local hum = Sway(9)
            for i = 0, 5 do Glow(LIGHT, (6 - i) * hum, 4, HEAD + i * 6, w - 6, 6) end
        end
        Rect(t.accent, 0, HEAD, 4, h - HEAD - 3)
        if wide and t.form then draw.SimpleText(t.form, "LCThemeTiny", OX + w - 10, OY + h - 12, t.line, TEXT_ALIGN_RIGHT, TEXT_ALIGN_CENTER) end
    end
    if wide and draw and draw.SimpleText then
        draw.SimpleText(t.label, "LCThemeTiny", OX + ((t.style == "rebel" or t.style == "vort") and w - 140 or w - 112), OY + HEAD / 2, t.style == "custody" and t.text or t.line, TEXT_ALIGN_RIGHT, TEXT_ALIGN_CENTER)
    end
end

function LC_CL.PaintThemeBack(panel, w, h)
    local t, name = ThemeOf(panel)
    OX, OY = 0, 0
    PaintBack(t, name, w, h)
end

-- The same back for something drawn straight on the screen (the F1/F2 quick menu): at x, y, your look
-- unless one is named. Returns the look's colours (its line, its text) for whatever is drawn on it.
function LC_CL.PaintThemePanel(x, y, w, h, headH, name)
    name = THEMES[name] and name or LC_CL.ThemeName()
    local t = THEMES[name]
    OX, OY = x, y
    local ok, err = LC.Try(PaintBack, t, name, w, h, headH)
    OX, OY = 0, 0
    if not ok then
        LC_CL.ThemeBroken = true
        print("[Miscount] window styles are off after an error: " .. tostring(err))
    end
    return t
end

-- The look's trim on a button: what makes it this side's, whatever colour the button itself is.
local function PaintTrim(t, name, w, h, hot, off)
    if t.style == "combine" then
        Rect(off and t.dim or t.line, 0, 0, 3, h)
        if hot and not off then Outline(t.line, 0, 0, w, h) end
    elseif t.style == "rebel" then
        Rect(LIGHT, 0, 0, w, 1) Rect(SHADE, 0, h - 2, w, 2)
        Rect(t.dim, 4, math.floor(h / 2) - 1, 3, 3) Rect(t.dim, w - 7, math.floor(h / 2) - 1, 3, 3)
        if hot and not off then Outline(t.line, 0, 0, w, h) end
    elseif t.style == "vort" then
        Rect(off and t.dim or t.accent, 0, h - 2, w, 2)
        if hot and not off then Outline(t.line, 0, 0, w, h) end
    elseif t.style == "custody" then
        Outline(t.dim, 0, 0, w, h)
        if hot and not off then Rect(t.accent, 0, h - 2, w, 2) end
    else
        Rect(t.dim, 0, h - 2, w, 2) Rect(LIGHT, 0, 0, w, 1)
        if hot and not off then Rect(t.accent, 0, 0, 3, h) end
    end
end

local function State(panel)
    local hot = panel.Hovered == true or (panel.IsHovered and panel:IsHovered() == true)
    local down = panel.Depressed == true or (panel.IsDown and panel:IsDown() == true)
    local off = panel.GetDisabled and panel:GetDisabled() == true
    return hot, down, off
end

-- An ordinary button, a combo box: a plate in the window's look.
local function PaintPlate(panel, w, h)
    local t, name = ThemeOf(panel)
    local hot, down, off = State(panel)
    OX, OY = 0, 0
    Rect((hot and not off) and t.plateHot or t.plate, 0, 0, w, h)
    PaintTrim(t, name, w, h, hot, off)
    if down and not off then Rect(Color(t.accent.r, t.accent.g, t.accent.b, 70), 0, 0, w, h) end
    if off then Rect(Color(0, 0, 0, 110), 0, 0, w, h) end
    -- (its words stay readable on the dark plate, whatever the skin's own colours say)
    if panel.SetTextStyleColor then panel:SetTextStyleColor(off and t.dim or t.text) end
end

------------------------------------------------------------------------
-- The Derma skin: the default one, with windows, buttons, combo boxes, scroll bars and menus repainted
------------------------------------------------------------------------

local function DefineSkin()
    if not (derma and derma.DefineSkin and derma.GetNamedSkin and table.Copy) then return false end
    local base = derma.GetNamedSkin("Default")
    if not base then return false end
    local SKIN = table.Copy(base)
    SKIN.PrintName = "Miscount"
    SKIN.Author = "Miscount"
    SKIN.Colours = SKIN.Colours or {}
    local light, dim = Color(232, 230, 222, 255), Color(150, 150, 146, 255)
    SKIN.Colours.Button = { Normal = light, Hover = Color(255, 255, 255, 255), Down = Color(255, 255, 255, 255), Disabled = dim }
    SKIN.Colours.Window = { TitleActive = light, TitleInactive = dim }
    function SKIN:PaintFrame(panel, w, h) LC_CL.PaintThemeBack(panel, w, h) end
    function SKIN:PaintButton(panel, w, h)
        if panel.m_bBackground == false then return end
        PaintPlate(panel, w, h)
    end
    function SKIN:PaintComboBox(panel, w, h) PaintPlate(panel, w, h) end
    function SKIN:PaintVScrollBar(panel, w, h) local t = ThemeOf(panel) OX, OY = 0, 0 Rect(Color(0, 0, 0, 90), 0, 0, w, h) Rect(t.dim, 0, 0, 1, h) end
    function SKIN:PaintScrollBarGrip(panel, w, h) local t = ThemeOf(panel) OX, OY = 0, 0 Rect(t.plateHot, 1, 0, w - 2, h) Rect(t.line, 1, 0, w - 2, 2) end
    function SKIN:PaintButtonUp(panel, w, h) local t = ThemeOf(panel) OX, OY = 0, 0 Rect(t.plate, 0, 0, w, h) Rect(t.line, math.floor(w / 2) - 3, math.floor(h / 2), 6, 2) end
    function SKIN:PaintButtonDown(panel, w, h) local t = ThemeOf(panel) OX, OY = 0, 0 Rect(t.plate, 0, 0, w, h) Rect(t.line, math.floor(w / 2) - 3, math.floor(h / 2) - 1, 6, 2) end
    -- menus (right-click, a combo box's list): a plate, the row under the cursor lit
    function SKIN:PaintMenu(panel, w, h)
        local t, name = ThemeOf(panel)
        OX, OY = 0, 0
        Rect(t.bg, 0, 0, w, h)
        Outline(t.style == "citizen" and t.line or t.dim, 0, 0, w, h)
        Rect(t.line, 0, 0, w, t.style == "rebel" and 2 or 1)
    end
    function SKIN:PaintMenuOption(panel, w, h)
        local t = ThemeOf(panel)
        OX, OY = 0, 0
        local hot = panel.Hovered == true or panel.Highlight == true
        if panel.m_bBackground ~= false and hot then Rect(t.plateHot, 1, 0, w - 2, h) Rect(t.line, 1, 0, 3, h) end
        if panel.GetChecked and panel:GetChecked() == true then Rect(t.line, 8, math.floor(h / 2) - 3, 6, 6) end
        if panel.SetTextStyleColor then panel:SetTextStyleColor(t.text) end
    end
    function SKIN:PaintMenuSpacer(panel, w, h) local t = ThemeOf(panel) OX, OY = 0, 0 Rect(t.dim, 0, 0, w, h) end
    derma.DefineSkin("LivingCity", "Miscount: windows in your faction's style", SKIN)
    return true
end
local skinOK = DefineSkin()
LC_CL.ThemeSkin = skinOK

------------------------------------------------------------------------
-- Windows that paint themselves: their Paint runs over the themed back, minus its own back and title strip
------------------------------------------------------------------------

local function Themed(old)
    return function(self, w, h)
        if not LC_CL.ThemeOn() or self.lcNoTheme == true then return old(self, w, h) end
        local okB, errB = LC.Try(LC_CL.PaintThemeBack, self, w, h)
        if not okB then
            LC_CL.ThemeBroken = true
            print("[Miscount] window styles are off after an error: " .. tostring(errB))
            return old(self, w, h)
        end
        -- (their own full-window box and title strip are what the theme stands in for: skip just those)
        local rb, rbx, dr = draw.RoundedBox, draw.RoundedBoxEx, surface.DrawRect
        local function Back(x, y, bw, bh)
            return x == 0 and y == 0 and bw and bh and bw >= w - 1 and (bh >= h - 1 or (bh >= 18 and bh <= 30))
        end
        draw.RoundedBox = function(r, x, y, bw, bh, ...) if Back(x, y, bw, bh) then return end return rb(r, x, y, bw, bh, ...) end
        draw.RoundedBoxEx = function(r, x, y, bw, bh, ...) if Back(x, y, bw, bh) then return end return rbx(r, x, y, bw, bh, ...) end
        surface.DrawRect = function(x, y, bw, bh) if Back(x, y, bw, bh) then return end return dr(x, y, bw, bh) end
        local ok, res = LC.Try(old, self, w, h)
        draw.RoundedBox, draw.RoundedBoxEx, surface.DrawRect = rb, rbx, dr
        if not ok then
            self.Paint = old -- (it paints itself as it always did, and says why if it still can't)
            return
        end
        return res
    end
end
LC_CL.ThemedPaint = Themed

-- A button that paints itself: it keeps its own colours, and gets the trim over them when it drew itself
-- a full back (one that draws nothing, a click area over a picture, is left alone).
local seen = { w = 0, h = 0, hit = false, rb = nil, rbx = nil, dr = nil }
local function SeenBack(x, y, bw, bh) if x == 0 and y == 0 and bw and bh and bw >= seen.w - 1 and bh >= seen.h - 1 then seen.hit = true end end
local function SeeRB(r, x, y, bw, bh, ...) SeenBack(x, y, bw, bh) return seen.rb(r, x, y, bw, bh, ...) end
local function SeeRBX(r, x, y, bw, bh, ...) SeenBack(x, y, bw, bh) return seen.rbx(r, x, y, bw, bh, ...) end
local function SeeDR(x, y, bw, bh) SeenBack(x, y, bw, bh) return seen.dr(x, y, bw, bh) end
local function Trimmed(old)
    return function(self, w, h)
        if not LC_CL.ThemeOn() or w < 40 or h < 16 then return old(self, w, h) end
        seen.w, seen.h, seen.hit = w, h, false
        seen.rb, seen.rbx, seen.dr = draw.RoundedBox, draw.RoundedBoxEx, surface.DrawRect
        draw.RoundedBox, draw.RoundedBoxEx, surface.DrawRect = SeeRB, SeeRBX, SeeDR
        local ok, res = LC.Try(old, self, w, h)
        draw.RoundedBox, draw.RoundedBoxEx, surface.DrawRect = seen.rb, seen.rbx, seen.dr
        if not ok then self.Paint = old return end
        if seen.hit then
            local t, name = ThemeOf(self)
            local hot, _, off = State(self)
            OX, OY = 0, 0
            if not LC.Try(PaintTrim, t, name, w, h, hot, off) then LC_CL.ThemeBroken = true end
        end
        return res
    end
end
LC_CL.TrimmedPaint = Trimmed

local function OwnPaint(p, class)
    local own = p.GetTable and rawget(p:GetTable(), "Paint") or nil
    local cls = vgui.GetControlTable and vgui.GetControlTable(class) or nil
    if own and not (cls and own == cls.Paint) then return own end
end

-- A new window (a DFrame by itself; any other popup when asked): the skin now, and (a moment later,
-- once whoever made it has set it up) its Paint wrapped.
function LC_CL.ThemeWindow(p, class)
    if not IsValid(p) or p.lcThemeSet == true then return end
    p.lcThemeSet = true
    if skinOK and p.SetSkin then p:SetSkin("LivingCity") end
    timer.Simple(0, function()
        if not IsValid(p) or p.lcNoTheme == true then
            if IsValid(p) and p.lcNoTheme == true and p.SetSkin then p:SetSkin("Default") end
            return
        end
        -- (only a Paint of its own: the plain one already goes through the skin)
        local own = OwnPaint(p, class or "DFrame")
        if own then p.Paint = Themed(own) end
    end)
end

-- Is this panel inside a styled window?
local function InThemed(p)
    local n = 0
    p = p.GetParent and p:GetParent() or nil
    while p and n < 12 do
        if p.lcThemeSet == true then return p.lcNoTheme ~= true end
        p = p.GetParent and p:GetParent() or nil
        n = n + 1
    end
    return false
end

-- Buttons made this frame wait here until whoever made them has set them up (one look next frame, not a timer each).
local waiting = {}
hook.Add("Think", "LivingCityThemeButtons", function()
    if #waiting == 0 then return end
    local list = waiting
    waiting = {}
    for _, p in ipairs(list) do
        if IsValid(p) and p.lcTrimSet ~= true then
            p.lcTrimSet = true
            local ok, own = LC.Try(OwnPaint, p, "DButton")
            if ok and own and InThemed(p) then p.Paint = Trimmed(own) end
        end
    end
end)

if vgui and vgui.Create and not LC_CL.ThemeCreateWas then
    local create = vgui.Create
    LC_CL.ThemeCreateWas = create
    vgui.Create = function(class, ...)
        local p = create(class, ...)
        if p and cvTheme:GetBool() and not LC_CL.ThemeBroken then
            if class == "DFrame" then
                if not LC.Try(LC_CL.ThemeWindow, p) then LC_CL.ThemeBroken = true end
            elseif class == "DButton" then
                waiting[#waiting + 1] = p
            elseif class == "DMenu" and skinOK and p.SetSkin then
                p:SetSkin("LivingCity")
            end
        end
        return p
    end
end

------------------------------------------------------------------------
-- The HUD: every dark panel drawn on the screen is your side's plate (the owner, 10 November: "do all of
-- these"). The HUD is drawn by about forty files, each with its own dark box behind its words; rather than
-- touch them all, the box itself is restyled while the HUD is being painted (between HUDPaintBackground and
-- PostDrawHUD): a draw.RoundedBox that is dark, not tiny and not the whole screen is filled in your look's
-- colour at the same fade, with its trim. Bars, coloured edges, fills and full-screen fades are left as
-- they are. Outside the HUD (windows, the world) nothing changes here.
------------------------------------------------------------------------

local inHUD = false
hook.Add("HUDPaintBackground", "LivingCityThemeHUD", function() inHUD = cvTheme:GetBool() and not LC_CL.ThemeBroken end)
hook.Add("PostDrawHUD", "LivingCityThemeHUD", function() inHUD = false end)
hook.Add("PreRender", "LivingCityThemeHUD", function() inHUD = false end)
function LC_CL.ThemeInHUD() return inHUD end

-- Is this box a panel's back? (dark, see-through or solid, a fair size, not most of the screen)
local function HudBack(w, h, col)
    if type(col) ~= "table" or type(w) ~= "number" or type(h) ~= "number" then return false end
    local r, g, b, a = col.r, col.g, col.b, col.a or 255
    if type(r) ~= "number" or r > 60 or g > 60 or b > 64 or a < 40 then return false end
    if w < 100 or h < 20 then return false end
    local sw = ScrW and ScrW() or 1920
    local sh = ScrH and ScrH() or 1080
    if type(sw) ~= "number" or type(sh) ~= "number" then return false end
    return w * h < sw * sh * 0.35
end

local function HudPlate(x, y, w, h, a)
    local name = LC_CL.ThemeName()
    local t = THEMES[name]
    local k = a / 255
    surface.SetDrawColor(t.bg.r, t.bg.g, t.bg.b, a)
    surface.DrawRect(x, y, w, h)
    if t.style == "combine" then
        surface.SetDrawColor(t.line.r, t.line.g, t.line.b, 220 * k)
        surface.DrawRect(x, y, w, 1)
        surface.DrawRect(x, y, 2, 9) surface.DrawRect(x, y, 9, 2)
        surface.DrawRect(x + w - 9, y + h - 2, 9, 2) surface.DrawRect(x + w - 2, y + h - 9, 2, 9)
        surface.SetDrawColor(t.dim.r, t.dim.g, t.dim.b, 200 * k)
        surface.DrawRect(x, y + h - 1, w - 9, 1)
    elseif t.style == "vort" then
        surface.SetDrawColor(t.line.r, t.line.g, t.line.b, 200 * k)
        surface.DrawRect(x, y, w, 1)
        surface.SetDrawColor(t.accent.r, t.accent.g, t.accent.b, 150 * k)
        surface.DrawRect(x + 6, y + h - 2, w - 12, 2)
    elseif t.style == "rebel" then
        surface.SetDrawColor(t.line.r, t.line.g, t.line.b, 200 * k)
        surface.DrawRect(x, y, w, 2)
        surface.SetDrawColor(0, 0, 0, 120 * k)
        surface.DrawRect(x, y + h - 2, w, 2)
        if w >= 160 and h >= 28 then
            surface.SetDrawColor(t.dim.r, t.dim.g, t.dim.b, 255 * k)
            surface.DrawRect(x + w - 8, y + 6, 4, 4) surface.DrawRect(x + w - 8, y + h - 10, 4, 4)
        end
    else
        surface.SetDrawColor(255, 255, 255, 26 * k)
        surface.DrawRect(x, y, w, 1)
        surface.SetDrawColor(t.dim.r, t.dim.g, t.dim.b, 255 * k)
        surface.DrawRect(x, y + h - 2, w, 2)
        surface.SetDrawColor(t.accent.r, t.accent.g, t.accent.b, 200 * k)
        surface.DrawRect(x + w - 3, y, 3, h - 2)
    end
end

if draw and draw.RoundedBox and not LC_CL.ThemeBoxWas then
    local rb, rbx = draw.RoundedBox, draw.RoundedBoxEx
    LC_CL.ThemeBoxWas = rb
    draw.RoundedBox = function(r, x, y, w, h, col, ...)
        if inHUD and HudBack(w, h, col) then return HudPlate(x, y, w, h, col.a or 255) end
        return rb(r, x, y, w, h, col, ...)
    end
    if rbx then
        draw.RoundedBoxEx = function(r, x, y, w, h, col, ...)
            if inHUD and HudBack(w, h, col) then return HudPlate(x, y, w, h, col.a or 255) end
            return rbx(r, x, y, w, h, col, ...)
        end
    end
end
