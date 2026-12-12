#!/usr/bin/env python3
"""Writes client-addon/ForeverStances/Data/PetFood.lua: each item's pet food type, as the server has it.

A Hunter Stance pet's owner is no hunter to the client, so C_PetInfo.CanPetEatItem says no to every item and Feed Pet
highlights no food in the bags (PetHappiness.lua). The addon answers it from this table and the pet's diet from the stable.

The server's food type (ObjectMgr LoadItemTemplates): Item.ItemPetFoodID from the client's Item.db2 or a hotfixes.item row,
else world.item_template_addon.FoodType. The names are ItemPetFood's (1 Meat .. 8 Raw Fish), in English: the diet the
addon compares them with is the client's text, so other client languages would need their own.

    tools/pet_food_data.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import db2read  # noqa: E402
from reagent_stacks import DBC, ROOT, flat, meta, mysql  # noqa: E402

OUT = ROOT / "client-addon" / "ForeverStances" / "Data" / "PetFood.lua"
NAMES = {1: "Meat", 2: "Fish", 3: "Cheese", 4: "Bread", 5: "Fungus", 6: "Fruit", 7: "Raw Meat", 8: "Raw Fish"}
PET_FOOD_FIELD = 5   # Item: ClassID, SubclassID, Material, InventoryType, SheatheType, ItemPetFoodID


def main():
    items, _ = db2read.read(DBC / "Item.db2", meta("Item"))
    food = {i: flat(v)[PET_FOOD_FIELD] for i, v in items.items()}
    for i, f in mysql("SELECT ID, ItemPetFoodID FROM item"):
        food[int(i)] = int(f)
    for i, f in mysql("SELECT Id, FoodType FROM world.item_template_addon WHERE FoodType > 0"):
        if food.get(int(i), 0) <= 0:
            food[int(i)] = int(f)
    food = {i: f for i, f in sorted(food.items()) if f in NAMES}

    lines = [
        "-- written by tools/pet_food_data.py: item ID -> pet food type (the server's), and the types' names",
        "local _, ns = ...",
        "ns.petFoodNames = { " + ", ".join(f'"{NAMES[k]}"' for k in sorted(NAMES)) + " }",
        "ns.petFood = {",
    ]
    ids = list(food.items())
    for start in range(0, len(ids), 10):
        lines.append("    " + " ".join(f"[{i}]={f}," for i, f in ids[start:start + 10]))
    lines.append("}")
    OUT.write_text("\n".join(lines) + "\n")
    print(f"{len(food)} items")


if __name__ == "__main__":
    main()
