# WoW Forever realm

A TrinityCore realm for the WoW Forever client (Classic 1.60.1, builds 70790
to 70862), built from the `forever` branch of advocaite/TrinityCore. It runs
on the same machine as the WotLK realm in `/opt/wow/classic`, sharing its
MySQL server. Rules for working on it are in `AGENTS.md`.

## Layout

| Path | What it is |
|---|---|
| `TrinityCore/` | The core, repository `tpyle/TrinityCore`, branch `trunk` |
| `build/` | CMake build tree (gcc-14) |
| `server/` | Install: `bin/`, generated `etc/`, extracted `data/`, `logs/` |
| `custom-sql/` | Every change to the databases, numbered, with rollbacks |
| `client-addon/` | Addons the client needs, copied to `_forever_/Interface/AddOns/` |
| `tools/` | `apply_config.py`, upstream-merge SQL scripts, systemd units, the certificate hook |
| `client/` | Not kept: copy the game client here again to re-extract maps (gitignored) |

## Login and ports

The client's portal is `wow.thomaspyle.com`, port-forwarded to this machine.
The client runs under Proton, which ignores `/etc/hosts`, so the name has to
resolve through real DNS.

| Port (TCP) | Server |
|---|---|
| 1119 | bnetserver (Battle.net login) |
| 8081 | bnetserver REST login |
| 8125 | worldserver (8085 is the WotLK server) |

The login certificate is Let's Encrypt for `wow.thomaspyle.com` (DNS-01 via
Route 53, credentials in `/root/.aws/credentials`). `certbot.timer` renews
it, and `tools/letsencrypt/forever-bnet.sh`, installed as
`/etc/letsencrypt/renewal-hooks/deploy/forever-bnet.sh`, copies it to
`server/bin/wow.{cert,key}.pem` and restarts bnetserver. (A private CA was
used at first and has been deleted; `bnetserver.{cert,key}.pem` in
`server/bin` are TrinityCore's stock files and are not used.)

## Client builds

Upstream's auth files (`sql/custom/auth/*_auth_classic_*.sql`) set the
realm's build; since 0.1.34 it is 70707. Clients on 70790, 70840 and 70862
are let in by `Realm.AlsoAcceptBuilds = "70790,70840,70862"`, which has to
be in both config files: bnetserver uses it for the realm list, and
worldserver for the realm queries the client makes in game. With it only in
bnetserver.conf, logging in worked but character creation never finished
(the character was saved, the button stayed greyed out). Add a new client
build to the list in `tools/apply_config.py`.

## Customizations

Apply each `custom-sql/` file to the database it names, in order, then
restart `forever-world`.

### Every race can be every class (001-003, 012-013)

The client offers the combinations listed in its `CharBaseInfo.db2`; adding
a row through `hotfixes.char_base_info` (with a `hotfix_data` entry, table
hash 812099832) unlocks one. The server needs `class_expansion_requirement`,
`playercreateinfo` (start location, copied from the race's warrior) and
`playercreateinfo_action`. Starting gear is `CharacterLoadout` (Purpose 9 for
new characters, with a Purpose 1 mirror) and `CharacterLoadoutItem`, also as
hotfixes. Race mask bits are race - 1, and 32/33 for the two Sky Elf races
(95, 96).

The client has ten playable races and nine classes, so 90 combinations; 56
were stock. 001-003 added orc paladin by hand, 012-013 (generated) the other
33, including undead paladin, which the client offered but the server lacked.
Each class's new races share one gear kit, taken from a stock one.

Holy Light is race-locked in the client data (human and dwarf learn it at
creation, undead can train it), so other paladin races get it from
`playercreateinfo_spell_custom`, which needs `PlayerStart.AllSpells = 1`.

Confirmed in game: creation of the new combinations, Holy Light for new
paladin races, the new trainers, Sky Elves, and human bear form.

Weapon skills (021): `SkillRaceClassInfo` says which races and classes may
have a skill, and whether they start with it (Availability 1) or train it at
a weapon master (0). With no matching row a character can never have it,
and weapon masters show it as unavailable. The new druids (Maces, Daggers),
undead and gnome hunters (Axes, Guns) and Sky Elf paladins, warlocks and
priests (Swords, Two-Handed Swords, Daggers) had none, so 021 adds trainable
rows, plus Bows from the start for undead and gnome hunters, whose starting
kit has a bow. Every new combination can use its starting gear.

Every weapon for everyone (022-023): every race and class can train all 15
weapon skills at a weapon master. That needs three things: a trainable
`SkillRaceClassInfo` row per skill for all classes and races; copies of the
weapon spells' `SkillLineAbility` rows for the classes they leave out (the
spells are class-limited too, including Shoot Bow/Gun/Crossbow, Throw and
Shoot, which come with the skill; hunters keep Auto Shot instead of the three
Shoot spells); and Wands at every weapon master, since only casters had it and
no trainer taught it. Each weapon master still teaches only its own weapons.

Known gaps: paladin chargers and priest racial spells stay
race-locked.

### Trainers for the new classes (005-007, 014-020)

Shaman and paladin trainers in every capital that lacked them, copied from
stock trainers and given random appearances: Rowan Stormcaller (Stormwind),
Korrin Stonecaller (Ironforge), Aerin Windcaller and Selen Dawnward
(Darnassus), Tahna Sunhoof (Thunder Bluff), Morwen Gravecaller and Alric
Ashward (Undercity), Durga Lightsworn (Orgrimmar, Valley of Honor) and
Korgath the Redeemed (Valley of Trials, by the orc and troll start).
Shaman trainers use trainer list 10 and menu 5123, paladin ones list 29 and
menu 4663.

Northshire (027-031), where only humans start: Corwin Oakheart (druid) and
Brannoc Stormward (shaman) by the stables outside the abbey, with the
starting-zone trainer lists (spells up to level 6: druid list 1233 and menu
4688, shaman list 11 and menu 4652), and class quests from Marshal McBride
after Kobold Camp Cleanup, like the other classes' letters (no letter item):
A Druid's Summons (9100301) and A Shaman's Summons (9100302), level 1, with
QuestV2 hotfix rows (bits 72950-72951).

Coldridge Valley (033-035), where dwarves and gnomes start: Durgan
Mossbeard (druid, a copy of Corwin with a dwarf look and the Ironforge
faction) inside Anvilmar. Sten Stoutarm's class letters (after Dwarven
Outfitters) were runes for dwarves and memorandums for gnomes, each race
missing some classes; the existing letters are now open to both races
(Consecrated, Etched and Archaic Rune for gnomes, Glyphic and Tainted
Memorandum for dwarves), and A Druid's Summons (9100303, QuestV2 bit 72952)
sends druids of both to Durgan.

Shadowglen (036-038): Thalric Dawnleaf (paladin), Ilyran Stormbough
(shaman, at the foot of Aldrassil), Sylwen Starweaver (mage) and Naeryth
Duskshade (warlock), with class quests from Conservator Ilthalaine after The
Balance of Nature. Deathknell (041-044): Edric Thornwood (hunter, upstairs
with the warrior trainer), Mordecai Vale (shaman, by the graveyard) and
Agatha Fenwick (druid, outside the church), with quests from Shadow Priest
Sarvis after The Mindless Ones. Camp Narache (045-048): Ahrok Dawnhoof
(paladin), Kesh Swiftstride (rogue), Yanna Brightmane (priest, east of the
camp), Tarhi Starhorn (mage, by the kodo skeleton to the south) and Grath
Ashmane (warlock, behind the graveyard), with quests from Grull Hawkwind
after The Hunt Begins. Valley of Trials (049-051): Thrag Earthroot (druid,
just outside the camp), and quests from Gornek after Cutting Teeth for orc
priests (to Ken'jai) and orc and troll paladins (to Korgath) and druids.
Orcs and trolls get separate copies, so each gets its race's reputation
(Orgrimmar, Darkspear), like the stock parchments and tablets. Korgath now
has the starting paladin list (28) instead of the capital one.

Sky Elf start (052-054): both Sky Elf races (95 Alliance, 96 Horde) start
in Thendal Grove (map 2991), whose NPCs are mostly neutral (faction 35).
Saraan Brightgale (paladin), Liaara Moonbreeze (priest) and Vexaan Duskgale
(warlock) are neutral too, and Rorian the Dayseeker offers their class
quests, and a mage one for Dorii Brightwhisper, to both races after Harmony
in Balance (level 2, Skyborne reputation, like the stock ones). No stock
priest or warlock greeting is readable by both factions, so those two have
their own menus (8103028-8103029: a universal stock text plus copies of
the stock options and conditions). The shaman trainers (Windshapers, 3599)
and Dorii (High Order, 3600) were hostile to the other faction and are now
neutral. The two later Sky Elf hubs still have no paladin, priest or
warlock trainers.

How these are made, for the remaining starting zones:

- Each trainer is a copy of a starting-zone trainer of its class (its
  trainer list teaches spells up to level 6, and its menu has the class
  greetings), with an appearance borrowed from a local NPC, the zone's
  faction, and the spawn settings of a trainer there.
- Greetings keep the language they were written in: a menu copied from an
  Alliance trainer may be in Common, which Horde characters cannot read
  (048). Check `broadcast_text.LanguageID` (0 universal, 1 Orcish,
  7 Common) and avoid texts naming another race's leaders or places.
- Each class quest is a copy of A Druid's Summons (9100301, level 1 with
  the Classic level and money rows, no letter item), with the zone's
  faction as its reputation reward (039; not Stormwind) and no portrait
  (040: a portrait showed as a grey box), plus a QuestV2 hotfix row.

