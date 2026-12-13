-- Rollback of 095_lore_companions.sql. Apply to the `world` database; restart worldserver.
DROP TABLE IF EXISTS `lore_companion_reply`;
DROP TABLE IF EXISTS `lore_companion_text`;
DROP TABLE IF EXISTS `lore_companion`;
