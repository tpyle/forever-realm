#!/usr/bin/env python3
"""
Builds custom-sql/095_lore_companions.sql (world database) from the companion table below and the line files in
lore-companions/lines/. A port of the WotLK realm's mod-lorecompanions tools/gen_lines.py: the same line format, with
the companions and places of this realm.

    tools/lore_companions.py

Apply the output to the world database. The worldserver loads the companions at startup; `.companion reload` loads
the lines again without a restart.

A line file is named after the companion who speaks it (lines/jaina.txt holds Jaina's lines):

    # a comment
    @ trigger=kill foe=onyxia
    The line itself. Every line under a header shares its filters.

    @ trigger=idle with=whitemane
    Jaina says this, only when Whitemane is in the party...
    > whitemane: ...and Whitemane answers it a few seconds later.

Conversations can also live in lines/conversations/, one file per pair, where each line names its opener:

    @ trigger=zone_enter where=stratholme
    jaina: Stratholme.
    > whitemane: Purged. As it had to be.

Filters (all optional except trigger; a bad value stops the build):

    trigger=  summon dismiss zone_enter quest_accept quest_complete combat_start
              kill death revived ally_down grow_stronger idle
    where=    place names from PLACES, comma separated; matches zone or area
    foe=      creature names, comma separated, spaces written as underscores
    ctype=    creature types from CREATURE_TYPES, comma separated
    rank=     normal | notable (elite, rare or boss)
    side=     alliance | horde - the side she is fighting for (her summoner's)
    with=     another companion who must be in the party
    channel=  say | emote | party | yell
    weight=   a whole number, default 1

Placeholders: %summoner %leader %target %quest %other %zone %area %name. %level does not exist: a companion never
states a level as a number.
"""

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LINES = ROOT / "lore-companions" / "lines"
OUT = ROOT / "custom-sql" / "095_lore_companions.sql"
ROLLBACK = ROOT / "custom-sql" / "095_lore_companions.rollback.sql"

# id, name, surname, title, race, class, gender, display, scale, role, spec, sort
#   race 1 human, 2 orc, 3 dwarf, 4 night elf, 95 High Order Skyborne (Forever draws Sylvanas's Undercity model on it);
#   class 2 paladin, 3 hunter, 5 priest, 7 shaman, 8 mage; gender 0 male, 1 female
#   display: the lore creature's CreatureDisplayInfo (creature_template_model): 2970 is Lady Jaina Proudmoore, Ruler of
#            Theramore (creature 4968); 2043 is High Inquisitor Whitemane in the Scarlet Monastery (creature 3977); 7274 is Tyrande Whisperwind in
#            Darnassus (creature 7999); 4527 Thrall in Orgrimmar (4949); 11657 Sylvanas in Undercity (10181); 9477
#            Tirion Fordring, the hermit in the Eastern Plaguelands (1855); 2042 Scarlet Commander Mograine (3976); 10431
#            High General Abbendis at Tyr's Hand (10828); 10339 Grand Inquisitor Isillien (1840); 8705 Princess Moira
#            Bronzebeard in Blackrock Depths (8929); 0 for Liadrin, whose models are not in this client: the Skyborne
#            model (blood elves are NPC-only here) with a look built by hand (HAND_BUILT in lore_companion_looks.py)
#   scale:   1 / the display's own CreatureDisplayInfo scale (1.2 for most lore displays, 1.25 Whitemane, 1.3 Sylvanas),
#            so she stands at a player's size: every race's player display has scale 1.0
#   role:    dps | healer | tank, the bot module's companion role
#   spec:    a Classic spec id in the bot module's retail numbering (64 Frost mage, 257 Holy priest, 263 Enhancement shaman, 254
#            Marksmanship hunter, 70 Retribution, 66 Protection and 65 Holy paladin,
#            258 Shadow priest)
#   weapons: main hand, off hand, ranged: the item ids drawn in her hands, the lore creature's (creature_equip_template), 0 none.
#            Her armour slots are drawn empty, so the lore model's own outfit shows; her real gear still does the fighting.
COMPANIONS = [
    ("jaina",     "Jaina",     "Proudmoore", "Lady Jaina Proudmoore",      1, 8, 1, 2970, 0.83, "dps",    64,  1, 2177, 12869, 0),
    ("whitemane", "Sally",     "Whitemane",  "High Inquisitor Whitemane",  1, 5, 1, 2043, 0.8, "healer", 257, 2, 7826, 0,     0),
    ("tyrande",   "Tyrande",   "Whisperwind", "High Priestess Tyrande Whisperwind", 4, 5, 1, 7274, 1.0, "healer", 257, 3, 5598, 0, 14105),
    ("thrall",    "Thrall",    "",           "Thrall, Warchief of the Horde", 2, 7, 0, 4527, 0.83, "dps", 263, 4, 12183, 0, 0),
    ("sylvanas",  "Sylvanas",  "Windrunner", "Lady Sylvanas Windrunner",   95, 3, 1, 11657, 0.77, "dps",   254, 5, 2179,  0, 14118),
    ("tirion",    "Tirion",    "Fordring",   "Tirion Fordring",            1, 2, 0, 9477, 0.83, "dps",    70,  6, 14082, 0,     0),
    ("renault",   "Renault",   "Mograine",   "Scarlet Commander Mograine", 1, 2, 0, 2042, 0.83, "tank",   66,  7, 7706,  12933, 0),
    ("brigitte",  "Brigitte",  "Abbendis",   "High General Brigitte Abbendis", 1, 2, 1, 10431, 0.83, "healer", 65, 8, 13104, 12933, 0),
    ("isillien",  "Isillien",  "",           "Grand Inquisitor Isillien",  1, 5, 0, 10339, 1.0, "dps",    258, 9, 12591, 0,     0),
    ("moira",     "Moira",     "Bronzebeard", "Princess Moira Bronzebeard", 3, 5, 1, 8705, 1.0, "dps",    258, 10, 0,    0,     0),
    ("liadrin",   "Liadrin",   "",           "Lady Liadrin, Blood Knight Matriarch", 95, 2, 1, 0, 1.0, "tank", 66, 11, 19352, 19349, 0),
]

