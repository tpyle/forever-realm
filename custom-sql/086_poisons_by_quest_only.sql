-- Poisons (2842) only from the level 20 rogue quests, as in vanilla: Klaven's Tower (2359, reward spell 364159) for the
-- Alliance and Hinott's Assistance (2480, reward spell 2995) for the Horde. Rogue trainer 26 also sold it at level 20.
-- Characters who know it keep it. Apply to the `world` database; restart worldserver (or .reload trainer).
DELETE FROM trainer_spell WHERE TrainerId = 26 AND SpellId = 2842;
