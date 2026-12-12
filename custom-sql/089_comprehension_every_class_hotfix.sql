-- Comprehension (skill 3012, deciphering the mage's scrolls) for every class, as 087 for Poisons and 060 for Lockpicking:
-- the stock SkillRaceClassInfo row (2551) is mage-only (ClassMask 128), so the client left the skill out of a non-mage's
-- skill list (Mage Stance characters, 078). A copy of row 2551 (Flags 0x80, MinLevel 6) for every class (1503) and race
-- (255, Sky Elves 3). Apply to the `hotfixes` database; restart worldserver.
DELETE FROM skill_race_class_info WHERE ID = 2618;
INSERT INTO skill_race_class_info (ID, SkillID, ClassMask, Flags, Availability, MinLevel, SkillTierID, RaceMask1, RaceMask2, VerifiedBuild) VALUES
  (2618, 3012, 1503, 128, 0, 6, 0, 255, 3, 70790);
DELETE FROM hotfix_data WHERE Id = 81002083;
INSERT INTO hotfix_data (Id, UniqueId, TableHash, RecordId, Status, VerifiedBuild) VALUES
  (81002083, 81002083, 112059424, 2618, 1, 70790);