TRIGGERS = {
    "summon", "dismiss", "zone_enter", "quest_accept", "quest_complete", "combat_start",
    "kill", "death", "revived", "ally_down", "grow_stronger", "idle",
}

# Area ids by name, from the worldserver's `lookup area` against this client's AreaTable. A name stands for every row of
# that name: the 1.60 client keeps the old ids and adds new ones (16xxx) for several zones, and either may be the one a
# player is in. A line written for a zone also fires in its areas, because a companion's zone is checked as well as her area.
PLACES = {
    "durotar": 14,                          # Durotar
    "orgrimmar": 1637,                      # Orgrimmar
    "barrens": 17,                          # The Barrens
    "crossroads": 380,                      # The Crossroads
    "ratchet": 392,                         # Ratchet
    "dustwallow": 15,                       # Dustwallow Marsh
    "theramore": 513,                       # Theramore Isle
    "brackenwall": 496,                     # Brackenwall Village
    "ashenvale": (331, 16169),              # Ashenvale
    "astranaar": 415,                       # Astranaar
    "thunder_bluff": 1638,                  # Thunder Bluff
    "mulgore": 215,                         # Mulgore
    "darnassus": 1657,                      # Darnassus
    "teldrassil": 141,                      # Teldrassil
    "darkshore": 148,                       # Darkshore
    "auberdine": 442,                       # Auberdine
    "moonglade": 493,                       # Moonglade
    "feralas": (357, 16018),                # Feralas
    "felwood": (361, 15809),                # Felwood
    "winterspring": 618,                    # Winterspring
    "everlook": 2255,                       # Everlook
    "azshara": (16, 16003),                 # Azshara
    "silithus": 1377,                       # Silithus
    "cenarion_hold": 3425,                  # Cenarion Hold
    "tanaris": 440,                         # Tanaris
    "gadgetzan": 976,                       # Gadgetzan
    "caverns_of_time": (1941, 2300),        # Caverns of Time
    "stonetalon": 406,                      # Stonetalon Mountains
    "desolace": (405, 16017),               # Desolace
    "thousand_needles": 400,                # Thousand Needles
    "ungoro": 490,                          # Un'Goro Crater
    "hyjal": (616, 16004),                  # Mount Hyjal
    "summit_of_eternity": 16849,            # Summit of Eternity
    "dun_morogh": 1,                        # Dun Morogh
    "ironforge": 1537,                      # Ironforge
    "loch_modan": 38,                       # Loch Modan
    "wetlands": 11,                         # Wetlands
    "menethil": 150,                        # Menethil Harbor
    "arathi": 45,                           # Arathi Highlands
    "stromgarde": 324,                      # Stromgarde Keep
    "hinterlands": (47, 16029),             # The Hinterlands
    "aerie_peak": 348,                      # Aerie Peak
    "alterac": 36,                          # Alterac Mountains
    "dalaran": (279, 16558),                # Dalaran
    "hillsbrad": (267, 16562),              # Hillsbrad Foothills
    "southshore": (271, 2369),              # Southshore
    "tarren_mill": (272, 2368),             # Tarren Mill
    "durnholde": (275, 2370),               # Durnholde Keep
    "lordamere": (170, 1338, 1339),         # Lordamere Lake
    "silverpine": 130,                      # Silverpine Forest
    "tirisfal": 85,                         # Tirisfal Glades
    "brill": 159,                           # Brill
    "deathknell": 154,                      # Deathknell
    "undercity": 1497,                      # Undercity
    "ruins_of_lordaeron": (153, 16611),     # Ruins of Lordaeron
    "western_plaguelands": 28,              # Western Plaguelands
    "andorhal": 193,                        # Andorhal (WotLK table; no exact match in the lookup)
    "hearthglen": 190,                      # Hearthglen
    "caer_darrow": 2298,                    # Caer Darrow
    "eastern_plaguelands": (139, 16028),    # Eastern Plaguelands
    "tyrs_hand": (2266, 16370),             # Tyr's Hand
    "lights_hope": 2268,                    # Light's Hope Chapel
    "uthers_tomb": 196,                     # Uther's Tomb
    "elwynn": (12, 16118, 16147, 16510),    # Elwynn Forest
    "northshire": (9, 16523),               # Northshire Valley
    "goldshire": (87, 16524),               # Goldshire
    "stormwind": (1519, 16509),             # Stormwind City
    "westfall": (40, 206, 16149),           # Westfall
    "redridge": (44, 16113),                # Redridge Mountains
    "duskwood": (10, 16119, 16148),         # Duskwood
    "stranglethorn": (33, 16117),           # Stranglethorn Vale
    "booty_bay": 35,                        # Booty Bay
    "swamp_of_sorrows": (8, 16116),         # Swamp of Sorrows
    "blasted_lands": (4, 16115),            # Blasted Lands
    "dark_portal": 72,                      # The Dark Portal
    "deadwind": (41, 16114),                # Deadwind Pass
    "karazhan": (2562, 16126),              # Karazhan
    "burning_steppes": (46, 16508),         # Burning Steppes
    "searing_gorge": 51,                    # Searing Gorge
    "badlands": 3,                          # Badlands
    "blackrock_mountain": (25, 254, 1445, 16513),# Blackrock Mountain
    "blackrock_spire": (1583, 17804),       # Blackrock Spire
    "blackrock_depths": (1584, 17803),      # Blackrock Depths
    "molten_core": 2717,                    # Molten Core
    "blackwing_lair": 2677,                 # Blackwing Lair
    "zulgurub": (19, 1977, 16129),          # Zul'Gurub
    "onyxias_lair": 2159,                   # Onyxia's Lair
    "ragefire_chasm": 2437,                 # Ragefire Chasm
    "wailing_caverns": 718,                 # Wailing Caverns
    "deadmines": 1581,                      # The Deadmines
    "shadowfang_keep": (209, 236),          # Shadowfang Keep
    "blackfathom_deeps": (719, 2797),       # Blackfathom Deeps
    "stockade": 717,                        # The Stockade
    "gnomeregan": (133, 721),               # Gnomeregan
    "razorfen_kraul": (491, 1717),          # Razorfen Kraul
    "razorfen_downs": (722, 1316),          # Razorfen Downs
    "scarlet_monastery": 796,               # Scarlet Monastery
    "uldaman": (1337, 1517),                # Uldaman
    "zulfarrak": (978, 1176),               # Zul'Farrak
    "maraudon": 2100,                       # Maraudon
    "sunken_temple": 1477,                  # The Temple of Atal'Hakkar
    "dire_maul": (2557, 2577),              # Dire Maul
    "scholomance": 2057,                    # Scholomance
    "stratholme": (2017, 2279),             # Stratholme
    "naxxramas": (3456, 16394),             # Naxxramas
    "ruins_of_ahnqiraj": (3429, 3454),      # Ruins of Ahn'Qiraj
    "temple_of_ahnqiraj": 16076,            # Temple of Ahn'Qiraj
    "gates_of_ahnqiraj": 3478,              # Gates of Ahn'Qiraj
    "ahnqiraj": 3428,                       # Ahn'Qiraj
}

