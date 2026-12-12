-- Apply to the `hotfixes` database; restart worldserver.
UPDATE item_sparse SET Bonding = 4 WHERE ID = 2296;
DELETE FROM hotfix_data WHERE Id = 81002091;
