-- One-off (characters database, worldserver stopped): the main bar of class stances without forms of their own (paladin, hunter,
-- priest, shaman, mage, warlock). Up to now the client paged a stance's main bar by the warrior stance or druid form the
-- character was in (the form stayed on in the stance), so its buttons were saved on those pages (slots 73-120). The core
-- now shows such a form as none in another class's stance (ClassStance::IsFormShown) and the stance's bar is slots 1-12.
-- This copies each set's page buttons into its empty slots 1-12 (the fullest page first, an action once); the page rows stay.
-- Rogue and druid sets keep their pages: Stealth and the druid forms page their bars.
INSERT IGNORE INTO character_action (guid, spec, traitConfigId, button, action, type) VALUES
  (1, 0, -8, 1, 1296017, 0),
  (1, 0, -8, 2, 1302508, 0),
  (1, 0, -8, 3, 1310041, 0),
  (1, 0, -8, 11, 1460, 0),
  (1, 0, -3, 0, 6991, 0),
  (1, 0, -3, 1, 883, 0),
  (1, 0, -3, 2, 3111, 0),
  (1, 0, -3, 8, 1515, 0),
  (1, 0, -3, 3, 982, 0),
  (1, 0, -3, 11, 13163, 0),
  (1, 0, -2, 0, 20271, 0),
  (1, 0, -2, 1, 678, 0),
  (1, 0, -2, 2, 20162, 0),
  (1, 0, -2, 3, 20287, 0),
  (1, 0, -2, 4, 1311649, 0);
