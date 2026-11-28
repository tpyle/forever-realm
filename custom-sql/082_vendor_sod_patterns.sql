-- Apply to the `world` database; no restart needed (`.reload npc_vendor`, or the next start).
-- Takes seven Season of Discovery vendor entries off sale; they came with upstream's world data (VerifiedBuild 0).
-- The client has no record of them ("Retrieving item information") and cannot use them.
--   228303 Pattern: Incandescent Mooncloth Robe (Shen'dralar Provisioner 14371): its robe item does not exist.
--   The rest copy a Classic pattern that the same vendor already sells under its original ID:
--   217244 Crimson Silk Robe (Vizzklick 6568, original 7088), 217258 Enchanter's Cowl (Xizk Goodstitch 2670, 14630),
--   217271 Turtle Scale Gloves (7852, 7854), 217280 Golden Scale Coif (Krinkle Goodsteel 5411, 6047),
--   217282 Moonsteel Broadsword (2482).
DELETE FROM npc_vendor WHERE (entry, item) IN
((14371, 228303), (6568, 217244), (2670, 217258), (7852, 217271), (7854, 217271), (5411, 217280), (2482, 217282));
