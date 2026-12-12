-- Poisons (skill 40) for every class, as 060 does for Lockpicking: the stock SkillRaceClassInfo row (80) is rogue-only
-- (ClassMask 8), so the client left the skill out of a non-rogue's skill list (Rogue Stance characters who did the
-- Poisons quest). A copy of row 80 (Flags 0x80, SkillTier 586, trainable) for every class (1503) and race (255, Sky
-- Elves 3). Apply to the `hotfixes` database; restart worldserver.
DELETE FROM skill_race_class_info WHERE ID = 2617;
INSERT INTO skill_race_class_info (ID, SkillID, ClassMask, Flags, Availability, MinLevel, SkillTierID, RaceMask1, RaceMask2, VerifiedBuild) VALUES
  (2617, 40, 1503, 128, 0, 0, 586, 255, 3, 70790);
DELETE FROM hotfix_data WHERE Id = 81002080;
INSERT INTO hotfix_data (Id, UniqueId, TableHash, RecordId, Status, VerifiedBuild) VALUES
  (81002080, 81002080, 112059424, 2617, 1, 70790);
