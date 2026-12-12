-- Apply to the `world` database; restart worldserver (or .reload creature_loot_template).
UPDATE creature_loot_template SET QuestRequired = 0 WHERE Entry IN (345, 547) AND ItemType = 0 AND Item = 2296;
