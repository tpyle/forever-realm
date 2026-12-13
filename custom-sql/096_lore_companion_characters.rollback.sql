-- Rollback of 096_lore_companion_characters.sql. Apply to the `characters` database with worldserver stopped.
-- The companions' characters stay on the bot pool account; delete them by name (Jaina, Whitemane) if wanted.
DROP TABLE IF EXISTS `lore_companion_character`;
