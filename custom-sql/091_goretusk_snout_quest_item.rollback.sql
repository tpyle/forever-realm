-- Apply to the `hotfixes` database; restart worldserver. Bonding 4 is the client's own value, so only the push goes.
DELETE FROM hotfix_data WHERE Id = 81002092;
