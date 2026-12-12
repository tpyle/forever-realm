-- Tome of Rage (8104028) and Tome of Energy (8104029): +1 maximum rage or energy (cs_bonusstats.cpp, stats rage and
-- energy). Their items and spells are in 066 (tools/bonus_tomes.py, regenerated with them; push IDs 81001900-81002079).
-- Apply 066 to `hotfixes` and this to the `world` database; restart worldserver.
DELETE FROM spell_script_names WHERE spell_id IN (8104028, 8104029);
INSERT INTO spell_script_names (spell_id, ScriptName) VALUES
  (8104028, 'spell_bonus_tome_stat'), (8104029, 'spell_bonus_tome_stat');