CREATURE_TYPES = {
    "beast": 1, "dragonkin": 2, "demon": 3, "elemental": 4, "giant": 5, "undead": 6,
    "humanoid": 7, "critter": 8, "mechanical": 9,
}

RANKS = {"normal": 0, "notable": 1}
SIDES = {"alliance": 0, "horde": 1}
CHANNELS = {"say": 0, "emote": 1, "party": 2, "yell": 3}
PLACEHOLDERS = {"%summoner", "%leader", "%target", "%quest", "%other", "%zone", "%area", "%name"}
COMPANION_IDS = {c[0] for c in COMPANIONS}

# The most replies one line may carry; a longer exchange is a scene, not a
# conversation on the road.
MAX_REPLIES = 8


class LineError(ValueError):
    """A line file that cannot be built, with the file name and line number."""


def fail(path, number, message):
    raise LineError(f"{path.name}:{number}: {message}")


# A chat message longer than this is cut off by the client.
MAX_BYTES = 255


def check_text(path, number, text):
    if len(text.encode("utf-8")) > MAX_BYTES:
        fail(path, number, f"a line is at most {MAX_BYTES} bytes")
    if "%level" in text:
        fail(path, number, "%level is not allowed - a companion never states a level as a number")
    for token in re.findall(r"%[a-z_]+", text):
        if token not in PLACEHOLDERS:
            fail(path, number, f"unknown placeholder {token}")
    if re.search(r"\blevel\s*\d", text, re.IGNORECASE):
        fail(path, number, "a line may not name a level number")


