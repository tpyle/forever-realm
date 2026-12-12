-- Armor proficiencies (Plate Mail 293, Mail 413, Leather 414, Cloth 415, Shield 433) for every class, as 087 for Poisons:
-- their stock SkillRaceClassInfo rows (21, 145-148, 246) only cover the classes that start with them, so the client left
-- them out of the skill list of a stance user who learned them. Copies for every class (1503) and race (255, Sky Elves 3)
-- with Flags 0x80, Availability 0 (not learned at creation) and MinLevel 0. The class skill lines (Fire, Combat...) are
-- left out on purpose: the client hides those for the character's own class too. Apply to the `hotfixes` database;
-- restart worldserver.
DELETE FROM skill_race_class_info WHERE ID IN (2619, 2620, 2621, 2622, 2623);
INSERT INTO skill_race_class_info (ID, SkillID, ClassMask, Flags, Availability, MinLevel, SkillTierID, RaceMask1, RaceMask2, VerifiedBuild) VALUES
  (2619, 293, 1503, 128, 0, 0, 0, 255, 3, 70790),   -- Plate Mail
  (2620, 413, 1503, 128, 0, 0, 0, 255, 3, 70790),   -- Mail
  (2621, 414, 1503, 128, 0, 0, 0, 255, 3, 70790),   -- Leather
  (2622, 415, 1503, 128, 0, 0, 0, 255, 3, 70790),   -- Cloth
  (2623, 433, 1503, 128, 0, 0, 0, 255, 3, 70790);   -- Shield
DELETE FROM hotfix_data WHERE Id BETWEEN 81002084 AND 81002088;
INSERT INTO hotfix_data (Id, UniqueId, TableHash, RecordId, Status, VerifiedBuild) VALUES
  (81002084, 81002084, 112059424, 2619, 1, 70790),
  (81002085, 81002085, 112059424, 2620, 1, 70790),
  (81002086, 81002086, 112059424, 2621, 1, 70790),
  (81002087, 81002087, 112059424, 2622, 1, 70790),
  (81002088, 81002088, 112059424, 2623, 1, 70790);
