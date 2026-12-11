-- Apply to the `auth` database; restart bnetserver and worldserver. Also take 71346 out of Realm.AlsoAcceptBuilds.
DELETE FROM `build_info` WHERE `build`=71346;
