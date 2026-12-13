-- Apply to the `characters` database, with worldserver stopped. Puts back the name 096's first summon gave her.
UPDATE characters c JOIN lore_companion_character l ON l.Guid = c.guid
   SET c.name = 'Whitemane', c.surname = ''
 WHERE l.Id = 'whitemane' AND c.name = 'Sally';
