-- Apply to the `characters` database, with worldserver stopped (the character cache loads names at startup).
-- Whitemane's character becomes Sally Whitemane (name Sally, surname Whitemane), as 095 now has her. A character made by a
-- first summon after 095 is already named so; this renames the one made before.
UPDATE characters c JOIN lore_companion_character l ON l.Guid = c.guid
   SET c.name = 'Sally', c.surname = 'Whitemane'
 WHERE l.Id = 'whitemane' AND c.name = 'Whitemane';
