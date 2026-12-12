-- The stance bar, by class. The client's stance bar lists every form the character knows on ten buttons: the class
-- stances themselves and, for each learned class, its stances, auras and forms. A warrior with a few class stances ran past
-- the ten. This hides the client's buttons and shows two bars where its stance bar is (so Edit Mode still moves them):
--   * the forms of the class the character fights as now (its own class's out of a class stance; a spell of no class
--     shows always), with the client's stance bar keys (SHAPESHIFTBUTTON1-10)
--   * the class stance switches: the real class (leaves the active stance) and each learned stance
-- Buttons are secure (a spell cast on a click); which ones show changes only out of combat, as class stances do.
-- /stance bar off gives the client's bar back.
local _, ns = ...

local SIZE, GAP, BAR_GAP = 30, 4, 14
local VISIBILITY = "[vehicleui][possessbar][overridebar][petbattle] hide; show"

local hidden = CreateFrame("Frame")
hidden:Hide()

local forms = CreateFrame("Frame", "ForeverStancesFormBar", UIParent)
forms:SetSize(SIZE, SIZE)
local switches = CreateFrame("Frame", "ForeverStancesSwitchBar", UIParent)
switches:SetSize(SIZE, SIZE)
-- clicks a stance key whose button is not shown (so it does not cast the client's hidden form of that index)
local noop = CreateFrame("Button", "ForeverStancesNoopButton", UIParent)

local formButtons, switchButtons = {}, {}

local function NewButton(parent, name)
    local b = CreateFrame("CheckButton", name, parent, "SecureActionButtonTemplate")
    b:SetSize(SIZE, SIZE)
    b:RegisterForClicks("AnyUp", "AnyDown")
    b.icon = b:CreateTexture(nil, "BACKGROUND")
    b.icon:SetAllPoints()
    b.icon:SetTexCoord(0.07, 0.93, 0.07, 0.93)
    b.border = b:CreateTexture(nil, "BACKGROUND", nil, -1)
    b.border:SetPoint("TOPLEFT", -1, 1)
    b.border:SetPoint("BOTTOMRIGHT", 1, -1)
    b.border:SetColorTexture(0, 0, 0, 0.9)
    b:SetCheckedTexture("Interface\\Buttons\\CheckButtonHilight")
    b:GetCheckedTexture():SetBlendMode("ADD")
    b:SetHighlightTexture("Interface\\Buttons\\ButtonHilight-Square", "ADD")
    b:SetPushedTexture("Interface\\Buttons\\UI-Quickslot-Depress")
    b.cooldown = CreateFrame("Cooldown", nil, b, "CooldownFrameTemplate")
    b.cooldown:SetAllPoints(b.icon)
    b.hotkey = b:CreateFontString(nil, "OVERLAY", "NumberFontNormalSmallGray")
    b.hotkey:SetPoint("TOPRIGHT", -1, -2)
    b:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
        if self.spellID then
            GameTooltip:SetSpellByID(self.spellID)
        elseif self.tipTitle then
            GameTooltip:SetText(self.tipTitle, 1, 0.82, 0)
            if self.tipLine then GameTooltip:AddLine(self.tipLine, 1, 1, 1, true) end
        end
        GameTooltip:Show()
    end)
    b:SetScript("OnLeave", GameTooltip_Hide)
    -- a click toggles a CheckButton's look; the next refresh sets what is really active
    b:HookScript("OnClick", function() C_Timer.After(0, ns.RefreshFormBar) end)
    return b
end

local function Enabled()
    return not (ns.db and ns.db.clientStanceBar)
end

-- the class whose forms show: the active class stance's, else the real class's (nil before the server has said)
local function CurrentClass()
    if not ns.state.realClass then return nil end
    local active = ns.auraStance or ns.state.active or 0
    return active ~= 0 and active or ns.state.realClass
end

local function IsStanceSpell(spellID)
    return spellID >= ns.FIRST_STANCE_SPELL and spellID < ns.FIRST_STANCE_SPELL + #ns.CLASSES
end

local function Plain(value)
    return not (issecretvalue and issecretvalue(value))
end

