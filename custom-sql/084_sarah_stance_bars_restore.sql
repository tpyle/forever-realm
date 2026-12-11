-- Apply to the `characters` database with Sarah (guid 1) logged out; no restart. One-off.
-- Puts back 16 class stance action buttons Sarah lost when ForeverStances 1.5 sent the addon's old (1.4) bar layouts once:
-- ClassStance's BARSET upload replaces a stance's whole saved set, so the server's newer bars were overwritten (the main
-- and stance bars of keys -2 paladin, -3 hunter, -5 priest, -7 shaman, -8 mage, -9 warlock, -11 druid). The rows are those
-- of server/backups/pre-0.1.39-20261122-1733-characters.sql.gz that the 2026-12-04 backup no longer had. INSERT IGNORE:
-- a slot used since keeps what is there.
INSERT IGNORE INTO character_action (guid, spec, traitConfigId, button, action, type) VALUES
(1, 0, -11, 83, 5232, 0),
(1, 0, -2, 0, 688, 0),
(1, 0, -2, 1, 425336, 0),
(1, 0, -2, 2, 17364, 0),
(1, 0, -2, 82, 1152, 0),
(1, 0, -3, 83, 13163, 0),
(1, 0, -5, 83, 1244, 0),
(1, 0, -7, 82, 8018, 0),
(1, 0, -7, 83, 324, 0),
(1, 0, -8, 0, 528, 0),
(1, 0, -8, 81, 1296017, 0),
(1, 0, -8, 82, 168, 0),
(1, 0, -8, 83, 1459, 0),
(1, 0, -9, 81, 697, 0),
(1, 0, -9, 82, 688, 0),
(1, 0, -9, 83, 687, 0);
