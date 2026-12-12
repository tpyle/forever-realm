-- Great Goretusk Snout (2296) only drops for Redridge Goulash (92), as a quest drop: the VMaNGOS rows for Bellygrub (345)
-- and Great Goretusk (547) had QuestRequired 0, so the quest item kept dropping without the quest (091 keeps it a quest
-- item). Apply to the `world` database; restart worldserver (or .reload creature_loot_template).
UPDATE creature_loot_template SET QuestRequired = 1 WHERE Entry IN (345, 547) AND ItemType = 0 AND Item = 2296;