Class trainers train only their own class (032, core). Upstream offered
every class trainer's training window to everyone. `Creature::CanTrainPlayerClass`
(from `creature_template.trainer_class`) now hides the training option and
refuses the trainer list and purchases for other classes, who see only the
greeting. Trainers with no class (professions, weapon masters) are
unaffected. 032 sets `trainer_class` on 24 Classic 1.60 class trainers
that had none (Tordrin Sternblade, Teo Hammerstorm, the Sky Elf trainers
and others), which also lets them reset talents for their class.

### Every profession (008-011, `npc_profession_tutor`, ForeverProfessions)

`MaxPrimaryTradeSkill = 11` lets a character have every primary profession,
but the client's trainer window stops at two. Fizzle Everhand, a goblin in
Gadgetzan, teaches them through a gossip menu instead
(`npc_profession_tutor` in the core). The client's professions pane also
shows only two, so the `ForeverProfessions` addon lists them all (`/prof`)
and creates a macro for each one with a window. Both work in game, and
normal trainers sell the higher ranks of a third or later profession.

Recipes can use reagents in the bank (bank tab and bank bags), from
anywhere, as on retail: `Crafting.ReagentsFromBank = 1` makes the server's
reagent check count the bank (`Spell::CheckItems`); taking the reagents
already looked there after the bags. The 1.60 client uses retail's
Professions window, which counts reagents through
`ItemUtil.GetCraftingReagentCount`; that includes the bank only when the
client function `ReagentsFromBankAllowed()` is true, and it is false here
(no server setting changes it). `ForeverProfessions/BankReagents.lua`
replaces that global with one returning true, so the window counts the bank
and enables Create. The client also checks the reagents itself before it sends a craft
("Missing reagent"), so when the bags alone lack them the addon asks the
server instead: an addon whisper to yourself, prefix `FPROF` (`CRAFT <spell>`
or `ENCH <spell> <item guid>`), which `scripts/Custom/bank_crafting.cpp` casts
with the server's normal checks. Create All asks for one cast at a time, the
next when the last succeeded. The `[n]` in the recipe list is counted inside
the client and still shows bags only. (A first version hooked the classic
TradeSkillFrame, which this client does not use.) The warband (account) bank is not
implemented in the core.

Fizzle first could not be clicked: the server hides the gossip flag from an
NPC with no gossip menu in the database, even when a script provides the
menu. 009 gives him one.

Profession caps follow the learned rank (Apprentice 75, Journeyman 150,
Expert 225, Artisan 300). Every profession has a Classic child line
(2937-2948, the one whose recipes the window shows) with `ParentTierIndex`
4, and `Player::_LoadSkills` used that to raise the profession to Artisan at
every login, so even an Apprentice had a cap of 300. The core skips child
lines there now (SetSkill already did), and 064 (characters, worldserver
stopped) sets saved caps back to 75 x the highest rank spell the character
knows.

### Talent points beyond levelling (024-025, `cs_talentgrant`)

    .talents show  [player]            granted points, and total / spent / unspent
    .talents grant <count> [player]    add to the grant
    .talents take  <count> [player]    subtract from it
    .talents set   <count> [player]    set it outright

Omit the player to use your target or yourself. Online characters only.

Talents here are the trait system: talent points are trait currency 3820, and
the client adds up its sources (`TraitCurrencySource`, one point per level
10-60) itself. A server-side bonus would never reach it, so each granted point
is a hidden marker quest (9100001-9100249, flagged as a tracking event so it
never shows in the quest log) with a source worth one point. The command
completes or removes those quests; the client sees them through the
quest-completed bits (`QuestV2.UniqueBitFlag` 72701 onwards), and they are
saved with the character, so the points survive level-ups, relogs and talent
resets. The currency's cap (`TraitCurrency.SourcedMax`) is raised from 51 to
300, so at most 249 points can be granted. Taking away points that are
already spent is refused; reset talents first.

Upstream reset every character's talents at each level-up below 15 (a
retail rule; Classic talents start at 10). `Player::InitTalentForLevel` in
the core now resets below 15 only when the active talents spend more points
than the character owns, as after lowering its level.

### Bonus stats (026, `cs_bonusstats`)

    .bonusstats show  [player]
    .bonusstats grant <stat> <amount> [player]
    .bonusstats take  <stat> <amount> [player]
    .bonusstats set   <stat> <amount> [player]

Stats: strength, agility, stamina, intellect, spirit, hit, crit, haste,
expertise, dodge, parry, block, attackpower, spellpower, armor, health, mana,
rage, energy (at most 100000 each). Rage is kept in tenths internally, so
+1 rage is 10 of those, and shows as +1. A stance character has every stance
power (the `chr_classes_x_power_types` hotfixes), so a warrior's energy bonus
applies in Rogue Stance. Bonuses are rows in `characters.character_bonus_stat`,
applied at every login the way gear applies its stats; primary stats, armor,
health and mana as base values (white, scaled by percentage buffs). Level-ups
never reset these modifiers. Offline characters can be changed; it applies at
their next login. Ratings convert at the same rate at every level in this
client: 10 hit = 1% hit, 14 crit = 1% crit, 10 haste = 1% haste.

Upstream's fix for stats stacking on level-up set a stat's whole base value
to the new level's base stat, which dropped these bonuses until a relog.
`Unit::SetCreateStat` now tracks the create stat separately and replaces
only that part.

### Tomes from enemies (066-067, core `BonusLoot.h`)

Twenty soulbound consumables grant the two bonuses above when used: the
Tome of Talent (8104001, epic) gives one talent point as `.talents grant 1`
does, and a Tome per bonus stat gives +1 of that stat. Those are rare:
8104002-8104018 are Strength through Mana in the order of the list above,
and 8104028-8104029 are Rage and Energy (085, added 2026-12-12; 8104019-27
were taken by the class stances). A Tome is
refused, and kept, once the character has all 249 granted points or a stat
is at its cap.

Every kill rolls once, whoever and however many tapped it. A stat Tome (one
of the 19, picked evenly) drops at 1% from normal enemies, 2% from elites
and rares, 3% from rare elites and 10% from bosses (a dungeon encounter, a
creature flagged as a dungeon or world boss, or classification 3). The Tome
of Talent rolls on its own at 0.1% from anything. Nothing drops from pets,
summons, totems, critters, triggers, minus mobs, trivial creatures,
creatures flagged no-loot, or a creature that is gray to any of its tappers
(world scaling makes most lower creatures the player's level, so this
mostly leaves out bosses far below the group). The Tomes go in the corpse
loot under the group's loot rules where the corpse is shared, else in the
personal loot of one tapper picked at random. Rates are the `BonusLoot.*`
keys in `tools/apply_config.py`.