def place_ids(name):
    """The AreaTable ids a PLACES name stands for, as a tuple."""
    ids = PLACES[name]
    return ids if isinstance(ids, tuple) else (ids,)


def parse_header(path, number, text):
    filters = {"trigger": None, "places": "", "ctypes": "", "foes": "", "rank": -1,
               "side": -1, "with": "", "channel": 0, "weight": 1}
    for token in text[1:].split():
        if "=" not in token:
            fail(path, number, f"expected key=value, got {token!r}")
        key, value = token.split("=", 1)
        values = [v for v in value.split(",") if v]
        if key == "trigger":
            if value not in TRIGGERS:
                fail(path, number, f"unknown trigger {value!r}")
            filters["trigger"] = value
        elif key == "where":
            for v in values:
                if v not in PLACES:
                    fail(path, number, f"unknown place {v!r} - add it to PLACES")
            filters["places"] = ",".join(str(i) for v in values for i in place_ids(v))
        elif key == "ctype":
            for v in values:
                if v not in CREATURE_TYPES:
                    fail(path, number, f"unknown creature type {v!r}")
            filters["ctypes"] = ",".join(str(CREATURE_TYPES[v]) for v in values)
        elif key == "foe":
            filters["foes"] = "|".join(v.replace("_", " ") for v in values)
        elif key == "rank":
            if value not in RANKS:
                fail(path, number, f"rank is normal or notable, not {value!r}")
            filters["rank"] = RANKS[value]
        elif key == "side":
            if value not in SIDES:
                fail(path, number, f"side is alliance or horde, not {value!r}")
            filters["side"] = SIDES[value]
        elif key == "with":
            if value not in COMPANION_IDS:
                fail(path, number, f"unknown companion {value!r}")
            filters["with"] = value
        elif key == "channel":
            if value not in CHANNELS:
                fail(path, number, f"unknown channel {value!r}")
            filters["channel"] = CHANNELS[value]
        elif key == "weight":
            if not value.isdigit() or int(value) < 1:
                fail(path, number, f"weight must be a positive whole number")
            filters["weight"] = int(value)
        else:
            fail(path, number, f"unknown filter {key!r}")
    if not filters["trigger"]:
        fail(path, number, "a header needs a trigger")
    return filters


