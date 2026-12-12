-- Gnomish and Goblin Engineering on one character: the two chains were one exclusive group each step (ExclusiveGroup
-- 3526: the nine Goblin/Gnome Engineering openers; 3638: the three The Pledge of Secrecy), so finishing one side's quest
-- closed the other's. Each side gets its own groups; the variants of a side (per faction/start NPC) stay exclusive with
-- each other. Show Your Work (3639 Goblin, 3641/3643 Gnome) teaches 20222 / 20219; nothing else excludes them.
-- Apply to the `world` database; restart worldserver (or .reload quest_template).
UPDATE quest_template_addon SET ExclusiveGroup = 3526 WHERE ID IN (3526, 3629, 3633, 4181);        -- Goblin Engineering
UPDATE quest_template_addon SET ExclusiveGroup = 3630 WHERE ID IN (3630, 3632, 3634, 3635, 3637);  -- Gnome Engineering
UPDATE quest_template_addon SET ExclusiveGroup = 0 WHERE ID = 3638;                                -- Pledge (Goblin)
UPDATE quest_template_addon SET ExclusiveGroup = 3640 WHERE ID IN (3640, 3642);                    -- Pledge (Gnome)
