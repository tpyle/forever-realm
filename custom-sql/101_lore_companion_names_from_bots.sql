-- Two random world bots (bot pool accounts 250 and 243) had taken the names of lore companions, so the companions could
-- not be created ("name already in use"). The bots take other names; the companions are made on their first summon.
-- Apply to the `characters` database with the worldserver stopped (it caches names at startup).
UPDATE characters SET name = 'Brigida' WHERE guid = 2498 AND name = 'Brigitte';
UPDATE characters SET name = 'Moyra' WHERE guid = 2428 AND name = 'Moira';
