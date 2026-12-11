-- Forever Turn/Strafe: keeps the turn/strafe key style the player chose. The client's returning-player check
-- (Blizzard_RPE_TurnStrafe, C_KeyBindings.UpdateTurnStrafeBindingsForCharacter) sets the keys back to Enhanced after a
-- loading screen. The choice is remembered when it is made (the Classic/Enhanced buttons in Options and in the client's
-- popup both call C_KeyBindings.SetTurnStrafeStyle) and put back after each loading screen and binding update. Keys bound
-- by hand (style Custom) are left alone. Account-wide.

local LEGACY, MODERN, CUSTOM = 1, 0, 2
if Enum and Enum.TurnStrafeStyle then
    LEGACY, MODERN, CUSTOM = Enum.TurnStrafeStyle.Legacy, Enum.TurnStrafeStyle.Modern, Enum.TurnStrafeStyle.Custom
end
local NAMES = { [LEGACY] = "Classic", [MODERN] = "Enhanced", [CUSTOM] = "custom" }

local function Print(text)
    DEFAULT_CHAT_FRAME:AddMessage("|cff69ccf0Turn/Strafe:|r " .. text)
end

local function Current()
    local ok, style = pcall(C_KeyBindings.GetTurnStrafeStyle)
    return ok and style or nil
end

local restoring = false     -- our own SetTurnStrafeStyle call: not a new choice
local pending = false

local function Restore()
    pending = false
    local wanted = ForeverTurnStrafeDB and ForeverTurnStrafeDB.style
    local style = Current()
    if wanted == nil or style == nil or style == wanted or style == CUSTOM then return end
    if InCombatLockdown() then
        -- bindings cannot change in combat: once it ends
        pending = true
        return
    end
    restoring = true
    pcall(C_KeyBindings.SetTurnStrafeStyle, wanted)
    pcall(SaveBindings, GetCurrentBindingSet())
    restoring = false
    Print(("the client switched your turn/strafe keys to %s; set back to %s."):format(NAMES[style] or "?", NAMES[wanted] or "?"))
end

local function RestoreSoon()
    -- after the client's own check has run (it waits for PLAYER_ENTERING_WORLD, VARIABLES_LOADED and BINDINGS_LOADED)
    C_Timer.After(2, Restore)
end

hooksecurefunc(C_KeyBindings, "SetTurnStrafeStyle", function(style)
    if restoring or (style ~= LEGACY and style ~= MODERN) then return end
    ForeverTurnStrafeDB = ForeverTurnStrafeDB or {}
    if ForeverTurnStrafeDB.style ~= style then
        ForeverTurnStrafeDB.style = style
        Print(("remembering %s turn/strafe keys."):format(NAMES[style]))
    end
end)

local frame = CreateFrame("Frame")
frame:RegisterEvent("ADDON_LOADED")
frame:RegisterEvent("PLAYER_ENTERING_WORLD")
frame:RegisterEvent("UPDATE_BINDINGS")
frame:RegisterEvent("PLAYER_REGEN_ENABLED")
frame:SetScript("OnEvent", function(_, event, arg)
    if event == "ADDON_LOADED" then
        if arg == "ForeverTurnStrafe" then ForeverTurnStrafeDB = ForeverTurnStrafeDB or {} end
    elseif event == "PLAYER_REGEN_ENABLED" then
        if pending then Restore() end
    elseif not restoring then
        RestoreSoon()
    end
end)

SLASH_FOREVERTURNSTRAFE1 = "/turnstrafe"
SlashCmdList.FOREVERTURNSTRAFE = function(msg)
    msg = strlower(strtrim(msg or ""))
    ForeverTurnStrafeDB = ForeverTurnStrafeDB or {}
    if msg == "classic" or msg == "enhanced" then
        local style = msg == "classic" and LEGACY or MODERN
        if InCombatLockdown() then Print("not in combat.") return end
        C_KeyBindings.SetTurnStrafeStyle(style)     -- the hook remembers it
        SaveBindings(GetCurrentBindingSet())
    elseif msg == "off" then
        ForeverTurnStrafeDB.style = nil
        Print("no longer keeping a turn/strafe style.")
    else
        local wanted = ForeverTurnStrafeDB.style
        Print(("keys now: %s; kept: %s. /turnstrafe classic | enhanced | off"):format(NAMES[Current()] or "?",
            wanted and NAMES[wanted] or "nothing yet (choose Classic or Enhanced in Options, or /turnstrafe classic)"))
    end
end