The items and their spells are new IDs that exist only as hotfixes (066,
written by `tools/bonus_tomes.py`): Item, ItemSparse, ItemEffect and
ItemXItemEffect, and SpellName, SpellMisc, SpellEffect, SpellXSpellVisual
and the Spell record (the tooltip's "Use:" text, a `hotfix_blob`), all
nine tables with the same ID per Tome. The item records copy Scroll of
Strength (954). Each spell is a 1.5 second self-cast with the visual and
sound of learning a recipe (SpellVisual 222, from spell 402265 that recipes
cast; moving or being interrupted keeps the Tome), and one dummy effect
that its script
(067: `spell_bonus_tome_talent` in `cs_talentgrant.cpp`,
`spell_bonus_tome_stat` in `cs_bonusstats.cpp`) turns into the reward. The
script saves the character after the cast, once the Tome is used up, so a
crash cannot leave both the reward and the Tome. When the records change,
the script moves the `hotfix_data` push IDs to a new range (a client does
not fetch a record again under a push ID it has cached); 066 deletes the
earlier ranges.

### Class stances (071-073, core `ClassStance.h`, ForeverStances)

A character can play other classes. Every class trainer sells its class's
stance (Warrior Stance through Druid Stance, 8104019-8104027) to the other
classes for 1 gold from level 10. Once it is bought, that class's trainers
show their full list (the window refreshes at once) and the character
learns the class's spells there from scratch, as its own class does. It
also gets the class's skill lines, armor and weapon skills, and the
abilities they teach on their own (a priest with Warrior Stance gets
Heroic Strike, Battle Stance and the Mail proficiency).

The stance is a button on the stance bar, after the class's own stances.
Out of combat, casting it makes the character fight as that class: its
resource (rage, energy and combo points, or mana) and its attack power,
crit, dodge, parry and regeneration formulas. Casting it again, or
cancelling the buff, returns to the real class. A class's abilities (by
spell family) work only as that class: "Requires Mage Stance." outside it,
"Leave Mage Stance first." for the real class's abilities inside it.
Spells of no class (racials, Shoot, first aid), items, procs and passives
are not checked, and buffs stay on when switching. Gear is the best of the
known classes at all times (class-restricted items and armor types), and
base mana is the highest of them.

The real class keeps the talents, the specialization, the talent window
and what other players see. The stance is a plain aura with a
SpellShapeshift row (StanceBarOrder 11-19), not a shapeshift form, so it
combines with warrior stances and druid forms. 071 (hotfixes, written by
`tools/class_stances.py`) holds the spells, copied from Retribution Aura
(7294), and ChrClassesXPowerTypes rows that give every class a slot for
mana, rage, energy and combo points, the way the druid has them. Slots are
sorted by power type, so a warrior's rage moved from slot 0 to slot 1: the
first login after 071 showed the saved rage as mana once. 072 (world) adds
the trainer rows and binds `spell_class_stance` (`class_stance.cpp`).
`ClassStance.Enable = 0` in `tools/apply_config.py` turns it all off.

Class quests, gossip and pets count learned stances too: a quest's class
mask (`SatisfyQuestClass`) and every `CONDITION_CLASS` condition on a player
(quests, gossip options, phases, scripts) use the real class plus the
learned stance classes, so a warrior with Hunter Stance gets the hunter's
taming quests. With Hunter Stance a character can tame (the taming
effects, the tamed pet), use stable masters and pet untraining; a pet keeps
the type it was tamed or summoned as rather than the owner's class's; with
Warlock Stance a demon is a permanent pet and Enslave Demon works. Call
Pet, Dismiss Pet and the demon summons are hunter or warlock spells, so
they cast only in that stance; a pet already out stays. 25 conditions
negate a class ("not a hunter"); a stance holder now fails those too.

The client decides from the real class whether a pet is a hunter pet
(`HasPetUI()` gives true, false to a warrior with Hunter Stance), and then
hides the pet's happiness and loyalty: `C_PetInfo.GetPetHappiness` and
`GetPetLoyalty` return nothing. Only the stable showed them, and only as
they were when the pet was loaded: the server now updates the summoned
pet's stable happiness on each 12 s loyalty tick
(`Player::UpdateStablePetHappiness`). ForeverStances' `PetHappiness.lua`
reads the stable values for the summoned pet and shows them on the pet
frame's and the pet tab's happiness faces (their own methods only, not
`HasPetUI`) and in the pet tab's level line. Since 1.7 their tooltips also
show the diet. It comes from `C_StableInfo.GetStablePetFoodTypes` for the
summoned pet's stable slot, because `C_PetInfo.GetPetFoodTypes` is empty
there ("Diet: None"). Since 1.8 Feed Pet lights up the right food in the
bags. The bags ask `C_PetInfo.CanPetEatItem`, which refuses everything for
a non-hunter's pet. For that pet only, the addon answers from the item's
food type in `Data/PetFood.lua` and the stable entry's diet.
`tools/pet_food_data.py` writes that file from `Item.db2`, `hotfixes.item`
and `world.item_template_addon`, as the server reads them. Run it again
after a client update. The type names are the English ones, so another
client language needs its own.

For the same reason the client won't open Beast Training for a non-hunter.
The ranks bought from a pet trainer (4195 Great Stamina, the Growl ranks)
stayed in the spellbook, uncastable, and the pet never learned them.
`Pet::LearnOwnerBeastTraining` now teaches the pet of a non-hunter every
such rank its owner knows. It checks what the window would: the pet's
family has the ability, the pet's level, the lower rank first, and the
training points. It runs when the pet is summoned, levels, or gains a
loyalty level, and after a pet trainer purchase. Real hunters still use
Beast Training.

Learning a stance also teaches its classes' automatic abilities of every
skill line the character holds, at login too
(`Player::LearnClassStanceSkillSpells`). It must skip lines held at 0:
`mSkillStatus` keeps those for other races' languages and the like, and
teaching their abilities once gave a human ten Language spells without
the skills, after which the client counted no language and refused every
chat line and command (2026-11-14).

#### The ForeverStances addon (073, `client-addon/ForeverStances`)

Players copy `client-addon/ForeverStances` to
`_forever_/Interface/AddOns/ForeverStances`. It talks to the server by
addon whispers to the player themselves (prefix `FSTANCE`), which the
server answers (`class_stance_playerscript` in `class_stance.cpp`) and
never passes on. `/stance ping` tests the link.

