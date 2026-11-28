-- Apply to the `world` database; `.reload npc_vendor` (or restart). Puts the seven vendor rows back.
DELETE FROM npc_vendor WHERE (entry, item) IN
((14371, 228303), (6568, 217244), (2670, 217258), (7852, 217271), (7854, 217271), (5411, 217280), (2482, 217282));
INSERT INTO npc_vendor (entry, slot, item, maxcount, incrtime, ExtendedCost, type, BonusListIDs, PlayerConditionID, IgnoreFiltering, VerifiedBuild) VALUES
(6568, 3, 217244, 0, 0, 0, 1, '', 0, 0, 0),
(2670, 19, 217258, 0, 0, 0, 1, '', 0, 0, 0),
(7852, 1, 217271, 0, 0, 0, 1, '', 0, 0, 0),
(7854, 6, 217271, 0, 0, 0, 1, '', 0, 0, 0),
(5411, 8, 217280, 0, 0, 0, 1, '', 0, 0, 0),
(2482, 3, 217282, 0, 0, 0, 1, '', 0, 0, 0),
(14371, 1, 228303, 0, 0, 0, 1, '', 0, 0, 0);