def parse_lines(path, companion, text):
    """
    Parse one line file's text, spoken by `companion`, into rows: one per
    line, each with its header's filters and its conversation as a list of
    (speaker, text) replies. With `companion` None it is a conversations
    file, where each line names its opener as "who: text".
    `path` only names the file in errors. Raises LineError at the first problem.
    """
    rows = []
    filters = None
    open_row = None     # the row a "> reply" would continue
    for number, raw in enumerate(text.splitlines(), 1):
        text = raw.strip()
        if not text or text.startswith("#"):
            continue
        if text.startswith("@"):
            filters = parse_header(path, number, text)
            open_row = None
            continue
        if filters is None:
            fail(path, number, "a line before any @ header")
        if text.startswith(">"):
            match = re.match(r">\s*([a-z]+)\s*:\s*(.+)", text)
            if not match:
                fail(path, number, "a reply is written '> companion: text'")
            who, reply = match.groups()
            if open_row is None:
                fail(path, number, "a reply must follow the line it answers")
            if who not in COMPANION_IDS:
                fail(path, number, f"no companion called {who!r}")
            previous = open_row["replies"][-1][0] if open_row["replies"] else open_row["companion"]
            if who == previous:
                fail(path, number, f"{who} cannot answer herself")
            if len(open_row["replies"]) == MAX_REPLIES:
                fail(path, number, f"a line carries at most {MAX_REPLIES} replies")
            check_text(path, number, reply)
            open_row["replies"].append((who, reply))
            continue
        opener = companion
        if opener is None:
            match = re.match(r"([a-z]+)\s*:\s*(.+)", text)
            if not match:
                fail(path, number, "a line here is written 'companion: text'")
            opener, text = match.groups()
            if opener not in COMPANION_IDS:
                fail(path, number, f"no companion called {opener!r}")
        check_text(path, number, text)
        open_row = dict(filters, companion=opener, text=text, replies=[])
        rows.append(open_row)

    for row in rows:
        speakers = {who for who, _ in row["replies"]}
        if row["with"] and row["replies"] and row["with"] not in speakers:
            raise LineError(f"{path.name}: the header says with={row['with']}, but {row['with']} "
                            f"does not speak in the conversation that opens {row['text'][:40]!r}")
    return rows


def load():
    rows = []
    for path in sorted(LINES.glob("*.txt")):
        companion = path.stem
        if companion not in COMPANION_IDS:
            raise LineError(f"{path.name}: no companion called {companion!r}")
        rows.extend(parse_lines(path, companion, path.read_text(encoding="utf-8")))
    for path in sorted((LINES / "conversations").glob("*.txt")):
        rows.extend(parse_lines(path, None, path.read_text(encoding="utf-8")))
    return rows


def sql(value):
    if isinstance(value, (int, float)):
        return str(value)
    return "'" + str(value).replace("\\", "\\\\").replace("'", "''") + "'"