- **Stance talents.** Every learned stance class has WoW Forever's talent
  trees for it: the trait trees the client's own talent window shows (075,
  `world.class_stance_talent`), not the old Talent.db2, which Forever
  changed (Improved Devotion Aura removed, Divine Intellect added, other
  ranks). Rows ask the points in their tab the tree sets; prerequisites
  must be at full rank. Three nodes the data parks off the grid (two
  hunter, one priest, each replaced by a hotfixed node) are left out. 076
  moved saved picks to node entries. Each stance class has its own pool,
  as many points as the real class owns (levels, the Talented perk,
  `Rate.Talent`, `.talents grant` and Tomes of Talent; or one shared pool,
  see the settings below). The server checks and keeps the picks (073:
  `characters.character_class_stance_talent`) and applies each talent as
  its trait's spell with the rank as a trait, as the real class's talents
  are; a new rank takes the talent off and on again, or a passive aura
  (Divine Intellect) kept its first rank's amount. `ClassStance.TalentsAlwaysActive = 1`
  keeps them on at all times; 0 applies a class's talents only in its
  stance. In a class stance the talent key and the talent micro button
  open the client's own talent window on that class's tree (an override
  binding and a button over the micro button, only while a stance is
  active; in combat, the addon's window); out of one, the client's own
  talents. The server keeps a trait config per learned stance class (id
  2130000000 + class, `ClassStance::SyncTraitConfigs`, never saved: it is
  built from the stance picks at login and after each change). The client
  fills a config's tree from the player's own class and lets only the
  active config buy ranks, so the addon gives the window that class's tree
  (`SetTalentTreeID` on the frame), draws each button by the stance rules
  (its `IsSelectable`, `IsGated`, `IsLocked` and tooltip lines, falling
  back to Blizzard's on other configs) and sends a click as `LEARN`; the
  server's reply rewrites the config, and the window's node cache is
  marked stale rather than the tree loaded again (which emptied it for a
  frame). The addon asks for every learned stance's ranks (`TALENTS`) as
  soon as it knows the stances (1.6): up to 1.5 only its own window asked,
  so on a stance tree in the client's window every talent past the first
  row read as locked until the first learn, and the click played no
  sound. `/stance tree [class id]` opens any learned stance class's tree
  there. `/stance talents` opens the addon's own window, `/stance scale`
  or the corner grip sizes it (for the whole account).
- **A bar per stance** (the server's, since ForeverStances 1.5). The main
  bar (slots 1-12) and the stance and form bars (73-120) have a set per
  class stance and one for the real class; the other bars are shared.
  `character_action` keeps a stance's set under `traitConfigId` = -class
  (`ClassStance::GetActionBarKey`, never a real loadout's), the real
  class's under the loadout's as upstream does. `Player::SetClassStance`
  saves the buttons under the old stance and loads the new one's, sent as
  one `SMSG_UPDATE_ACTION_BUTTONS`: no cursor flicker, nothing the client
  can refuse. The stance aura is loaded before the buttons at login, so
  the right set loads then too. Up to 1.4 the addon swapped them itself
  with PickupAction/PlaceAction (the icons flashing on the cursor; Charge
  sometimes not put back); 1.5 sends those saved layouts once
  (`BARSETB`/`BARSET`/`BARSETE`). `/stance bars reset` (`BARRESET`) clears
  every other stance's set. `ClassStance.SeparateActionBars = 0`: one set
  for all. A form of a class other than the one fought as (a
  warrior's Battle Stance in Mage Stance) shows to the client as no form
  (`ClassStance::IsFormShown`, on a stance change and when a form aura
  lands), the aura and its effects staying: the client pages the main bar
  by the form, so a mage stance's bar was the Battle or Defensive Stance
  page (slots 73-84 or 85-96), whichever stance it was entered in, and
  looked wiped in the other. 094 (characters, one-off) copied the paged
  buttons of Sarah's paladin, hunter and mage sets into slots 1-12. Rogue
  and druid stances still page by Stealth and their forms.
- **The stance bar by class** (1.9, `FormBar.lua`). The client's stance
  bar lists every form the character knows on ten buttons: every class
  stance and each learned class's stances, auras and forms, so a character
  with a few stances ran past ten. The addon hides the client's buttons
  (parented to a hidden frame, the bar itself stays for Edit Mode) and
  shows two bars at its place: the forms of the class fought as now (the
  real class's out of a class stance; a form of no class always) on the
  stance bar keys (`SHAPESHIFTBUTTON1-10`, override bindings; a key with no
  form shown clicks nothing, not the hidden client button), then the
  switches: the real class (`/cancelaura` of the active stance) and each
  learned stance. Which buttons show changes out of combat only, as class
  stances do; the active glow and cooldowns update in combat too.
  `/stance bar off` gives the client's bar back, `/stance bar on` the two.
- **The stance spellbook.** In a class stance the spellbook key and micro
  button (intercepted as the talent ones are) open that class's spells,
  sent by the server (`SPELLS`), a tab per class skill line after the
  client spellbook's General tab, the highest rank of each unless "All
  ranks" is ticked. The tabs are the skill lines' icons
  (`ns.SkillIcons`, generated with SpellClasses.lua from
  SkillLine.SpellIconFileID), named in their tooltips and the window's
  title; the talent window picks its class by class icon and heads each
  tree with the spec's icon, so neither runs out of the window. A spell
  of no spell family (Rockbiter Weapon) belongs to the class of its class
  skill line when that line is one class's only. Clicking casts (on release, so a drag does not),
  dragging puts the spell on a bar. `/stance spells` opens it too. Out of
  combat only, as its buttons are secure.
- **Greyed spells.** Abilities of a learned class other than the one the
  player fights as are greyed out on the action bars. Visual only: an
  addon cannot stop a secure action button, so the server still refuses
  them.
- **The panel** (`/stance`): the learned stances with buttons to take or
  leave them, talent points per class, and every class, armor and weapon
  skill (the client's own list hides those its data gives other classes).

Settings (`tools/apply_config.py`; all need a worldserver restart):

| Setting | Default | |
|---|---|---|
| `ClassStance.Enable` | 1 | 0 turns the stances off (they stay learned but do nothing). |
| `ClassStance.TalentsAlwaysActive` | 1 | 0 applies a stance class's talents only in its stance. |
| `ClassStance.AllowInCombat` | 0 | 1 lets stances be changed in combat. |
| `ClassStance.SharedTalentPoints` | 0 | 1 makes one pool for the real class and every stance class. |
| `ClassStance.SeparateActionBars` | 1 | 0 keeps one set of action bars for every stance. |

Limits of the two off-by-default settings:
- `AllowInCombat = 1`: the server switches the resource, stats, spell
  rules and (with `TalentsAlwaysActive = 0`) talents at once, as a druid's
  forms do. The client does not let an addon change action bars, key
  bindings or secure buttons in combat, so a stance taken in combat keeps
  the previous stance's bar, talent and spellbook keys and panel buttons
  until combat ends, when the addon catches up. The stance spellbook does
  not open in combat. Stance talents are still learned and reset out of
  combat only.
- `SharedTalentPoints = 1`: a stance class's trees get what the real class
  and the other stances have not spent. The client works out the real
  class's points itself (from levels and granted points, the same for
  every character of a level), so its talent window shows points spent on
  stances as unspent; the server refuses an "Apply Changes" that spends
  them, with a chat message saying how many are left. Taking real talents
  back is always allowed. A character who already spends more than the
  shared pool when it is turned on keeps every pick, but can learn no
  more until enough are reset. `.talents take` and `.talents set` count
  both pools together.

`tools/class_stance_addon_data.py` writes the addon's `Data/Talents.lua`
(the trees, from Talent.db2 and TalentTab.db2) and `Data/SpellClasses.lua`
(the class of each spell, from SpellClassOptions).

Known limits:
- The client starts the cast bar for another class's spell before the
  server refuses it.
- The client's skill list leaves out skills its data gives only to other
  classes (a priest's Mail), though the server has them; the addon's
  panel shows them.
- Hunter pets and warlock demons are only lightly tested with stances.

### World scaling (055-056, core `WorldScale.h`)

A port of the WotLK realm's AzerothCore mod-worldscale: a creature below a
player's level fights, shows and rewards as though it were the player's
level, for each player separately. Scaling is up only, applies in dungeons
and raids (never battlegrounds or arenas), includes elites, and leaves boss
mobs alone. Settings are the `WorldScale.*` keys in `tools/apply_config.py`.

The client does the per-player part itself through ContentTuning. 055 adds
hotfix rows 8100001-8100059 (row 8100000 + N covers levels N-60), and a
vanilla creature at level N that may scale gets row 8100000 + N when it
spawns. The client then shows each player the creature at their own level
(clamped to the row) and scales the health it shows by the same vanilla
class/level table (`creature_classic_classlevelstats`) the server uses.
Unlike retail, the creature keeps its own level and stats on the server;
its per-target level (`Creature::GetLevelForTarget`, players and their pets
only) drives the hit tables and the damage, health and armour multipliers.
056 puts the custom NPCs (8103001-8103029) on the 1-60 row, so trainers
show each player their own level.

- Damage a player deals is divided by the health multiplier; the fraction
  of a health point left over carries to the next hit, so the bar does not
  drift.
- Combat log overkill is worked out in the player's (scaled) points, or the
  client would empty the bar on hits the creature survives.
- No `SMSG_ATTACK_SWING_LANDED_LOG` for hits on a scaled creature: the
  client put its victim health (the real, unscaled value) on the health bar
  every so often. The combat log is complete without it.
- Kill experience: half way (`KillXPFraction`) from what the creature pays
  a player of its own level to what a creature of the player's level pays.
  A level 1 creature to a level 5 player: 50 -> 70, pays 60.
- A scaled creature aggroes as if 5 levels below the player
  (`Aggro.LevelsBelow`), and skinning uses its real level.
- `LevelsBelow` (0 here since 2026-11-15, was 2; 0-10) scales creatures to that many levels below
  the player instead of to their level, never below their own: at the
  player's level every fight was an equal-level one and two at once nearly
  killed a level 11. The creature gets the 055 row starting that much
  higher with ScalingLevelDelta -N, so the client shows and scales it the
  same way; the aggro offset counts those levels as already below.

Quests work the same way (057): each vanilla quest of level 1-59 with a
minimum level is on the 055 row of its level, so the client shows it at
the player's level, never below its own, and low quests are not trivial
(quest giver status uses the shown level). The server keeps the quest's
fixed level, and a quest below the player pays half way
(`QuestXPFraction`) from its experience at its own level to a quest of the
player's level: a level 4 quest (35) to a level 7 player (65) pays 50.
The turn-in window shows what is paid; the quest log is the client's own
figure from the row, the full at-level amount (65), and cannot show the
blend. Money and items are unchanged. Clients keep quest details in their
`Cache` folder; delete it once after changing quest data. Left out: 117
Thunderbrew and 7838 Arena Grandmaster (no minimum level, which the row
would set to the quest level).

In a group, kill experience is not split (`GroupXPSplit` 0, as on the
WotLK realm): each member earns what they would have alone, so grouping
costs nothing. Nothing still goes to a member for whom the creature is
gray. Summons of a scaled creature use the retail multipliers.

### Turn/strafe keys (ForeverTurnStrafe)

The client's returning-player check (`Blizzard_RPE_TurnStrafe`,
`C_KeyBindings.UpdateTurnStrafeBindingsForCharacter`) sets the turn/strafe
keys back to Enhanced after a loading screen (seen leaving the Stockade,
2026-12-11); not at a relog. The server is not part of it: it sends
account data only at login, nothing at a teleport, and the account's saved
bindings were Classic all along. `client-addon/ForeverTurnStrafe`
remembers the style picked with the Classic/Enhanced buttons (a hook on
`C_KeyBindings.SetTurnStrafeStyle`) and puts it back two seconds after
each loading screen or binding update, out of combat. Keys bound by hand
(style Custom) are left alone. `/turnstrafe classic | enhanced | off`.

### Core fixes for the Classic client

- Transmog: only soulbound items were collected, and most white and grey
  gear has no binding, so vendor and looted gear never counted.
  `CollectionMgr::AddItemAppearance` collects unbound items when obtained.
  Bind-on-equip gear is still collected only once it binds, or when it is
  sold to a vendor or disenchanted (`AddItemAppearanceOnDisposal`).
- Keybinds: the client uploads account data (keybinds, layout) at logout,
  but at login it keeps its own local copy when the server's time equals
  it, and that copy is stale, so keybinds reverted to defaults.
  `WorldSession::SendAccountDataTimes` presents stored data as current, so
  the client always loads it from the server. (Debug logging showed the
  client requests and applies it once the server's copy is newer.) Once
  since then (2026-11-08), the client uploaded an old copy of the account
  keybinds at a login and replaced the good one; a server restart while in
  game and a new character's first login did not reproduce it. If it
  recurs, `server set loglevel l root 2` logs every account data request
  and upload to `server/logs/Server.log` (`5` restores the level).

### Trade Goods stack to 999 (059, `tools/reagent_stacks.py`)

Every Trade Goods item (class 7) that stacks, to fewer than 999, stacks
to 999: 462 items (cloth, leather, herbs, ore, bars, stone, gems, meat,
dusts, thread, vials and the like). Single items (rods, Flint and Tinder,
clams, supply crates) and the few 1000+ stacks are unchanged. Client and
server both take stack sizes from ItemSparse, so each is a hotfix row
with the whole record: 460 new `item_sparse` rows read from the client's
`ItemSparse.db2` (`tools/db2read.py`, a small WDC5 reader checked against
the existing hotfix rows), and 2 existing rows changed. The script writes
059 and its rollback; rerun it if a client update changes ItemSparse.

Upstream's `2026_11_06_40_hotfixes_forever_live_pushes_70790.sql` (applied
at the 0.1.34 merge, after 059) replaced 11 of those rows with live records
at the stock stack (Steel Bar, the Elemental Fire/Earth/Water/Air and
others), and `rerun_custom_sql.sh` skipped 059. Since 0.1.39, 059 is safe to
run again: `INSERT IGNORE` for the records it adds (a row an upstream file
already has is kept), then one `UPDATE` sets 999 on every item, and
`rerun_custom_sql.sh` re-runs it on `hotfixes`. The items are chosen by
their stock stack in `ItemSparse.db2`, so the script gives the same output
whether 059 is applied or not. That is 464 items now: upstream added rows
for two more (2665, 6987), which take push IDs 81001896-81001897. The
rollback only sets the stock stacks back; it no longer deletes rows by
`VerifiedBuild = 70790`, which upstream's rows carry too.

### Crafting Reagent Bag (080, `tools/reagent_bag.py`)

Two bags that hold every crafting reagent: Crafting Reagent Bag, 40 slots
(8104122), and Large Crafting Reagent Bag, 64 slots (8104123, epic). Both
come from `.additem` only, with no vendor or recipe; the server takes up to
98 slots (`MAX_BAG_SIZE`). The same tool and file also make Endless Bag
(8104124), a plain 64 slot bag that holds anything: a copy of Bottomless
Bag (14156), epic. A profession bag takes what shares a bit of its own
BagFamily (`ItemCanGoIntoBag`, and the client's check), and cloth, thread,
meat, elementals, engineering parts or stone have no bit at all. So 080
gives 671 items a new family bit, 0x10000000, which no item had: every
Trade Goods item (620) and the 51 others the client flags as used in a
tradeskill (Light Feather, Black Diamond, Deviate Fish...). Their other
bits stay, so herb and mining bags still take what they did. The bag is
Satchel of Cenarius as an Engineering Bag (subclass 4, which no Classic
bag uses; the client labels it so, as the server has no ItemSubClass
hotfix table). Subclass 11, the retail reagent bag, would only go in the
reagent bag slot. Like 059, 080 is safe to run again (`INSERT IGNORE`
records, then one `UPDATE` of the bit) and `rerun_custom_sql.sh` re-runs
it. Reagent push IDs are 82000000 + item ID; the bags' are 81001898-81001899
81002081-81002082 and 81002089-81002090.

### Summoner's Salt drops (088)

Earning Your Salt (78091) asks for 14 Summoner's Salt (209778) from
Blackrock Summoners in Redridge, but upstream has it only on Incinerator
Gar'im, one spawn with a 10 minute respawn. 088 adds it, as on Wowhead, to
every Blackrock Summoner kill (4463) and at 10% to Blackrock Champions (435)
and Trackers (615), and at 5% to Outrunners (485) and Grunts (440), all as
quest drops. Gar'im keeps his.

### Great Goretusk Snout is a quest item, dropped for the quest (091, 092)

Great Goretusk Snout (2296) is a quest item (Bonding 4) for Redridge
Goulash (92) only: the Redridge Goulash recipe (2547) takes Crisp Spider
Meat and Tough Condor Meat. The VMaNGOS loot rows for Bellygrub (345) and
Great Goretusk (547) had QuestRequired 0, so it dropped without the quest
too. 092 (world) makes the drop quest-only. 091 (hotfixes) puts back the
client's Bonding 4 under push ID 81002092: an earlier 091 had set
Bonding 0 under 81002091, and clients cached that record.

### Gnomish and Goblin Engineering together (093)

The engineering specialization chains were one exclusive group per step:
the nine Goblin/Gnome Engineering openers (3526) and the three The Pledge
of Secrecy (3638), so one side's quest closed the other's. 093 gives each
side its own groups (Goblin 3526, Gnome 3630 and 3640; the Goblin pledge
none); a side's per-faction variants stay exclusive with each other.
Nothing else keeps a character from both specializations (Goblin Engineer
20222, Gnomish Engineer 20219).

### Craftsman's Writs keep the writ (081)

Each Craftsman's Writ starts its order quest and is also the quest's first
objective, but upstream's 134 writ quests have StartItem 0. On accept the
core destroys the item that started a quest unless it is the StartItem or
a unique objective, so the writ was gone and the quest could not be handed
in. 081 sets StartItem to the writ (from the client's StartQuestID, checked
against each quest's objective), as upstream's `2026_11_20_63` does for the
Shipping Labels (their issue #354). Drop it once upstream fixes the writs.

### Season of Discovery patterns off vendors (082)

Upstream's world data has vendors selling Season of Discovery patterns
(VerifiedBuild 0, so added by hand). The client shows them as "Retrieving
item information" and using one teaches nothing. 082 takes seven off sale:
Pattern: Incandescent Mooncloth Robe (228303, at the Shen'dralar Provisioner;
its robe item does not exist), plus copies of Classic patterns that the same
vendor already sells under the original ID (217244, 217258, 217271, 217280,
217282). No restart: `.reload npc_vendor`. Other SoD-range items are still
on vendors (Dragonscale Breastplates 227898/227902/228309, Tempest
Gauntlets 228313, the 2289xx formulas, the Insignia variants 209611-209626
and more). Remove them the same way once someone confirms the client cannot
show them. Checked in game and fine: Pattern: Invoker's Cord / Mantle
(215369, 215370) and Recipe: Elixir of Coalesced Regret (210709).

### Quest log of 40

The Forever client's quest log counts to 40 (12/40), but the core kept
retail's 35 (`MAX_QUEST_LOG_SIZE` in `QuestDef.h`), so quests 36-40 were
refused as "quest log full". It is 40 now. The update fields have room
for 175.

### Exploration quests (068-070)

- 068: Rough Wolf Pelt (Rough Wolf Pelts, 91751) also drops from Gray Forest
  Wolf (1922), at the Prowler's 40%. Upstream made the same fix in its
  2026_11_10_90 file.
- 069: upstream's 2026_10_25_02 gave 19 exploration quests a placeholder
  objective (area trigger -1, IDs 9000xxxx). Its later 2026_11_12_03 adds
  the live ones but skips a quest that already has one, so 13 kept the
  placeholder. 069 puts in the live rows: The Missing Diplomat (1265) now
  counts trigger 1667, which the client sends, instead of 302. It also
  removes the placeholder from Resupplying the Excavation (273). That quest
  has no trigger, so the placeholder blocked its turn-in.
- 070 (`tools/quest_poi_explore.py`): these quests' `quest_poi` (WotLK data)
  had only the turn-in point, so the map showed nothing until the area was
  explored. 070 adds an objective area around each quest's trigger.
- A client that cached a quest before its objectives changed keeps the old
  copy. With no objectives the quest looks complete and the turn-in marker
  shows early. Deleting the client's `Cache` folder fixes it.
- Not done: How Big a Threat? (984) can't be completed, because none of its
  triggers (231-238) exist in the client. The Hidden Chamber (2240) has no map
  area: its trigger is inside Uldaman (map 70).

### Pick Lock at blacksmiths (060-062)

Any class with Blacksmithing can learn Pick Lock (1804) at level 16 from
every Blacksmithing trainer (061: 1800 copper, Blacksmithing 1), and needs
Thieves' Tools (5060) to use it. Lockpicking (skill 633) works as in vanilla.
Learning Pick Lock starts it at 1, it caps at 5 per level, and picking a lock
can raise it, with the same chance as Herbalism. Locks check it.

- 060 (hotfixes): a SkillRaceClassInfo row (2616) for Lockpicking for every
  class and race; the stock row (601) is rogue-only.
- 062 (hotfixes): a SkillLineAbility copy (60021) of Pick Lock's stock row
  (8439) for the non-rogue classes. Without it the server sent Pick Lock
  as available but the client left it out of the trainer list, the same
  as the weapon spells in 022.
- Core: `SkillByLockType` had no skill for `LOCKTYPE_LOCKPICKING`, so
  every player, rogues included, picked with skill 0 and any lock with a
  skill requirement failed. It maps to `SKILL_LOCKPICKING` now.
  `Player::AddSpell` starts the skill when Pick Lock is learned, since the
  ability is trained rather than automatic. `UpdateGatherSkill` gains it
  like Herbalism.

### Starting bags (004)

Every new character gets four of item 277845, A Reasonably Large Bag.

## Upstream merges

`trunk` is upstream `forever` plus our commits. WoW Forever 0.1.34 was
merged on 2026-11-11 (merge commit `b1a583054d`; 417 new SQL files). Step 3 was
rehearsed on copies of the databases (`*_merge`) beforehand. The rehearsal
never started a server, so steps 4 and 5 only turned up during the deploy:

1. `git merge upstream/forever` in `TrinityCore/`, build `worldserver` and
   `bnetserver`, and copy the new `.conf.dist` files from
   `build/bin/Release/etc/` to `server/etc/` before `tools/apply_config.py`.
2. `saveall`, stop both servers, `mysqldump` the four databases into
   `server/backups/`.
3. `tools/apply_upstream_sql.sh` applies the upstream files not yet applied,
   in the updater's order, and records them in `<db>.updates`. It works
   around two problems: our `hotfix_data` rows were inside upstream's ID
   range (065, below), and `2026_10_31_00_hotfixes_spell_duration_per_level.sql`
   adds a column the database already has (it would stop the server at
   startup).
4. Install the binaries and start the worldserver once. Its updater re-runs
   every upstream custom file that changed since it was applied, and then
   every custom file after that one, whether it changed or not. In 0.1.34
   that was about 500 auth and world files, rerun on top of ours.
5. Stop it, run `tools/rerun_custom_sql.sh` (it lists the tables that
   changed: those upstream had overwritten), start again.

The 2026-12-29 merge (WoW Forever 0.1.44 and 0.1.45, client build 71619;
trunk merge `896983ba20`, bots merges `d8abb100f2` of trunk and `a27ab1d336`
of upstream `forever-bots`; 2 auth, 4 characters, 31 hotfixes and 507 world
custom files, plus one in `sql/updates/world/master/` that the updater applies
itself) had seven conflicts on trunk:
- **`KillRewarder.cpp`:** upstream's `_isPvP` check for reputation, with our
  `WorldScale.GroupXPSplit` XP rate.
- **`Player.cpp`/`.h`:** our `UpdateStablePetHappiness` and upstream's new
  `UpdateStablePetExperience` sit side by side.
- **`StatSystem.cpp`:** upstream's one mana-from-Spirit formula and the main
  realm's health-from-Spirit rates (`ClassicStatRates.h`), both on the class
  stance's class. The Dwarf floor for Skyborne is gone: it guarded the vanilla
  fits, and the per-point rates never fall to zero. Upstream's new crit and
  dodge rate lookups in `Player.cpp` take the stance's class too.
- **`TraitHandler.cpp`:** upstream's saved-loadout check, then our shared
  talent points state.
- **`Formulas.h`, `Spell.cpp`:** both sets of includes.

`bots` merged trunk first this time (only `NOTICE.md` conflicted, which we
never edit: upstream's `forever-bots` copy), then `upstream/forever-bots`
cleanly. `rerun_custom_sql.sh` put back rows in `world.class_expansion_requirement`,
`creature_loot_template`, `creature_questitem`, `quest_poi` and
`quest_poi_points`; the updater re-ran nothing of ours. Config: 71619 is
added to `Realm.AlsoAcceptBuilds`. Upstream's new defaults are kept, among
them `Classic.ForeverKillXp` 1 (live XP for lower mobs), the new PvP rank
points, `Creature.WoundedSlowdown` 1 and `Forever.VanillaPermafrost` /
`Forever.VanillaConeOfCold` 0. Backups: `server/backups/pre-0.1.45-20261229-1705-*`.

The 2026-12-18 merge (WoW Forever 0.1.43, client builds 71427 and 71542;
trunk merge `04e90776f7`, bots merges `9bff735a2f` of trunk and `4bd781d131`
of upstream `forever-bots`; 3 auth, 3 characters, 30 hotfixes and 128 world
files) had three conflicts on trunk:
- **`Player.cpp`:** upstream's new `Player::IsQuestTrivial` replaced our
  world-scaled check at its two call sites. It now takes the world-scaled
  quest level first.
- **`Unit.cpp`:** upstream split the melee log into `FillAttackerStateUpdate`
  and `SendAttackSwingLandedLog`, sent after the damage with the victim's real
  health. That replaces our "health after the swing" guess. Ours stays in two
  places: `GetSwingOverDamage` uses `WorldScale::DamageBeyondHealth`, and a
  world-scaled creature gets no landed log.
- **`WorldSession::SendAccountDataTimes`:** ours stays, as at the last merge.

The bots merges were clean. `rerun_custom_sql.sh` put back rows in
`world.conditions` and `world.quest_template`, and the updater re-ran nothing
at the first start. Config: 71427 and 71542 are added to
`Realm.AlsoAcceptBuilds`. Upstream's new settings keep their defaults:
`Classic.ForeverRage` 1 (rage as live), `Classic.ShapeshiftIndoorsRules` 1,
`Instance.KeepDungeonProgress` 0, `LazyKey.Enable` 0, and the new bot settings
(`Playerbot.Remote.*`, world bot passers-by, live gold). Backups:
`server/backups/pre-0.1.43-20261218-2057-*`.

The 2026-12-13 merge (WoW Forever 0.1.42.1, client build 71346; trunk merge
`4b3e346338`, bots merges `40326c8760` of upstream `forever-bots` and
`bbed485dfa` of trunk; 1 auth, 2 characters, 20 hotfixes and 157 world files)
had one conflict, in `WorldSession::SendAccountDataTimes`. Upstream now sends a
fresh time for the per-character bindings on 71139+ clients. Ours already does
that for every account data type, so ours stays, on upstream's `now`. On
`bots`, `Pet.cpp` also conflicted: upstream's pending Revive Pet sits next to
our `LearnOwnerBeastTraining` call (both kept). `bots` merged
`upstream/forever-bots` first and `trunk` after, which avoided conflicts
between upstream's own two branches in `NOTICE.md`. `rerun_custom_sql.sh`
changed nothing, and the updater re-ran nothing at the first start. 71346 was
already in `Realm.AlsoAcceptBuilds`. Upstream's new defaults are kept:
`Classic.ForeverCreatureHealth` 1 (live mob health),
`Rate.PetHappiness.Decay` 0, and `Transmog.IgnoreLevelRequirement` 0. The
characters file removing Blessing of Salvation and Light found no character
that had them.

The 2026-12-11 merge (WoW Forever 0.1.41, client build 71309, 5 commits,
merge `60636ed315`; 1 auth, 2 characters, 20 hotfixes and 236 world files)
had one conflict, in `Player::LearnSkillRewardedSpells`: upstream now skips
Availability 0 language lines inside the block that we look up through
`ClassStance::GetSkillRaceClassInfo` (both kept). `rerun_custom_sql.sh` ran
before the first start this time (it put back rows in `quest_template`,
`quest_offer_reward` and `quest_request_items`), and the updater re-ran
nothing, so one start was enough. Config: 71309 is added to
`Realm.AlsoAcceptBuilds`. Upstream's new settings keep their defaults:
Blizzard's 1 December 2026 hotfix is on (15 health per Stamina point in the
core, and `Classic.EnemyDamage.OutdoorPct` 20 / `HighDungeonPct` 10 more
damage from enemies), `Loot.JunkToGold` 0, `Classic.StackResourceTracking`
0, `Instance.MaxPlayers.*` 0, `Classic.PetGearScaling` 1.

The 2026-12-04 merge (WoW Forever 0.1.40, client builds 71091 and 71139,
32 commits, merge `3e893ce741`; 2 auth, 20 hotfixes and 171 world files) had
one conflict, in `StatSystem.cpp`: upstream made the spirit health regen
formula a helper taking the class (for its Dwarf floor), where we switched on
`GetEffectiveClass()`. The helper stays and gets the class stance's class,
for the floor too. The updater re-ran nothing at the first start;
`rerun_custom_sql.sh` put back rows in `creature_template_model` and
`quest_poi`. Config: 71091 and 71139 are added to `Realm.AlsoAcceptBuilds`.
Upstream turned area looting off by default; `Loot.EnableAELoot` stays 1
here. The new `Rate.PetHappiness.Decay` keeps its default (1.0).

The 2026-11-22 merge (WoW Forever 0.1.39.1, client build 71037, 14 commits,
merge `b10d9f4c42`) had two conflicts, both kept on both sides: the includes
in `KillRewarder.cpp`, and upstream's shared-corpse loot comment next to our
`BonusLoot::Roll` in `Unit.cpp` (Tomes still roll in every loot path).
`apply_upstream_sql.sh` stopped at
`2026_11_20_75_world_forever_eg_live_quests_2.sql`: a quest text spans lines
and one of them starts with `-- `, which the comment filter dropped from
inside the string. The filter now skips lines inside a quoted string or a
`/* */` comment (it gives the same output as before for every other file).
The updater re-ran nothing at the first start. Config: 71037 is added to
`Realm.AlsoAcceptBuilds`. `Classic.DungeonCarryXpBlock` is off: it compares
the party's level with the creature's unscaled level, so with
`WorldScale.Dungeons` every dungeon below the player would pay no kill
experience. `Rate.XP.DungeonKill` stays at upstream's new 0.6. Quests at
level 60 still pay gold (`Rate.Quest.Money.Max.Level.Reward = 1`).

The 2026-11-19 merge (WoW Forever 0.1.38, client build 70959, 209 commits,
merge `95a696263e`) had one conflict, in `Player::_LoadSkills`: upstream's new
profession child line check around our `ClassStance::GetSkillRaceClassInfo`
call (both kept). `apply_upstream_sql.sh` stopped at SIN's checked Whispering
Forest file (`2026_11_16_70_world_local_whispering_forest_longtooth_horror.sql`,
"deleted = 18"): the mysql client sends each whole-line `--` comment as a
statement of its own, which sets `ROW_COUNT()` to 0, so the script now drops
those lines. The failed run had changed nothing (the file is one
transaction). The first start re-ran no file, so step 5 was not needed.
`apply_config.py` adds 70959 to `Realm.AlsoAcceptBuilds`.

The 2026-11-13 merge (client build 70938, 73 commits, 64 SQL files, merge
`fae33cbedb`) re-ran 8 hotfix files at the first start, and
`rerun_custom_sql.sh` then put back 069's `quest_objectives` rows.
`apply_config.py` adds 70938 to `Realm.AlsoAcceptBuilds`.

The 2026-11-12 merge (client build 70888, 120 commits, 92 SQL files, merge
`4aa749fe90`) changed no older upstream custom file, so step 4 re-ran nothing.
Upstream made the quest log size a setting, `Quests.LogSize` (default 35);
`apply_config.py` sets it to 40. Resolve a conflict by hunk
(`git merge-file --theirs`), not with `git checkout --theirs`, which takes the
whole file and drops our other changes in it (it dropped
`CollectionMgr::AddItemAppearanceOnDisposal`, a link error).

Upstream overwrote these in 0.1.34: quest ContentTuning (057),
`quest_classic_money`, the Sky Elf trainer's faction (052) and her NPCs'
ContentTuning (056), and Pick Lock at blacksmith trainer 376 (061). The
updater also re-runs upstream files whose content changed, so these could be
overwritten again at any later merge. Step 5 puts them back.

Our `hotfix_data` push IDs are 81000200-81001481 (065 moved them from
2000200-2001481). Upstream uses 2000001-2054257, and both sides delete by
ID range. New hotfix files take IDs above the highest in use (81001899,
080's bag; 080's reagents use 82000000 + item ID).

The merge put 49 Forever recipes on trainers (43 before) through
upstream's `2026_11_05_06_world_forever_profession_trainer_recipes.sql`,
which mostly copies recipes to more trainers. Of the client's 1,190 Forever
recipes (spell ID 1,000,000 and up), 577 can be learned: 49 from trainers and
528 from items that are sold (497), dropped (37) or quest rewards (9). The
other 613 have no source: 524 have a recipe item that nothing sells or drops,
and 89 have no item and no trainer.

### Poisons skill

Poisons (skill 40) is 5 per level, always at its maximum, like a skill
flagged always-max (`Player::UpdateSkillsForLevel`, `LearnDefaultSkill`).
In vanilla it rose by crafting poisons. The 1.60 client's poison recipes
have no difficulty ranks (`SkillLineAbility` trivial ranks 0, no skill-up
line), so it stayed at 1 for everyone and the rogue trainers' ranked
poisons (Instant Poison II at 120, up to Instant Poison VI at 280) could
not be learned. Their ranks line up with the level: 5 × the trainer level
is always enough.

The skill itself comes only from the level 20 rogue quests, as in vanilla
(086): Klaven's Tower (2359) for the Alliance and Hinott's Assistance
(2480) for the Horde. Their reward spells (364159, 2995) teach Poisons.
Rogue trainer 26 also sold it at level 20; that row is gone. Characters
who already know it keep it.

A non-rogue who did the quest (Rogue Stance) had the skill but the client
didn't list it, because the stock SkillRaceClassInfo row (80) is rogue-only.
087 (hotfixes) adds row 2617, a copy for every class and race, as 060 does
for Lockpicking.

Comprehension (3012, deciphering the mage's scrolls, 078) had the same
problem for Mage Stance characters: its row (2551) is mage-only. 089
(hotfixes) adds row 2618, a copy for every class and race.

090 (hotfixes) does the same for the armor proficiencies (Plate Mail, Mail,
Leather, Cloth, Shield; rows 2619-2623), whose rows only cover the classes
that start with them. The copies are not learned at creation
(Availability 0), so nobody gains one; a stance user who learned one now
sees it. The class skill lines (Fire, Combat...) stay out: the client
hides those for the character's own class as well.

## Bots (TrinityCore branch `bots`)

Deployed 2026-12-11 as a trial. `TrinityCore/` branch `bots` is `trunk` merged
with upstream `forever-bots` (WoW Forever Bots, Karrz's PlayerbotV2 module;
369 commits, clean merge, commit `97f12cefca`). To merge new upstream changes,
merge `upstream/forever-bots` into `bots` and `trunk` into `bots`.

- Built in `build-bots/` (gitignored), with the same options as `build/` plus
  `-DBUILD_PLAYERBOT_V2=1`. `build/` still builds `trunk`.
- Shared database `playerbot`: upstream's
  `sql/playerbot_shared/playerbot_shared_schema.sql`, loaded as MySQL root
  (`sudo mysql`) because its routines need SUPER with binary logging on, then
  `playerbot_shared_data.sql` as `trinity`. `trinity` has all privileges on it.
- The module applies its own migrations (`sql/playerbot_v2/`) at each start,
  to `characters` and `playerbot`. It finds them through the source path
  compiled into the build, so `TrinityCore/` has to stay on the `bots` branch
  while this build runs.
- The four new `sql/custom/world` files (hire brokers at the inns, entries
  6110000/9110000, guids 61100000+; `.playerbot lazy`; Darrowshire) went in
  through `tools/apply_upstream_sql.sh`. They don't overlap our ID ranges.
- Config: `server/etc/worldserver.conf.d/playerbot.conf`, written by
  `apply_config.py` from the module's `playerbot.conf.dist` plus upstream's
  shipped `zz-*.conf` defaults (world bots on, at most 220; dungeon finder
  bots on). Those are copied in as `worldserver.conf.d/*.conf.dist` (only
  `*.conf` files load). Their `AuctionHouseBot.*` keys are left out, so our
  auction house settings stay. Bot settings of our own go in `BOT_SETTINGS`.
- Bot diagnostics go to `server/logs/Playerbot.log`.

Going back to `trunk`: stop both servers and restore `server/bin/*.pre-bots`.
Delete `server/etc/worldserver.conf.d/`. Restore the databases from
`server/backups/pre-bots-20261211-2122-*.sql.gz` (taken with the servers
stopped, just before the deploy), then drop `playerbot`. Check out `trunk` in
`TrinityCore/`.

### Lore companions

Lore characters you can take questing as party members, a port of the WotLK
realm's mod-lorecompanions to the bot module. It is only on `bots`.

    .companion list
    .companion summon jaina          (or whitemane)
    .companion dismiss [name]
    .companion say <name> <trigger>  (GM) speak a line for a trigger now
    .companion reload                (GM) reload the lines

| | class and role | model |
| --- | --- | --- |
| Lady Jaina Proudmoore | frost mage, damage | 2970, Ruler of Theramore (creature 4968) |
| High Inquisitor Whitemane | holy priest, healer | 2043, the Scarlet Monastery (creature 3977) |
| High Priestess Tyrande Whisperwind | holy priest, healer | 7274, Darnassus (creature 7999) |
| Thrall, Warchief of the Horde | orc enhancement shaman, damage | 4527, Orgrimmar (creature 4949) |
| Lady Sylvanas Windrunner | High Order Skyborne marksmanship hunter, damage | 11657, Undercity (creature 10181); Forever draws her on the Skyborne model, so her character is one |
| Tirion Fordring | human retribution paladin, damage | 9477, the hermit in the Eastern Plaguelands (creature 1855) |
| Scarlet Commander Mograine | human protection paladin, tank | 2042, the Scarlet Monastery (creature 3976) |
| High General Brigitte Abbendis | human holy paladin, healer | 10431, Tyr's Hand (creature 10828) |
| Grand Inquisitor Isillien | human shadow priest, damage | 10339, Hearthglen (creature 1840) |
| Princess Moira Bronzebeard | dwarf shadow priest, damage | 8705, Blackrock Depths (creature 8929); her outfit has 3 pieces |
| Lady Liadrin, Blood Knight Matriarch | blood elf protection paladin, tank | none: her models are not in this client, so her race model with a look built by hand (red ponytail, fel-green eyes, Judgement plate) |

**Code.** `TrinityCore/src/modules/LoreCompanions/`, a module of its own. It is
built only with `-DBUILD_PLAYERBOT_V2=1`, and uses the bot module's services.

**Characters.** Each companion is a character that the bot module's factory
creates on its pool account, the first time anyone summons her. Her guid is
kept in `characters.lore_companion_character` (096).

**Summoning.**
- A summon does what `.bot call` does: it binds her to the summoner
  (`OwnerRegistry::SetOwner`), queues the bot module's companion setup, and
  logs her in.
- The bot module then brings her over, groups her, and from there she follows,
  fights, heals and loots like any companion.
- An owned bot is never a world bot, so nothing else logs her in.
- She is with one player at a time, and never turns a full party into a raid.
- `.companion dismiss` speaks a goodbye, takes her out of the party and logs her
  out. She stays bound to her last summoner, so she shows in their `.bot list`,
  until someone else summons her.
- A companion out of her summoner's party for `JoinGraceSeconds` is sent home.
  If her summoner logs out, she stays in the party, and the bot module logs her
  back in with them.

**Look.** The client draws a player from her customization choices and her
visible item slots, never from a creature model's baked outfit: given only
Jaina's display, she was a plain human woman (at the model's size, 1.2) in her
bot gear. So her look is rebuilt from the client's own data for the lore
display (`tools/lore_companion_looks.py`):
- **Face, hair, skin:** the creature's `CreatureDisplayInfoOption` choices,
  set on her character (saved, so only the first time changes anything).
- **Outfit:** each `NPCModelItemSlotDisplayInfo` piece is a creature-only item
  display, so each became a look-only hotfix item (098, items 8104125 up, with
  its own ItemAppearance and ItemModifiedAppearance), drawn in her slot
  (`Player::SetVisibleItemSlotOverride`, the picture only). World table
  `lore_companion_look` (099) lists both.
- **Weapons:** `MainHand`/`OffHand`/`Ranged` in `lore_companion`, the
  creature's `creature_equip_template`.
- **Built by hand:** a companion with no lore display (Liadrin) gets the
  choices and real items listed in `HAND_BUILT` in the same tool instead.
- Her native display is still the creature's. Most lore displays draw at
  1.2 to 1.3 (CreatureDisplayInfo scale), so her `Scale` is the inverse, and she
  stands at a player's size. Every second
  the display, choices and slots are checked and put back if something (a
  regear, a polymorph ending) changed them.

**Level.** She is always her summoner's level, up and down; the bot module
only raises a companion, at its setup.
- Going down: her class's spells above the new level go first, and her talents
  are reset.
- Going up: the bot module's level kit runs.
- Either way the bot module's level hook and talent rule fill her in, and her
  gear is picked again. Her own XP gain is off.

**Voice.** Lines come from the world tables `lore_companion`,
`lore_companion_text` and `lore_companion_reply`. `custom-sql/095` is generated
by `tools/lore_companions.py` from `lore-companions/lines/`.
- They are written for the Classic era: Jaina rules Theramore, and Whitemane
  holds the Monastery under Dathrohan. Every later event is left out.
- Triggers: summon, dismiss, zone or area entered, the summoner's quests
  accepted and turned in, her combat, kills (hers or the summoner's), her death
  and revival, the summoner's death, a level gained, and idle.
- Lines can be filtered by place, foe, creature type, rank, side and company,
  and a line may open a conversation between the two.
- Chances and pacing are the `LoreCompanions.*` settings in `apply_config.py`.
- The bot module's own chatter is kept out of her mouth by a small module
  patch, `SetSilentBot` in `Bot/BotPersonality.h`. Her personality is made
  Silent at login, so she still answers orders but makes no small talk of her
  own.

**Places.** `PLACES` in the generator lists area ids by name, from the console's
`lookup area`. The 1.60 client has old and new ids (16xxx) for several zones,
and a name stands for all of them. The early raids (Barrow Deeps, Hyjal Summit)
have no lines yet: their zone ids aren't known.

**Adding a companion.** Add a row to `COMPANIONS` in `tools/lore_companions.py`,
write `lore-companions/lines/<id>.txt`, run the generator, apply 095 and
restart.

## Configuration

`tools/apply_config.py` writes `server/etc/*.conf` from the stock `.dist`
files and its `SETTINGS`, with the password from `.db_pass`. `--check`
reports whether they are current. Run it after changing a setting or after a
build installs new `.dist` files.
