-- Apply to the `characters` database, with worldserver stopped. One-off, safe to run again.
-- Tyrande's first login (before the core let lore characters keep a reserved name) failed the load-time name check,
-- which flagged her for a forced rename (at_login 1), and a flagged character never loads. Clears that flag on the lore
-- companions' characters; the core no longer sets it on them (ObjectMgr::SetReservedNameAllowed).
UPDATE characters c JOIN lore_companion_character l ON l.Guid = c.guid
   SET c.at_login = c.at_login & ~1;
