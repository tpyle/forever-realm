#!/usr/bin/env python3
"""Generates server/etc/*.conf from the stock *.conf.dist plus the settings below.

The database password comes from .db_pass (gitignored), so the generated files never
need to be committed. Run it after changing SETTINGS or after a new build installs
new .conf.dist files, then restart the server it changed.

    tools/apply_config.py           write server/etc/*.conf
    tools/apply_config.py --check   only report whether they are up to date
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ETC = ROOT / "server" / "etc"
DB = '"127.0.0.1;3306;trinity;{password};{database}"'

SETTINGS = {
    "worldserver.conf": {
        "LoginDatabaseInfo": DB.replace("{database}", "auth"),
        "WorldDatabaseInfo": DB.replace("{database}", "world"),
        "CharacterDatabaseInfo": DB.replace("{database}", "characters"),
        "HotfixDatabaseInfo": DB.replace("{database}", "hotfixes"),
        "DataDir": '"/opt/wow/forever/server/data"',
        "LogsDir": '"/opt/wow/forever/server/logs"',
        # Realm 70 is "Trinity" in auth.realmlist. Port 8125 leaves 8085 to the WotLK server.
        "RealmID": "70",
        "WorldServerPort": "8125",
        "Realm.CfgContentSetID": "137",
        "Realm.SuperDistrictID": "2",
        # Upstream's auth SQL keeps realm 70 on gamebuild 70707; newer clients join through this list and get their own
        # message numbering per connection (Classic.Build70790.FirstBuild covers every later build). Must match
        # bnetserver.conf, or character creation hangs on the finish button (the client's realm query gets nothing).
        "Realm.AlsoAcceptBuilds": '"70790,70840,70862,70888,70938,70959,71037,71091,71139,71309,71346,71427,71542,71619"',
        # No auth key is known for 70840, 70862 or 70888 (sql/custom/auth/2026_11_*_auth_classic_708*.sql).
        "Network.SkipBuildAuthKeyCheck": "1",
        "Network.EnterEncryptedModeRegionGroup": "8",
        # Every primary profession (the tutor NPC teaches past the client's limit of two).
        "MaxPrimaryTradeSkill": "11",
        # Learns playercreateinfo_spell_custom at creation, e.g. Holy Light for new paladin races.
        "PlayerStart.AllSpells": "1",
        "PlayerSave.Stats.MinLevel": "1",
        # The Forever client's quest log holds 40 (upstream's default is 35, the most MAX_QUEST_LOG_SIZE allows is 40).
        "Quests.LogSize": "40",
        "AccountInstancesPerHour": "5",
        "Classic.GuildFinder": "1",
        "Classic.Shop.Enabled": "1",
        # DBErrors.log only: the console line floods the journal at startup.
        "Logger.sql.sql": "5,DBErrors",
        # World scaling (core WorldScale.h, custom-sql 055): a creature below the player fights, shows and rewards as the
        # player's level. As the WotLK realm's mod-worldscale: scale up only, dungeons and raids too, elites yes, bosses
        # no, aggro as if 5 levels below. Kill experience: half way from what the creature pays a player of its own level
        # to what an equal level creature pays the player (level 1 creature, level 5 player: 50 -> 70, pays 60).
        # Applies to creatures as they spawn.
        "WorldScale.Enable": "1",
        "WorldScale.Dungeons": "1",
        "WorldScale.Raids": "1",
        "WorldScale.AffectElites": "1",
        "WorldScale.AffectWorldBosses": "0",
        # A scaled creature fights and shows as this many levels below the player (never below its own level); 0: at the
        # player's level. Was 2 (an equal level creature made every green one as dangerous as in vanilla at level).
        "WorldScale.LevelsBelow": "0",
        "WorldScale.MinMultiplier": "0.05",
        "WorldScale.MaxMultiplier": "20.0",
        "WorldScale.KillXPFraction": "0.5",
        # Class stances (ClassStance.h, custom-sql 071-072): class trainers sell their class's stance to the other classes;
        # 0 turns the stances off (they stay learned but do nothing, and trainers stop selling them).
        "ClassStance.Enable": "1",
        # 1: a stance class's talents (ForeverStances addon, custom-sql 073) apply at all times; 0: only in its stance
        "ClassStance.TalentsAlwaysActive": "1",
        # 1: stances can be changed in combat too (the ForeverStances addon still swaps bars and keys only after combat)
        "ClassStance.AllowInCombat": "0",
        # 1: one pool of talent points for the real class and all stance classes (the client's own talent window then shows
        # points spent on stances as unspent; the server refuses to spend them there). 0: a full pool per class.
        "ClassStance.SharedTalentPoints": "0",
        # 1: the server keeps the main bar and the stance and form bars per class stance and swaps them at a stance change (the other
        # bars are shared); 0: one set for every stance. Up to ForeverStances 1.4 the addon swapped them on the client.
        "ClassStance.SeparateActionBars": "1",
        # Spells of a known class that are cast in any stance (or none), space separated; 75 Auto Shot. The ForeverStances
        # addon reads this line too (tools/class_stance_addon_data.py) and does not grey them.
        "ClassStance.AnyStanceSpells": "75",
        # Recipes also use reagents from the character's bank (bank tab and bank bags), from anywhere, as on retail (Spell.cpp).
        "Crafting.ReagentsFromBank": "1",
        # Lore companions (TrinityCore src/modules/LoreCompanions, custom-sql 095-096; bots build only): `.companion summon
        # jaina`. The stock .dist has none of these; they are written here so they can be tuned. Chances are percent per
        # event; a companion speaks at most once per CooldownSeconds (+-50%), a party hears one line per GroupGapSeconds.
        "LoreCompanions.Enable": "1",
        "LoreCompanions.MaxPerPlayer": "4",
        "LoreCompanions.JoinTimeoutSeconds": "90",
        "LoreCompanions.JoinGraceSeconds": "20",
        "LoreCompanions.CooldownSeconds": "45",
        "LoreCompanions.GroupGapSeconds": "12",
        "LoreCompanions.IdleMinSeconds": "240",
        "LoreCompanions.IdleMaxSeconds": "480",
        "LoreCompanions.ReplyDelayMs": "3500",
        "LoreCompanions.ReplyDelayPerCharMs": "20",
        "LoreCompanions.Chance.ZoneEnter": "60",
        "LoreCompanions.Chance.QuestAccept": "30",
        "LoreCompanions.Chance.QuestComplete": "45",
        "LoreCompanions.Chance.Combat": "10",
        "LoreCompanions.Chance.CombatNotable": "60",
        "LoreCompanions.Chance.Kill": "6",
        "LoreCompanions.Chance.KillNotable": "60",
        "LoreCompanions.Chance.Death": "100",
        "LoreCompanions.Chance.Revived": "80",
        "LoreCompanions.Chance.AllyDown": "80",
        "LoreCompanions.Chance.Idle": "100",
        "WorldScale.Aggro.LevelsBelow": "5",
        # Upstream 0.1.39's dungeon carry block compares the party's highest level with the creature's own vanilla level, not the
        # scaled one: with WorldScale.Dungeons every dungeon below the player would pay no kill experience. Off.
        "Classic.DungeonCarryXpBlock": "0",
        # Quests at the level cap still pay gold for their experience (vanilla; upstream 0.1.39 made it 0 as on WoW Forever live).
        # Rate.XP.DungeonKill stays at upstream's 0.6 (WoW Forever live since 2026-11-08; the dist said 1.8 before 0.1.39).
        "Rate.Quest.Money.Max.Level.Reward": "1",
        # Quests (custom-sql 057): the client shows a quest at the player's level (never below its own); one below the player
        # pays half way from its experience at its own level to a quest of the player's level (level 4 quest, level 6 player).
        "WorldScale.Quests": "1",
        "WorldScale.QuestXPFraction": "0.5",
        # Kill experience in a group: each member earns what they would alone (the WotLK realm's setting), not a share
        # of the group's. Nothing still for a creature that is gray to them.
        "WorldScale.GroupXPSplit": "0",
        # Experience at 0.8 of the stock rate (asked for 2026-12-12). Rate.XP.Kill applies on top of Rate.XP.DungeonKill, so a
        # dungeon kill pays 0.6 * 0.8.
        "Rate.XP.Kill": "0.8",
        "Rate.XP.Quest": "0.8",
        "Rate.XP.Explore": "0.8",
        # Bonus loot (core BonusLoot.h, custom-sql 066-067): Tomes that grant +1 of a bonus stat or a talent point, rolled once
        # per kill. Stat Tome: percent chance by the creature's kind (boss = dungeon encounter, dungeon or world boss).
        # Tome of Talent: its own roll from anything. None from gray creatures, critters, minus mobs, totems or summons.
        "BonusLoot.Enable": "1",
        "BonusLoot.StatTome.Normal": "1.0",
        "BonusLoot.StatTome.Elite": "2.0",
        "BonusLoot.StatTome.Rare": "2.0",
        "BonusLoot.StatTome.RareElite": "3.0",
        "BonusLoot.StatTome.Boss": "10.0",
        "BonusLoot.TalentTome": "0.1",
        # Cross-faction: Alliance and Horde can group, guild, trade and share channels and calendar invites (the WotLK
        # realm allows the same). The auction house is already shared by default.
        "AllowTwoSide.Interaction.Group": "1",
        "AllowTwoSide.Interaction.Guild": "1",
        "AllowTwoSide.Interaction.Channel": "1",
        "AllowTwoSide.Interaction.Calendar": "1",
        "AllowTwoSide.Trade": "1",
        # Auction house bot, seller only, from upstream's vanilla preset (TrinityCore/doc/ahbot): stock vanilla-era items
        # priced by the market prices of 0.1.38 (auctionhousebot_market_price, 4139 items, median lowest buyouts on the
        # live Forever realms), the value curve for items without one, never below vendor price. Every auctioneer is on
        # the Neutral house (AllowTwoSide.Interaction.Auction = 1, the dist default), so only that one is stocked. Sellers
        # are 12 bare level-60 characters of account 2000000001 (no real account). The buyer stays off: it would buy the
        # players' own listings. Amounts are three times the preset's (1500/1500/600/100).
        # 0.1.40 turned area looting off by default (one corpse per loot window, as on live); kept on as it was here.
        "Loot.EnableAELoot": "1",
        # Find Herbs, Find Minerals and Find Treasure stay on together, and alongside one creature tracking (0.1.41; needs a restart).
        "Classic.StackResourceTracking": "1",
        "AuctionHouseBot.Seller.Enabled": "1",
        "AuctionHouseBot.Account": "2000000001",
        "AuctionHouseBot.Sellers.Count": "12",
        "AuctionHouseBot.Vanilla.Only": "1",
        "AuctionHouseBot.Vanilla.MarketPrices": "1",
        "AuctionHouseBot.Vanilla.ValueCurve": "1",
        "AuctionHouseBot.Vanilla.ValueCurve.Green": "28",
        "AuctionHouseBot.Vanilla.ValueCurve.Blue": "110",
        "AuctionHouseBot.Vanilla.ValueCurve.Epic": "900",
        "AuctionHouseBot.Alliance.Items.Amount.Ratio": "0",
        "AuctionHouseBot.Horde.Items.Amount.Ratio": "0",
        "AuctionHouseBot.Neutral.Items.Amount.Ratio": "100",
        "AuctionHouseBot.Items.Amount.Gray": "0",
        "AuctionHouseBot.Items.Amount.White": "4500",
        "AuctionHouseBot.Items.Amount.Green": "4500",
        "AuctionHouseBot.Items.Amount.Blue": "1800",
        "AuctionHouseBot.Items.Amount.Purple": "300",
        "AuctionHouseBot.Items.Vendor": "1",
        "AuctionHouseBot.Items.Loot": "1",
        "AuctionHouseBot.Items.Crafted": "1",
        "AuctionHouseBot.Items.Crafted.MinStock": "1",
        "AuctionHouseBot.Class.WeightByPoolSize": "1",
        "AuctionHouseBot.Bind.Pickup": "0",
    },
    "bnetserver.conf": {
        "LoginDatabaseInfo": DB.replace("{database}", "auth"),
        "LogsDir": '"/opt/wow/forever/server/logs"',
        # Let's Encrypt certificate, copied in by tools/letsencrypt/forever-bnet.sh.
        "CertificatesFile": '"./wow.cert.pem"',
        "PrivateKeyFile": '"./wow.key.pem"',
        "LoginREST.ExternalAddress": "wow.thomaspyle.com",
        "LoginREST.LocalAddress": "wow.thomaspyle.com",
        "Realm.CfgContentSetID": "137",
        "Realm.SuperDistrictID": "2",
        # Same list as worldserver.conf (realm 70 is on 70707).
        "Realm.AlsoAcceptBuilds": '"70790,70840,70862,70888,70938,70959,71037,71091,71139,71309,71346,71427,71542,71619"',
    },
}

SETTING_LINE = re.compile(r"^([A-Za-z][\w.]*)\s*=")

# The bot module (TrinityCore branch "bots", built with -DBUILD_PLAYERBOT_V2=1). Its config is worldserver.conf.d/
# playerbot.conf: the module's playerbot.conf.dist with the defaults the forever-bots build ships as active zz-*.conf files
# (world bots, dungeon finder bots, logging), all copied in as worldserver.conf.d/*.conf.dist at deploy. Every *.conf in
# worldserver.conf.d loads after worldserver.conf and wins over it, so their auction house bot settings are left out: ours
# above stay. BOT_SETTINGS go on top. Without playerbot.conf.dist (a build without the module) nothing is written.
BOT_CONF = "worldserver.conf.d/playerbot.conf"
BOT_OVERLAYS = ["zz-0-playerbot-defaults.conf", "zz-forever-bots.conf", "zz-forever-classic-log.conf",
                "zz-forever-lfg.conf"]
BOT_SKIPPED = ("AuctionHouseBot.", "Appender.Playerbot")   # Appender.Playerbot: the .dist's one rotates the log
BOT_SETTINGS = {}


def bot_settings():
    settings = {}
    for name in BOT_OVERLAYS:
        path = ETC / "worldserver.conf.d" / f"{name}.dist"
        if not path.exists():
            continue
        for line in path.read_text().splitlines():
            match = SETTING_LINE.match(line)
            if match and not match.group(1).startswith(BOT_SKIPPED):
                settings[match.group(1)] = line.split("=", 1)[1].strip()
    settings.update(BOT_SETTINGS)
    return settings


def render(dist_text, settings, password):
    """Returns dist_text with each setting replaced, or appended when the .dist lacks it."""
    values = {key: value.replace("{password}", password) for key, value in settings.items()}
    pending = dict(values)
    lines = []
    for line in dist_text.splitlines():
        match = SETTING_LINE.match(line)
        if match and match.group(1) in values:
            key = match.group(1)
            if key not in pending:
                sys.exit(f"{key} appears twice in the .dist file")
            line = f"{key} = {pending.pop(key)}"
        lines.append(line)

    if pending:
        lines += ["", "# Settings the stock .conf.dist does not have, added by tools/apply_config.py"]
        lines += [f"{key} = {value}" for key, value in pending.items()]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="report differences without writing")
    args = parser.parse_args()

    password = (ROOT / ".db_pass").read_text().strip()
    stale = False
    configs = dict(SETTINGS)
    if (ETC / f"{BOT_CONF}.dist").exists():
        configs[BOT_CONF] = bot_settings()
    for name, settings in configs.items():
        target = ETC / name
        text = render((ETC / f"{name}.dist").read_text(), settings, password)
        if target.exists() and target.read_text() == text:
            print(f"{name}: up to date")
            continue

        stale = True
        if args.check:
            print(f"{name}: differs")
        else:
            target.write_text(text)
            target.chmod(0o600)
            print(f"{name}: written (restart its server to apply)")

    return 1 if args.check and stale else 0


if __name__ == "__main__":
    sys.exit(main())
