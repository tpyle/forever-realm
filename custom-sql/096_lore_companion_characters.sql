-- Lore companions (TrinityCore src/modules/LoreCompanions): the character each companion was made as. The worldserver
-- creates a companion's character, on the bot module's pool account, the first time someone summons her
-- (`.companion summon jaina`), and records it here so she is the same character every time after.
-- A row whose character is gone is ignored, and the character is made again at the next summon.
-- Apply to the `characters` database; restart worldserver. Safe to run again.
CREATE TABLE IF NOT EXISTS `lore_companion_character` (
  `Id` VARCHAR(32) NOT NULL COMMENT 'world.lore_companion.Id',
  `Guid` BIGINT UNSIGNED NOT NULL COMMENT 'characters.guid',
  PRIMARY KEY (`Id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='Lore companions: the character of each';
