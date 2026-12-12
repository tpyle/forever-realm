-- Apply to the `hotfixes` database; restart worldserver.
DELETE FROM skill_race_class_info WHERE ID = 2618;
DELETE FROM hotfix_data WHERE Id = 81002083;
