-- Apply to the `world` database; restart worldserver. For the items as well, apply 066 as it was before this change
-- (git history of custom-sql/066_bonus_tomes_hotfix.sql) to `hotfixes`. Rage and energy bonuses already granted stay in
-- characters.character_bonus_stat (stats 25 and 26) and are ignored by a core without them.
DELETE FROM spell_script_names WHERE spell_id IN (8104028, 8104029);
