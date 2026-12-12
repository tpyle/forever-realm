-- Apply to the `world` database; restart worldserver (or .reload creature_loot_template).
DELETE FROM creature_loot_template WHERE Entry IN (4463, 435, 615, 485, 440) AND ItemType = 0 AND Item = 209778;
