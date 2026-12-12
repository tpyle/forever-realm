-- Summoner's Salt (209778) for Earning Your Salt (78091, collect 14 from Blackrock Summoners in Redridge). Upstream has it
-- only on Incinerator Gar'im (214519), one spawn with a 10 minute respawn. As on Wowhead: every Blackrock Summoner kill
-- (4463), 10% from Blackrock Champions (435) and Trackers (615), 5% from Outrunners (485) and Grunts (440).
-- Quest drops only. Gar'im's row stays.
-- Apply to the `world` database; restart worldserver (or .reload creature_loot_template).
DELETE FROM creature_loot_template WHERE Entry IN (4463, 435, 615, 485, 440) AND ItemType = 0 AND Item = 209778;
INSERT INTO creature_loot_template (Entry, ItemType, Item, Chance, QuestRequired, LootMode, GroupId, MinCount, MaxCount, Comment) VALUES
(4463, 0, 209778, 100, 1, 1, 0, 1, 1, 'Blackrock Summoner: Summoner''s Salt (quest 78091), every kill'),
(435, 0, 209778, 10, 1, 1, 0, 1, 1, 'Blackrock Champion: Summoner''s Salt (quest 78091)'),
(615, 0, 209778, 10, 1, 1, 0, 1, 1, 'Blackrock Tracker: Summoner''s Salt (quest 78091)'),
(485, 0, 209778, 5, 1, 1, 0, 1, 1, 'Blackrock Outrunner: Summoner''s Salt (quest 78091)'),
(440, 0, 209778, 5, 1, 1, 0, 1, 1, 'Blackrock Grunt: Summoner''s Salt (quest 78091)');
