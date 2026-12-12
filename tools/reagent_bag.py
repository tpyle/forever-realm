#!/usr/bin/env python3
"""Writes custom-sql/080_crafting_reagent_bag_hotfix.sql (and its rollback): 40 and 64 slot bags for every crafting reagent,
and a plain 64 slot bag.

A profession bag holds what shares a bit of its own BagFamily (Item.cpp ItemCanGoIntoBag, and the client's bag check).
Cloth, thread, meat, elementals, engineering parts, stone and the like have no family bit at all, so no bag could take
them. This gives every crafting reagent a family bit of its own (REAGENT_FAMILY, used by no item before): every Trade
Goods item (class 7) and every item the client marks as used in a tradeskill (Flags2 0x80000000: Light Feather, Black
Diamond, Deviate Fish, Holiday Spices and so on). Their other bits stay, so herb and mining bags still take what they did.

Each bag (BAGS, hotfix only) is a copy of Satchel of Cenarius (22252) as an Engineering Bag (container subclass 4, which
no Classic bag uses; the server needs a profession subclass to check families, and subclass 11 reagent bags only go in
the reagent bag slot), BagFamily = REAGENT_FAMILY. The server takes up to 98 slots (MAX_BAG_SIZE). The client shows "Engineering Bag" on it: the server has no
ItemSubClass hotfix table to rename the subclass. The plain bag (Endless Bag) is a copy of Bottomless Bag (14156), a
regular container (subclass 0, no family) that holds anything. Created with .additem only (no vendor or recipe).

The reagents' records are whole ItemSparse rows, as in 059: a record no hotfix row has yet comes from the client's
ItemSparse.db2 (INSERT IGNORE: an upstream row is kept), then one UPDATE sets the bit. Push IDs are 82000000 + item ID, so
they do not move when the item set changes. Safe to run again; tools/rerun_custom_sql.sh does after an upstream merge.
Each bag's records use its own push IDs; give them new ones if a bag's records change (a client keeps a cached record).

    tools/reagent_bag.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import db2read  # noqa: E402
from reagent_stacks import DBC, ROOT, VERIFIED_BUILD, columns, flat, meta, mysql, sql_value  # noqa: E402

OUT = ROOT / "custom-sql" / "080_crafting_reagent_bag_hotfix"
REAGENT_FAMILY = 0x10000000
USED_IN_A_TRADESKILL = 0x80000000   # Flags2 (ITEM_FLAG2_USED_IN_A_TRADESKILL)
TRADE_GOODS = 7
BAG_DESCRIPTION = "Holds any crafting reagent."
TEMPLATE_BAG = 22252          # Satchel of Cenarius (32 slot herb bag)
ENGINEERING_CONTAINER = 4
RARE, EPIC = 3, 4
PLAIN_TEMPLATE = 14156       # Bottomless Bag (20 slot bag)
# ID, name, slots, quality, item level, sell price, push IDs (Item, ItemSparse), template, subclass, family, description
BAGS = [
    (8104122, "Crafting Reagent Bag", 40, RARE, 70, 40000, (81001898, 81001899),   # above 059's last, 81001897
     TEMPLATE_BAG, ENGINEERING_CONTAINER, REAGENT_FAMILY, BAG_DESCRIPTION),
    (8104123, "Large Crafting Reagent Bag", 64, EPIC, 80, 100000, (81002081, 81002082),   # above 087's 81002080
     TEMPLATE_BAG, ENGINEERING_CONTAINER, REAGENT_FAMILY, BAG_DESCRIPTION),
    (8104124, "Endless Bag", 64, EPIC, 80, 100000, (81002089, 81002090),   # above 090's 81002088
     PLAIN_TEMPLATE, 0, 0, ""),
]
BAG_IDS = [b[0] for b in BAGS]
REAGENT_HOTFIX_BASE = 82000000
HASH = {"item": 1344507586, "item_sparse": 2442913102}


def main():
    item_cols = columns("HOTFIX_SEL_ITEM")
    sparse_cols = columns("HOTFIX_SEL_ITEM_SPARSE")
    items, _ = db2read.read(DBC / "Item.db2", meta("Item"))
    sparse, _ = db2read.read(DBC / "ItemSparse.db2", meta("ItemSparse"))
    records = {i: [i] + flat(v) for i, v in sparse.items()}
    if any(len(r) != len(sparse_cols) for r in records.values()):
        sys.exit("ItemSparse.db2 does not match the item_sparse columns")
    for bag_id in BAG_IDS:
        if bag_id in items or bag_id in sparse:
            sys.exit(f"{bag_id} is already a client item")

    item_class = {i: v[0] for i, v in items.items()}
    for i, c in mysql("SELECT ID, ClassID FROM item"):
        item_class[int(i)] = int(c)
    flags2_at, family_at = sparse_cols.index("Flags2"), sparse_cols.index("BagFamily")
    flags2 = {i: r[flags2_at] & 0xFFFFFFFF for i, r in records.items()}
    hotfixed = set()
    for i, f in mysql("SELECT ID, Flags2 FROM item_sparse"):
        hotfixed.add(int(i))
        flags2[int(i)] = int(f) & 0xFFFFFFFF
    used = 0
    for r in records.values():
        used |= r[family_at] & 0xFFFFFFFF
    if used & REAGENT_FAMILY:
        sys.exit(f"family bit {REAGENT_FAMILY:#x} is already on a client item")

    reagents = sorted(i for i in (set(records) | hotfixed) - set(BAG_IDS)
                      if item_class.get(i) == TRADE_GOODS or flags2.get(i, 0) & USED_IN_A_TRADESKILL)
    if reagents[-1] > 999999:
        sys.exit(f"item {reagents[-1]} does not fit the push IDs {REAGENT_HOTFIX_BASE} + item ID")
    from_db2 = [i for i in reagents if i in records]
    trade_goods = sum(item_class.get(i) == TRADE_GOODS for i in reagents)


    def row(values):
        return "(" + ", ".join(sql_value(v) for v in values + [VERIFIED_BUILD]) + ")"

    def names(cols):
        return ", ".join(f"`{c}`" for c in cols + ["VerifiedBuild"])

    bag_list = ", ".join(f"{b[1]} {b[0]} ({b[2]} slots)" for b in BAGS)
    lines = [
        f"-- Crafting Reagent Bags (written by tools/reagent_bag.py): {bag_list}. The reagent bags hold every crafting reagent; Endless Bag is a plain bag.",
        f"-- Every reagent ({len(reagents)} items: {trade_goods} Trade Goods and {len(reagents) - trade_goods} others the client marks as used in a",
        f"-- tradeskill) gets bag family bit {REAGENT_FAMILY:#x}, the bags' only one; their other bits stay. Reagents without a",
        f"-- hotfix row get their record from the client's ItemSparse.db2 (INSERT IGNORE). The bags copy Satchel of Cenarius",
        f"-- ({TEMPLATE_BAG}) as an Engineering Bag (subclass {ENGINEERING_CONTAINER}). No vendor or recipe: .additem <ID>.",
        "-- Safe to run again. Apply to the `hotfixes` database; restart worldserver. Clients download the hotfixes at login.",
    ]
    for bag_id, name, slots, quality, ilvl, sell, _, template, subclass, family, description in BAGS:
        item = dict(zip(item_cols, [template] + flat(items[template])))
        item.update(ID=bag_id, SubclassID=subclass)
        bag = dict(zip(sparse_cols, records[template]))
        bag.update(ID=bag_id, Display=name, Description=description, ContainerSlots=slots, BagFamily=family,
                   OverallQualityID=quality, ItemLevel=ilvl, SellPrice=sell, BuyPrice=sell * 4)
        lines += [
            f"DELETE FROM item WHERE ID = {bag_id};",
            f"INSERT INTO item ({names(item_cols)}) VALUES {row(list(item.values()))};",
            f"DELETE FROM item_sparse WHERE ID = {bag_id};",
            f"INSERT INTO item_sparse ({names(sparse_cols)}) VALUES {row(list(bag.values()))};",
        ]
    for start in range(0, len(from_db2), 50):
        chunk = from_db2[start:start + 50]
        lines.append(f"INSERT IGNORE INTO item_sparse ({names(sparse_cols)}) VALUES")
        lines += [row(records[i]) + ("," if n + 1 < len(chunk) else ";") for n, i in enumerate(chunk)]
    for start in range(0, len(reagents), 200):
        ids = ", ".join(map(str, reagents[start:start + 200]))
        lines.append(f"UPDATE item_sparse SET BagFamily = BagFamily | {REAGENT_FAMILY} WHERE ID IN ({ids});")
    pushes = []
    for bag_id, *_, (item_push, sparse_push), _template, _subclass, _family, _description in BAGS:
        pushes += [(item_push, HASH["item"], bag_id), (sparse_push, HASH["item_sparse"], bag_id)]
    pushes += [(REAGENT_HOTFIX_BASE + i, HASH["item_sparse"], i) for i in reagents]
    lines.append("INSERT IGNORE INTO hotfix_data (Id, UniqueId, TableHash, RecordId, Status, VerifiedBuild) VALUES")
    lines += [f"({h}, {h}, {t}, {i}, 1, {VERIFIED_BUILD})" + ("," if n + 1 < len(pushes) else ";")
              for n, (h, t, i) in enumerate(pushes)]
    Path(f"{OUT}.sql").write_text("\n".join(lines) + "\n")

    rollback = [
        "-- Apply to the `hotfixes` database; restart worldserver. Takes the bit off again; the reagents' item_sparse rows",
        "-- stay (without it they equal the client's record or upstream's row). Bags already made stay in inventories as",
        "-- items the server no longer knows: delete them first (character item_instance rows of items "
        + ", ".join(map(str, BAG_IDS)) + ").",
        f"DELETE FROM item WHERE ID IN ({', '.join(map(str, BAG_IDS))});",
        f"DELETE FROM item_sparse WHERE ID IN ({', '.join(map(str, BAG_IDS))});",
    ]
    for start in range(0, len(reagents), 200):
        ids = ", ".join(map(str, reagents[start:start + 200]))
        rollback.append(f"UPDATE item_sparse SET BagFamily = BagFamily & ~{REAGENT_FAMILY} WHERE ID IN ({ids});")
    bag_pushes = ", ".join(str(h) for b in BAGS for h in b[6])
    rollback.append(f"DELETE FROM hotfix_data WHERE Id IN ({bag_pushes});")
    rollback.append(f"DELETE FROM hotfix_data WHERE Id BETWEEN {REAGENT_HOTFIX_BASE} AND {REAGENT_HOTFIX_BASE + 999999};")
    Path(f"{OUT}.rollback.sql").write_text("\n".join(rollback) + "\n")
    print(f"bags {BAG_IDS}; {len(reagents)} reagents ({trade_goods} Trade Goods), {len(from_db2)} records from ItemSparse.db2")


if __name__ == "__main__":
    main()
