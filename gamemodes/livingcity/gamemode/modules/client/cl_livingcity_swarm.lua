--[[
    Living City: the Swarm, as you see it (sv_livingcity_swarm.lua). No words anywhere:

      the essence in the nest brightens while it is harvested (the server says how far: its lc_swarm_glow);
      whoever carries the extract glows with it (lc_swarm_carry), and so does the essence in a vortigaunt's hands;
      freed vortigaunts at the ritual stand in a purple light (lc_swarm_chant), as Episode Two's turn blue;
      the city falling to the swarm: the ground shakes and rumbles for everyone (lc_swarm_fall);
      the suppression core's heartbeat, while it runs: a low, deep thud now and then, barely felt (lc_core_thud,
      sv_livingcity_swarmcore.lua). When it stops, so does the thud: the silence is the message.
    (The dropped extract lights itself: entities/lc_swarm_extract.lua.)
]]

LC_CL = LC_CL or {}
LC_CL.Swarm = LC_CL.Swarm or {}
local SW = LC_CL.Swarm

local glow = Material("sprites/light_glow02_add")
local GLOW, PURPLE = Color(190, 255, 140), Color(175, 90, 255)

-- What glows now: { pos, col, size (of the light), sprite (its size), id }.
function SW.Glowing()
    local out = {}
    local ess = GetGlobal2Entity("lc_swarm_essence", NULL)
    if IsValid(ess) then
        local f = ess:GetNW2Float("lc_swarm_glow", 0)
        if f > 0 then out[#out + 1] = { pos = ess:GetPos(), col = GLOW, size = 120 + 380 * f, sprite = 30 + 120 * f, id = ess:EntIndex() } end
    end
    local hand = GetGlobal2Entity("lc_swarm_inhand", NULL)
    if IsValid(hand) then out[#out + 1] = { pos = hand:GetPos(), col = GLOW, size = 150, sprite = 26, id = hand:EntIndex() } end
    for _, p in ipairs(player.GetAll()) do
        if IsValid(p) and p:Alive() then
            if p:GetNW2Bool("lc_swarm_carry", false) then
                out[#out + 1] = { pos = p:GetPos() + Vector(0, 0, 40), col = GLOW, size = 190, sprite = 0, id = p:EntIndex() }
            end
            if p:GetNW2Bool("lc_swarm_chant", false) then
                out[#out + 1] = { pos = p:GetPos() + Vector(0, 0, 50), col = PURPLE, size = 220, sprite = 70, id = p:EntIndex() + 4096 }
            end
        end
    end
    for _, v in ipairs(ents.FindByClass and ents.FindByClass("npc_vortigaunt") or {}) do
        if IsValid(v) and v:GetNW2Bool("lc_swarm_chant", false) then
            out[#out + 1] = { pos = v:GetPos() + Vector(0, 0, 50), col = PURPLE, size = 240, sprite = 80, id = v:EntIndex() + 4096 }
        end
    end
    return out
end

hook.Add("Think", "LivingCitySwarm", function()
    if not DynamicLight then return end
    for _, g in ipairs(SW.Glowing()) do
        local d = DynamicLight(g.id)
        if d then
            d.pos = g.pos
            d.r, d.g, d.b = g.col.r, g.col.g, g.col.b
            d.brightness = 2
            d.Decay = 800
            d.Size = g.size
            d.DieTime = CurTime() + 0.25
        end
    end
end)

hook.Add("PostDrawTranslucentRenderables", "LivingCitySwarm", function(_, sky)
    if sky or not render then return end
    local list = SW.Glowing()
    if #list == 0 then return end
    render.SetMaterial(glow)
    local pulse = 1 + 0.12 * math.sin(CurTime() * 4)
    for _, g in ipairs(list) do
        if g.sprite > 0 then render.DrawSprite(g.pos, g.sprite * pulse, g.sprite * pulse, g.col) end
    end
end)

-- The city falls to the swarm: a long shake and the ground's rumble, nothing written.
function SW.Fall()
    if util and util.ScreenShake and IsValid(LocalPlayer()) then util.ScreenShake(LocalPlayer():GetPos(), 6, 3, 6, 5000) end
    if surface and surface.PlaySound then
        surface.PlaySound("ambient/atmosphere/thunder" .. math.random(1, 4) .. ".wav")
        timer.Simple(1.5, function() if surface and surface.PlaySound then surface.PlaySound("ambient/atmosphere/thunder" .. math.random(1, 4) .. ".wav") end end)
    end
    SW.fellAt = CurTime()
end
net.Receive("lc_swarm_fall", function() LC.Try(SW.Fall) end)

-- The suppression core's heartbeat (the server sends it every 4 to 6 seconds to whoever is in the city): the thumper's
-- own thud an octave down, quiet, and the faintest shake. Subtle on purpose: it should never annoy.
SW.THUD = { snd = "ambient/machines/thumper_hit.wav", pitch = { 46, 52 }, vol = 0.25, shake = 0.5 }
function SW.Thud()
    local me = LocalPlayer()
    if not IsValid(me) then return end
    local at = me:GetPos()
    if sound and sound.Play then sound.Play(SW.THUD.snd, at, 75, math.random(SW.THUD.pitch[1], SW.THUD.pitch[2]), SW.THUD.vol) end
    if util and util.ScreenShake then util.ScreenShake(at, SW.THUD.shake, 3, 0.8, 64) end
    SW.thudAt = CurTime()
end
net.Receive("lc_core_thud", function() LC.Try(SW.Thud) end)

-- The reactor's own sound (the owner, 30 November: "the EP1 reactor core had it's own sounds so idk why you didn't
-- just copy those over from EP1?"): Episode One's core loops by Valve's own names, the stable one while the core runs,
-- the unstable one while it is stopped. Played here and not by the map: a looping ambient_generic is never heard by
-- whoever joins after it started, and one that names a sound script ignores the map's own reach (the script's is the
-- whole city). The server says how the core stands (lc_core: 1 runs, 2 stopped) and what it sounds from (lc_core_src).
-- Each: Valve's name, and a wave file every Garry's Mod has for a game that does not know the name.
SW.CORE_LOOP = { [1] = { "citadel_ep01.Core_Stable_Loop", "ambient/levels/canals/generator_ambience_loop1.wav" },
    [2] = { "citadel_ep01.Core_Unstable_Loop", "ambient/energy/electric_loop.wav" }, level = 80, vol = 0.6, reach = 2200, fade = 1.5 }
function SW.CoreLoop()
    if not (CreateSound and GetGlobal2Int and GetGlobal2Entity) then return end
    local me, C = LocalPlayer(), SW.CORE_LOOP
    local st, src = GetGlobal2Int("lc_core", 0), GetGlobal2Entity("lc_core_src")
    local near = IsValid(me) and IsValid(src) and me:GetPos():DistToSqr(src:GetPos()) <= C.reach * C.reach
    local want = near and C[st] or nil
    local cur = SW.coreLoop
    if cur and (cur.st ~= (want and st) or cur.src ~= src) then
        cur.patch:FadeOut(C.fade)
        SW.coreLoop, cur = nil, nil
    end
    if want and not cur then
        local name = (sound and sound.GetProperties and sound.GetProperties(want[1])) and want[1] or want[2]
        local patch = CreateSound(src, name)
        if not patch then return end
        if patch.SetSoundLevel then patch:SetSoundLevel(C.level) end
        patch:PlayEx(C.vol, 100)
        SW.coreLoop = { st = st, src = src, patch = patch, name = name }
    end
end
if timer and timer.Create then timer.Create("LivingCitySwarmCoreLoop", 1, 0, function() LC.Try(SW.CoreLoop) end) end
