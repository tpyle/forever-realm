-- Apply to the `auth` database; restart bnetserver and worldserver (they read build_info only at startup).
-- WoW Forever client 1.60.1.71346 (the launcher updated it on 2026-12-11; bnetserver logged "application_version: 71346" and
-- disconnected it, "You have been disconnected"). Added the way upstream's 2026_12_05_70_auth_classic_71309.sql added 71309:
-- a build_info row, plus 71346 in Realm.AlsoAcceptBuilds (tools/apply_config.py). No auth key is known: keep
-- Network.SkipBuildAuthKeyCheck = 1. Drop this once upstream ships its own 71346 file. Safe to run again.
DELETE FROM `build_info` WHERE `build`=71346;
INSERT INTO `build_info` (`build`,`majorVersion`,`minorVersion`,`bugfixVersion`,`hotfixVersion`) VALUES
(71346,1,60,1,NULL);
