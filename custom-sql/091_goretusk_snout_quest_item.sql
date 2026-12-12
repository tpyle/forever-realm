-- Great Goretusk Snout (2296) stays a quest item (Bonding 4, as the client's ItemSparse has it): only Redridge Goulash (92)
-- asks for it; the Redridge Goulash recipe (2547) takes Crisp Spider Meat and Tough Condor Meat. An earlier 091 set
-- Bonding 0 under push ID 81002091; this puts 4 back under a new push ID (81002092), so a client that cached the Bonding 0
-- record takes the record again. 092 makes its drop quest-only. Apply to the `hotfixes` database; restart worldserver.
UPDATE item_sparse SET Bonding = 4 WHERE ID = 2296;
DELETE FROM hotfix_data WHERE Id IN (81002091, 81002092);
INSERT INTO hotfix_data (Id, UniqueId, TableHash, RecordId, Status, VerifiedBuild) VALUES
  (81002092, 81002092, 2442913102, 2296, 1, 70790);
