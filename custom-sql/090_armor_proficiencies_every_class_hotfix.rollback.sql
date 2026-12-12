-- Apply to the `hotfixes` database; restart worldserver.
DELETE FROM skill_race_class_info WHERE ID IN (2619, 2620, 2621, 2622, 2623);
DELETE FROM hotfix_data WHERE Id BETWEEN 81002084 AND 81002088;