-- the client's form list now: { {index, spellID, texture, active, castable}, ... }. A value the client hides from addons
-- (in combat) leaves that form out: its button keeps how it looked.
local function ClientForms()
    local list = {}
    local count = GetNumShapeshiftForms() or 0
    if not Plain(count) then return list end
    for i = 1, count do
        local texture, isActive, isCastable, spellID = GetShapeshiftFormInfo(i)
        if spellID and Plain(spellID) and Plain(texture) and Plain(isActive) and Plain(isCastable) then
            table.insert(list, { index = i, spellID = spellID, texture = texture, active = isActive, castable = isCastable })
        end
    end
    return list
end

-- the forms to show: the current class's and those of no class, never the class stances (they are the switches)
local function ShownForms()
    local current = CurrentClass()
    local shown = {}
    for _, form in ipairs(ClientForms()) do
        local spellClass = ns.SpellClasses[form.spellID]
        if not IsStanceSpell(form.spellID) and (spellClass == nil or current == nil or spellClass == current) then
            table.insert(shown, form)
        end
    end
    return shown
end

local function StanceName(classId)
    local spell = ns.StanceSpell(classId)
    local name = spell and C_Spell and C_Spell.GetSpellName and C_Spell.GetSpellName(spell)
    return name or (ns.ClassName(classId) .. " Stance")
end

local function BindingText(key)
    if not key then return "" end
    local ok, text = pcall(GetBindingText, key, true)
    return ok and text or key
end

-- the client's own stance buttons: out of sight (their parent hidden) while this bar is on, back otherwise
local function SetClientButtonsHidden(hide)
    if not (StanceBar and StanceBar.actionButtons) then return end
    for _, button in pairs(StanceBar.actionButtons) do
        button:SetParent(hide and hidden or StanceBar)
    end
end

