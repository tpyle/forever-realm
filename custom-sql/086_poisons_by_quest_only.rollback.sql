-- Apply to the `world` database; restart worldserver (or .reload trainer).
DELETE FROM trainer_spell WHERE TrainerId = 26 AND SpellId = 2842;
INSERT INTO trainer_spell (TrainerId, SpellId, MoneyCost, ReqSkillLine, ReqSkillRank, ReqAbility1, ReqAbility2, ReqAbility3, ReqLevel, VerifiedBuild)
VALUES (26, 2842, 0, 0, 0, 0, 0, 0, 20, 0);
