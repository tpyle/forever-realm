-- Great Goretusk Snout (2296) is no quest item: it is Redridge Goulash's (92) objective, but a cooking reagent that drops
-- (Goretusks 345, 547) with or without the quest. The client's ItemSparse has Bonding 4 (quest item), so it showed
-- "Quest Item". Bonding 0 on its hotfix row (080 gives it one), and a new push ID so clients replace their cached record.
-- The only reagent with Bonding 4. Apply to the `hotfixes` database (after 080); restart worldserver.
UPDATE item_sparse SET Bonding = 0 WHERE ID = 2296;
DELETE FROM hotfix_data WHERE Id = 81002091;
INSERT INTO hotfix_data (Id, UniqueId, TableHash, RecordId, Status, VerifiedBuild) VALUES
  (81002091, 81002091, 2442913102, 2296, 1, 70790);