-- which buttons show, their spells, places and keys: protected, so only out of combat
local function Layout()
    if not Enabled() then
        SetClientButtonsHidden(false)
        ClearOverrideBindings(forms)
        UnregisterStateDriver(forms, "visibility")
        UnregisterStateDriver(switches, "visibility")
        forms:Hide()
        switches:Hide()
        return
    end
    SetClientButtonsHidden(true)
    -- shown where the client shows its stance bar (not in vehicles, possess and override bars, pet battles)
    RegisterStateDriver(forms, "visibility", VISIBILITY)
    RegisterStateDriver(switches, "visibility", VISIBILITY)

    local shown = ShownForms()
    ClearOverrideBindings(forms)
    for i, form in ipairs(shown) do
        local b = formButtons[i] or NewButton(forms, "ForeverStancesFormButton" .. i)
        formButtons[i] = b
        b.spellID = form.spellID
        b.hotkey:SetText("")
        b:SetAttribute("type", "spell")
        b:SetAttribute("spell", form.spellID)
        b:ClearAllPoints()
        b:SetPoint("BOTTOMLEFT", forms, "BOTTOMLEFT", (i - 1) * (SIZE + GAP), 0)
        b:Show()
    end
    for i = #shown + 1, #formButtons do formButtons[i]:Hide() end
    -- the stance bar keys: the Nth key clicks the Nth form shown here, the rest click nothing
    for i = 1, 10 do
        local target = i <= #shown and formButtons[i]:GetName() or noop:GetName()
        for _, key in ipairs({ GetBindingKey("SHAPESHIFTBUTTON" .. i) }) do
            SetOverrideBindingClick(forms, false, key, target)
            if i <= #shown then formButtons[i].hotkey:SetText(BindingText(key)) end
        end
    end
    forms:SetWidth(math.max(#shown, 1) * (SIZE + GAP) - GAP)
    forms:ClearAllPoints()
    if StanceBar then
        forms:SetPoint("BOTTOMLEFT", StanceBar, "BOTTOMLEFT")
        -- above the client's stance bar: it takes the mouse (for Edit Mode) over its whole width, at a fixed level 70
        for _, bar in ipairs({ forms, switches }) do
            bar:SetFrameStrata(StanceBar:GetFrameStrata())
            bar:SetFrameLevel(StanceBar:GetFrameLevel() + 10)
        end
    else
        forms:SetPoint("BOTTOM", UIParent, "BOTTOM", -200, 130)
    end

    local list = {}
    if ns.state.known and #ns.state.learned > 0 then
        table.insert(list, 0)
        for _, classId in ipairs(ns.state.learned) do table.insert(list, classId) end
    end
    local active = ns.auraStance or ns.state.active or 0
    for i, classId in ipairs(list) do
        local b = switchButtons[i] or NewButton(switches, "ForeverStancesSwitchButton" .. i)
        switchButtons[i] = b
        b.classId = classId
        b.icon:SetTexture(ns.ClassIcon(classId == 0 and ns.state.realClass or classId))
        if classId == 0 then
            b.spellID = nil
            b.tipTitle = ns.ClassName(ns.state.realClass)
            b.tipLine = "Fight as your own class: leaves the active class stance."
            if active ~= 0 then
                b:SetAttribute("type", "macro")
                b:SetAttribute("macrotext", "/cancelaura " .. StanceName(active))
            else
                b:SetAttribute("type", nil)
            end
        else
            b.spellID = ns.StanceSpell(classId)
            b:SetAttribute("type", "spell")
            b:SetAttribute("spell", b.spellID)
        end
        b:ClearAllPoints()
        b:SetPoint("BOTTOMLEFT", switches, "BOTTOMLEFT", (i - 1) * (SIZE + GAP), 0)
        b:Show()
    end
    for i = #list + 1, #switchButtons do switchButtons[i]:Hide() end
    switches:SetWidth(math.max(#list, 1) * (SIZE + GAP) - GAP)
    switches:ClearAllPoints()
    if #shown > 0 then
        switches:SetPoint("BOTTOMLEFT", forms, "BOTTOMRIGHT", BAR_GAP, 0)
    else
        switches:SetPoint("BOTTOMLEFT", forms, "BOTTOMLEFT")
    end
    ns.RefreshFormBar()
end

-- icons, active glow, usability and cooldowns: not protected, any time (in combat too)
function ns.RefreshFormBar()
    if not Enabled() then return end
    local byspell = {}
    for _, form in ipairs(ClientForms()) do byspell[form.spellID] = form end
    for _, b in ipairs(formButtons) do
        if b:IsShown() then
            local form = byspell[b.spellID]
            if form then
                b.icon:SetTexture(form.texture)
                b:SetChecked(form.active and true or false)
                b.icon:SetVertexColor(form.castable and 1 or 0.4, form.castable and 1 or 0.4, form.castable and 1 or 0.4)
                pcall(function()
                    local start, duration, enable = GetShapeshiftFormCooldown(form.index)
                    CooldownFrame_Set(b.cooldown, start, duration, enable)
                end)
            elseif not InCombatLockdown() then
                b:SetChecked(false)
                b.icon:SetVertexColor(0.4, 0.4, 0.4)
            end
        end
    end
    local active = ns.auraStance or ns.state.active or 0
    for _, b in ipairs(switchButtons) do
        if b:IsShown() then b:SetChecked(b.classId == active) end
    end
end

local function Relayout()
    ns.AfterCombat("formbar", Layout)
end

-- /stance bar on|off
function ns.SetClientStanceBar(useClient)
    if InCombatLockdown() then
        ns.Print("not in combat.")
        return
    end
    ns.db.clientStanceBar = useClient or nil
    Layout()
    ns.Print(useClient and "the client's stance bar is back (every class's forms). /stance bar on: the class stance bars."
        or "the stance bar shows the forms of the class you fight as, and the class stance switches beside it.")
end


local events = CreateFrame("Frame")
events:RegisterEvent("UPDATE_SHAPESHIFT_FORMS")
events:RegisterEvent("SPELLS_CHANGED")
events:RegisterEvent("UPDATE_BINDINGS")
events:RegisterEvent("UPDATE_SHAPESHIFT_FORM")
events:RegisterEvent("UPDATE_SHAPESHIFT_COOLDOWN")
events:RegisterEvent("UPDATE_SHAPESHIFT_USABLE")
events:RegisterEvent("ACTIONBAR_UPDATE_COOLDOWN")
events:SetScript("OnEvent", function(_, event)
    if event == "UPDATE_SHAPESHIFT_FORMS" or event == "SPELLS_CHANGED" or event == "UPDATE_BINDINGS" then
        Relayout()
    else
        ns.RefreshFormBar()
    end
end)

ns.On("LOADED", Relayout)
ns.On("STATE", Relayout)
ns.On("STANCE_CHANGED", function()
    ns.RefreshFormBar()
    Relayout()
end)
ns.On("ENTERING_WORLD", function() C_Timer.After(1, Relayout) end)
