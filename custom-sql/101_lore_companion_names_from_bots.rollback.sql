-- Apply to the `characters` database with the worldserver stopped. Fails on the unique name if the companions exist.
UPDATE characters SET name = 'Brigitte' WHERE guid = 2498 AND name = 'Brigida';
UPDATE characters SET name = 'Moira' WHERE guid = 2428 AND name = 'Moyra';
