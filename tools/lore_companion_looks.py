#!/usr/bin/env python3
"""Lore companions' looks: what the client needs to draw a companion as her lore creature.

The client draws a player from her customization choices (face, hair, skin) and her visible item slots, never from a
creature model's baked outfit: a player given Jaina's display is a plain human woman in whatever her slots hold. So the
creature's look is rebuilt the way a player's is made, from the client's own data for her display (DisplayId in
tools/lore_companions.py):

  CreatureDisplayInfo -> CreatureDisplayInfoExtra -> CreatureDisplayInfoOption    her customization choices
                                                  -> NPCModelItemSlotDisplayInfo  an ItemDisplayInfo per outfit slot

The outfit pieces are creature-only displays that no item uses, so each becomes a new hotfix item (look only: soulbound,
never dropped or sold, nothing gives it), with its own ItemAppearance and ItemModifiedAppearance. The worldserver draws
them in her slots in place of her real gear (src/modules/LoreCompanions).

Writes:
  custom-sql/098_lore_companion_looks_hotfix.sql   hotfixes: item, item_sparse, item_appearance, item_modified_appearance
  custom-sql/099_lore_companion_looks.sql          world: lore_companion_look (Companion, Kind, Slot, Value)
and their rollbacks. Item, appearance and modified appearance ids are 8104125 up, hotfix_data ids 81002100 up.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import db2read  # noqa: E402
from lore_companions import COMPANIONS  # noqa: E402
from reagent_stacks import DBC, ROOT, VERIFIED_BUILD, columns, flat, meta, sql_value  # noqa: E402

OUT_HOTFIX = ROOT / "custom-sql" / "098_lore_companion_looks_hotfix"
OUT_WORLD = ROOT / "custom-sql" / "099_lore_companion_looks"
FIRST_ID = 8104125                 # above 080's Endless Bag (8104124)
LAST_ID = 8104199
FIRST_HOTFIX_ID = 81002100         # above 090's and 080's (81002092)
LAST_HOTFIX_ID = 81002499
TEMPLATE_ITEM = 2576               # White Linen Shirt: a plain cloth item to start the records from
HASH = {"item": 1344507586, "item_sparse": 2442913102, "item_appearance": 1109793673,
        "item_modified_appearance": 3834752085}

# NPCModelItemSlotDisplayInfo.ItemSlot -> (equipment slot, inventory type, name), the order the client uses for a
# creature's outfit (the same as the mirror image's item list)
NPC_SLOTS = {
    0: (0, 1, "Hood"), 1: (2, 3, "Mantle"), 2: (3, 4, "Shirt"), 3: (4, 20, "Robe"), 4: (5, 6, "Sash"),
    5: (6, 7, "Leggings"), 6: (7, 8, "Boots"), 7: (8, 9, "Cuffs"), 8: (9, 10, "Gloves"), 9: (18, 19, "Tabard"),
    10: (14, 16, "Cloak"),
}


# A companion with no lore display in this client (display 0) gets a look built by hand: ChrCustomizationOption ->
# ChrCustomizationChoice of her own race's model, and real client items (drawn through their own ItemModifiedAppearance)
# by equipment slot. Her weapons are in lore_companions.py.
#   Liadrin: High Order Skyborne female (ChrModel 219; blood elves are NPC-only in this client). Her choices are copied
#   from a character made for the purpose in the character creator (ponytail, red hair 62836, golden eyes 62421, no
#   feathers); the red-and-gold Judgement plate, bare-headed so the hair shows.
#   Only player choices: a choice whose ChrCustomizationReq lacks the player flag (1) is not drawn on a player.
HAND_BUILT = {
    "liadrin": {
        "options": {9033: 60949, 9034: 62211, 9035: 60998, 9036: 62836, 9037: 61045, 9038: 62421, 9039: 61086,
                    9040: 61098, 9041: 61101, 9043: 61119, 9044: 61126, 9046: 61137, 9048: 61146, 9218: 79306,
                    9219: 62903, 9230: 63029, 9233: 63099, 9234: 63103},
        "slots": {2: 16953, 4: 16958, 5: 16952, 6: 16954, 7: 16957, 8: 16951, 9: 16956},
    },
}


def load(name):
    return db2read.read(DBC / f"{name}.db2", meta(name))[0]


def insert(table, cols, rows):
    names = ", ".join(f"`{c}`" for c in cols + ["VerifiedBuild"])
    values = ",\n".join("  (" + ", ".join(sql_value(v) for v in row + [VERIFIED_BUILD]) + ")" for row in rows)
    return f"INSERT INTO {table} ({names}) VALUES\n{values};"


def main():
    display_info = load("CreatureDisplayInfo")
    extra = load("CreatureDisplayInfoExtra")
    npc_slots = load("NPCModelItemSlotDisplayInfo")
    options = load("CreatureDisplayInfoOption")
    item_db2 = load("Item")
    sparse_db2 = load("ItemSparse")
    appearances = load("ItemAppearance")
    modified = load("ItemModifiedAppearance")
    option_db2 = load("ChrCustomizationOption")      # [Name, ID, SecondaryID, Flags, ChrModelID, ...]
    req_db2 = load("ChrCustomizationReq")             # [Name, Flags, ...]
    choice_db2 = load("ChrCustomizationChoice")      # [Name, ID, ChrCustomizationOptionID, ...]
    race_model = {(v[0], v[2]): v[1] for v in load("ChrRaceXChrModel").values()}   # (race, sex) -> ChrModel

    # ItemAppearance.DisplayType by inventory type: what the client's own items of that type use
    inventory_type = {item_id: values[3] for item_id, values in item_db2.items()}
    display_types = {}
    for values in modified.values():
        app = appearances.get(values[3])
        inv = inventory_type.get(values[1])
        if app is not None and inv is not None:
            display_types.setdefault(inv, {}).setdefault(app[0], 0)
            display_types[inv][app[0]] += 1
    display_type = {inv: max(counts, key=counts.get) for inv, counts in display_types.items()}

    item_cols = columns("HOTFIX_SEL_ITEM")
    sparse_cols = columns("HOTFIX_SEL_ITEM_SPARSE")
    app_cols = columns("HOTFIX_SEL_ITEM_APPEARANCE")
    mod_cols = columns("HOTFIX_SEL_ITEM_MODIFIED_APPEARANCE")
    item_template = dict(zip(item_cols, [TEMPLATE_ITEM] + flat(item_db2[TEMPLATE_ITEM])))
    sparse_template = dict(zip(sparse_cols, [TEMPLATE_ITEM] + flat(sparse_db2[TEMPLATE_ITEM])))
    if len(item_template) != len(item_cols) or len(sparse_template) != len(sparse_cols):
        sys.exit("the client files do not match the hotfix columns")

    items, sparses, apps, mods, look_rows = [], [], [], [], []
    next_id = FIRST_ID
    for companion in COMPANIONS:
        cid, name, title, display = companion[0], companion[1], companion[3], companion[7]
        if cid in HAND_BUILT:
            own_model = race_model.get((companion[4], companion[6]))
            look = HAND_BUILT[cid]
            for option, choice in look["options"].items():
                opt = option_db2.get(option)
                ch = choice_db2.get(choice)
                if not opt or opt[4] != own_model or not ch or ch[2] != option:
                    sys.exit(f"{cid}: option {option} choice {choice} is not one of her race's model {own_model}")
                req = req_db2.get(ch[3])
                if ch[3] and (not req or not req[1] & 1):
                    sys.exit(f"{cid}: choice {choice} is not a player choice (ChrCustomizationReq {ch[3]})")
                look_rows.append((cid, "option", option, choice))
            for equip_slot, item_id in look["slots"].items():
                if item_id not in item_db2 or not any(v[1] == item_id for v in modified.values()):
                    sys.exit(f"{cid}: item {item_id} has no appearance in the client files")
                look_rows.append((cid, "slot", equip_slot, item_id))
            print(f"{cid} ({title}): built by hand, outfit {len(look['slots'])} items, "
                  f"{len(look['options'])} customization choices")
            continue
        info = display_info.get(display)
        extra_id = info[7] if info else 0
        if not extra_id or extra_id not in extra:
            print(f"{cid}: display {display} has no outfit (no CreatureDisplayInfoExtra); her own look stays")
            continue
        # Only choices her own character model can take: an option of another model (the creature's outfit may be made
        # for a different race) is an invalid option to the client, and an invalid option on a player can crash it.
        own_model = race_model.get((companion[4], companion[6]))
        for option, choice, parent in options.values():
            if parent != extra_id:
                continue
            opt = option_db2.get(option)
            ch = choice_db2.get(choice)
            if not opt or opt[4] != own_model or not ch or ch[2] != option:
                print(f"{cid}: skipped option {option} choice {choice} (not her race's model {own_model})")
                continue
            look_rows.append((cid, "option", option, choice))
        pieces = sorted((slot, disp) for disp, slot, parent in npc_slots.values() if parent == extra_id)
        for slot, item_display in pieces:
            if slot not in NPC_SLOTS:
                sys.exit(f"{cid}: unknown creature outfit slot {slot}")
            equip_slot, inv, piece = NPC_SLOTS[slot]
            if next_id > LAST_ID:
                sys.exit("out of item ids")
            item_id = next_id
            next_id += 1
            if item_id in item_db2 or item_id in appearances or item_id in modified:
                sys.exit(f"{item_id} is already in the client files")
            items.append([{**item_template, "ID": item_id, "ClassID": 4, "SubclassID": 1 if inv not in (4, 19) else 0,
                           "InventoryType": inv}[c] for c in item_cols])
            sparses.append([{**sparse_template, "ID": item_id, "Display": f"{name}'s {piece}", "InventoryType": inv,
                             "SellPrice": 0, "BuyPrice": 0, "Stackable": 1, "Bonding": 1, "ItemLevel": 1,
                             "RequiredLevel": 0, "OverallQualityID": 1}[c] for c in sparse_cols])
            app_row = {"ID": item_id, "DisplayType": display_type.get(inv, 0), "ItemDisplayInfoID": item_display,
                       "DefaultIconFileDataID": item_template.get("IconFileDataID", 0), "UiOrder": 0,
                       "PlayerConditionID": 0}
            apps.append([app_row.get(c, 0) for c in app_cols])
            mod_row = {"ID": item_id, "ItemID": item_id, "ItemAppearanceModifierID": 0, "ItemAppearanceID": item_id,
                       "OrderIndex": 0, "TransmogSourceTypeEnum": 0, "Flags": 0}
            mods.append([mod_row.get(c, 0) for c in mod_cols])
            look_rows.append((cid, "slot", equip_slot, item_id))
        print(f"{cid} ({title}): display {display}, outfit {len(pieces)} pieces, "
              f"{sum(1 for r in look_rows if r[0] == cid and r[1] == 'option')} customization choices")

    ids = list(range(FIRST_ID, next_id))
    id_range = f"ID BETWEEN {FIRST_ID} AND {LAST_ID}"
    tables = [("item", item_cols, items), ("item_sparse", sparse_cols, sparses),
              ("item_appearance", app_cols, apps), ("item_modified_appearance", mod_cols, mods)]
    hotfixes = [(HASH[table], i) for table, _, _ in tables for i in ids]
    hotfix_ids = range(FIRST_HOTFIX_ID, FIRST_HOTFIX_ID + len(hotfixes))
    if hotfix_ids and hotfix_ids[-1] > LAST_HOTFIX_ID:
        sys.exit("out of hotfix ids")

    lines = [
        "-- Lore companions' outfits (written by tools/lore_companion_looks.py): a look-only item per piece of each lore",
        "-- creature's outfit (NPCModelItemSlotDisplayInfo of her display's CreatureDisplayInfoExtra), with its own",
        f"-- ItemAppearance and ItemModifiedAppearance (same id). Items {FIRST_ID}-{next_id - 1}; nothing gives them, the",
        "-- worldserver only draws them in a companion's slots (src/modules/LoreCompanions, world lore_companion_look, 099).",
        "-- Apply to the `hotfixes` database; restart worldserver. Clients download the hotfixes at login.",
    ]
    rollback = ["-- Apply to the `hotfixes` database; restart worldserver."]
    for table, cols, rows in tables:
        delete = f"DELETE FROM {table} WHERE {id_range};"
        lines.append(delete)
        if rows:
            lines.append(insert(table, cols, rows))
        rollback.append(delete)
    hotfix_delete = f"DELETE FROM hotfix_data WHERE Id BETWEEN {FIRST_HOTFIX_ID} AND {LAST_HOTFIX_ID};"
    lines.append(hotfix_delete)
    rollback.append(hotfix_delete)
    if hotfixes:
        lines.append("INSERT INTO hotfix_data (Id, UniqueId, TableHash, RecordId, Status, VerifiedBuild) VALUES\n" +
                     ",\n".join(f"  ({h}, {h}, {table_hash}, {record_id}, 1, {VERIFIED_BUILD})"
                                for h, (table_hash, record_id) in zip(hotfix_ids, hotfixes)) + ";")
    Path(f"{OUT_HOTFIX}.sql").write_text("\n".join(lines) + "\n")
    Path(f"{OUT_HOTFIX}.rollback.sql").write_text("\n".join(rollback) + "\n")

    world = [
        "-- Lore companions' looks (written by tools/lore_companion_looks.py): per companion, her lore creature's",
        "-- customization choices (Kind 'option': Slot = ChrCustomizationOption, Value = ChrCustomizationChoice) and the",
        "-- outfit items drawn in her equipment slots (Kind 'slot': Slot = equipment slot, Value = item, from 098).",
        "-- Apply to the `world` database; restart worldserver.",
        "DROP TABLE IF EXISTS `lore_companion_look`;",
        "CREATE TABLE `lore_companion_look` (",
        "  `Companion` VARCHAR(32) NOT NULL,",
        "  `Kind` VARCHAR(8) NOT NULL COMMENT 'option or slot',",
        "  `Slot` INT UNSIGNED NOT NULL,",
        "  `Value` INT UNSIGNED NOT NULL,",
        "  PRIMARY KEY (`Companion`, `Kind`, `Slot`)",
        ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;",
    ]
    if look_rows:
        world.append("INSERT INTO `lore_companion_look` (`Companion`, `Kind`, `Slot`, `Value`) VALUES\n" +
                     ",\n".join("  (" + ", ".join(sql_value(v) for v in row) + ")" for row in look_rows) + ";")
    Path(f"{OUT_WORLD}.sql").write_text("\n".join(world) + "\n")
    Path(f"{OUT_WORLD}.rollback.sql").write_text(
        "-- Apply to the `world` database; restart worldserver.\nDROP TABLE IF EXISTS `lore_companion_look`;\n")
    print(f"items {FIRST_ID}-{next_id - 1}, hotfix_data {hotfix_ids.start}-{hotfix_ids.stop - 1}")


if __name__ == "__main__":
    main()