def main():
    try:
        rows = load()
    except LineError as error:
        sys.exit(str(error))
    out = [
        "-- Lore companions (TrinityCore src/modules/LoreCompanions): who the companions are, and everything they say.",
        "-- GENERATED by tools/lore_companions.py from lore-companions/lines/ - edit those, then run it again.",
        "-- Apply to the `world` database; restart worldserver (`.companion reload` reloads the lines alone). Safe to run again.",
        "",
        "DROP TABLE IF EXISTS `lore_companion`;",
        "CREATE TABLE `lore_companion` (",
        "  `Id` VARCHAR(32) NOT NULL,",
        "  `Name` VARCHAR(12) NOT NULL COMMENT 'character name',",
        "  `Surname` VARCHAR(32) NOT NULL DEFAULT '',",
        "  `Title` VARCHAR(64) NOT NULL,",
        "  `Race` TINYINT UNSIGNED NOT NULL,",
        "  `Class` TINYINT UNSIGNED NOT NULL,",
        "  `Gender` TINYINT UNSIGNED NOT NULL,",
        "  `DisplayId` INT UNSIGNED NOT NULL COMMENT 'CreatureDisplayInfo id of the lore model',",
        "  `Scale` FLOAT NOT NULL DEFAULT 1,",
        "  `Role` VARCHAR(8) NOT NULL DEFAULT 'dps' COMMENT 'dps, healer or tank',",
        "  `Spec` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT 'Classic spec id (retail numbering), 0 = the bot module picks',",
        "  `SortOrder` TINYINT UNSIGNED NOT NULL DEFAULT 0,",
        "  `Enabled` TINYINT UNSIGNED NOT NULL DEFAULT 1,",
        "  `MainHand` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT 'item drawn in her main hand (the lore creature''s), 0 none',",
        "  `OffHand` INT UNSIGNED NOT NULL DEFAULT 0,",
        "  `Ranged` INT UNSIGNED NOT NULL DEFAULT 0,",
        "  PRIMARY KEY (`Id`)",
        ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;",
        "",
        "INSERT INTO `lore_companion` (`Id`, `Name`, `Surname`, `Title`, `Race`, `Class`, `Gender`, `DisplayId`, `Scale`, `Role`, `Spec`, `SortOrder`, `MainHand`, `OffHand`, `Ranged`) VALUES",
        ",\n".join("(" + ", ".join(sql(v) for v in c) + ")" for c in COMPANIONS) + ";",
        "",
        "DROP TABLE IF EXISTS `lore_companion_text`;",
        "CREATE TABLE `lore_companion_text` (",
        "  `Id` INT UNSIGNED NOT NULL AUTO_INCREMENT,",
        "  `Companion` VARCHAR(32) NOT NULL,",
        "  `Trigger` VARCHAR(32) NOT NULL,",
        "  `Text` TEXT NOT NULL,",
        "  `Places` VARCHAR(255) NOT NULL DEFAULT '' COMMENT 'zone or area ids, comma separated',",
        "  `CreatureTypes` VARCHAR(64) NOT NULL DEFAULT '',",
        "  `Foes` VARCHAR(1024) NOT NULL DEFAULT '' COMMENT 'creature names, | separated',",
        "  `Rank` TINYINT NOT NULL DEFAULT -1 COMMENT '-1 any, 0 normal, 1 elite/rare/boss',",
        "  `Side` TINYINT NOT NULL DEFAULT -1 COMMENT '-1 any, 0 Alliance, 1 Horde',",
        "  `With` VARCHAR(32) NOT NULL DEFAULT '' COMMENT 'companion who must be present',",
        "  `Channel` TINYINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '0 say, 1 emote, 2 party, 3 yell',",
        "  `Weight` INT UNSIGNED NOT NULL DEFAULT 1,",
        "  PRIMARY KEY (`Id`),",
        "  KEY `idx_companion_trigger` (`Companion`, `Trigger`)",
        ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;",
        "",
        "DROP TABLE IF EXISTS `lore_companion_reply`;",
        "CREATE TABLE `lore_companion_reply` (",
        "  `TextId` INT UNSIGNED NOT NULL COMMENT 'the lore_companion_text line this conversation follows',",
        "  `Seq` TINYINT UNSIGNED NOT NULL COMMENT 'order within the conversation, from 1',",
        "  `Speaker` VARCHAR(32) NOT NULL COMMENT 'lore_companion.Id',",
        "  `Text` TEXT NOT NULL,",
        "  PRIMARY KEY (`TextId`, `Seq`)",
        ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;",
        "",
    ]
    columns = "(`Id`, `Companion`, `Trigger`, `Text`, `Places`, `CreatureTypes`, `Foes`, `Rank`, `Side`, `With`, `Channel`, `Weight`)"
    numbered = list(enumerate(rows, 1))
    for start in range(0, len(numbered), 200):
        chunk = numbered[start:start + 200]
        out.append(f"INSERT INTO `lore_companion_text` {columns} VALUES")
        out.append(",\n".join("(" + ", ".join(sql(v) for v in (
            id_, r["companion"], r["trigger"], r["text"], r["places"], r["ctypes"], r["foes"],
            r["rank"], r["side"], r["with"], r["channel"], r["weight"])) + ")" for id_, r in chunk) + ";")
        out.append("")
    replies = [(id_, seq, who, text) for id_, r in numbered for seq, (who, text) in enumerate(r["replies"], 1)]
    for start in range(0, len(replies), 200):
        chunk = replies[start:start + 200]
        out.append("INSERT INTO `lore_companion_reply` (`TextId`, `Seq`, `Speaker`, `Text`) VALUES")
        out.append(",\n".join("(" + ", ".join(sql(v) for v in reply) + ")" for reply in chunk) + ";")
        out.append("")
    OUT.write_text("\n".join(out), encoding="utf-8")
    ROLLBACK.write_text("\n".join([
        "-- Rollback of 095_lore_companions.sql. Apply to the `world` database; restart worldserver.",
        "DROP TABLE IF EXISTS `lore_companion_reply`;",
        "DROP TABLE IF EXISTS `lore_companion_text`;",
        "DROP TABLE IF EXISTS `lore_companion`;",
        ""]), encoding="utf-8")

    counts = {}
    for r in rows:
        counts.setdefault(r["companion"], {}).setdefault(r["trigger"], 0)
        counts[r["companion"]][r["trigger"]] += 1
    for companion, triggers in sorted(counts.items()):
        total = sum(triggers.values())
        detail = ", ".join(f"{t} {n}" for t, n in sorted(triggers.items()))
        print(f"{companion}: {total} lines ({detail})")
    conversations = [r for r in rows if r["replies"]]
    print(f"{len(rows)} lines, {len(conversations)} opening conversations -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
