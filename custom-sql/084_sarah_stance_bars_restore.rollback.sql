-- Apply to the `characters` database with Sarah (guid 1) logged out. Takes the 16 restored buttons out again (only where they
-- still hold the restored spell).
DELETE FROM character_action WHERE guid = 1 AND spec = 0 AND traitConfigId = -11 AND button = 83 AND action = 5232 AND type = 0;
DELETE FROM character_action WHERE guid = 1 AND spec = 0 AND traitConfigId = -2 AND button = 0 AND action = 688 AND type = 0;
DELETE FROM character_action WHERE guid = 1 AND spec = 0 AND traitConfigId = -2 AND button = 1 AND action = 425336 AND type = 0;
DELETE FROM character_action WHERE guid = 1 AND spec = 0 AND traitConfigId = -2 AND button = 2 AND action = 17364 AND type = 0;
DELETE FROM character_action WHERE guid = 1 AND spec = 0 AND traitConfigId = -2 AND button = 82 AND action = 1152 AND type = 0;
DELETE FROM character_action WHERE guid = 1 AND spec = 0 AND traitConfigId = -3 AND button = 83 AND action = 13163 AND type = 0;
DELETE FROM character_action WHERE guid = 1 AND spec = 0 AND traitConfigId = -5 AND button = 83 AND action = 1244 AND type = 0;
DELETE FROM character_action WHERE guid = 1 AND spec = 0 AND traitConfigId = -7 AND button = 82 AND action = 8018 AND type = 0;
DELETE FROM character_action WHERE guid = 1 AND spec = 0 AND traitConfigId = -7 AND button = 83 AND action = 324 AND type = 0;
DELETE FROM character_action WHERE guid = 1 AND spec = 0 AND traitConfigId = -8 AND button = 0 AND action = 528 AND type = 0;
DELETE FROM character_action WHERE guid = 1 AND spec = 0 AND traitConfigId = -8 AND button = 81 AND action = 1296017 AND type = 0;
DELETE FROM character_action WHERE guid = 1 AND spec = 0 AND traitConfigId = -8 AND button = 82 AND action = 168 AND type = 0;
DELETE FROM character_action WHERE guid = 1 AND spec = 0 AND traitConfigId = -8 AND button = 83 AND action = 1459 AND type = 0;
DELETE FROM character_action WHERE guid = 1 AND spec = 0 AND traitConfigId = -9 AND button = 81 AND action = 697 AND type = 0;
DELETE FROM character_action WHERE guid = 1 AND spec = 0 AND traitConfigId = -9 AND button = 82 AND action = 688 AND type = 0;
DELETE FROM character_action WHERE guid = 1 AND spec = 0 AND traitConfigId = -9 AND button = 83 AND action = 687 AND type = 0;
