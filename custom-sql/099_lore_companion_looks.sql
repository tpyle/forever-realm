-- Lore companions' looks (written by tools/lore_companion_looks.py): per companion, her lore creature's
-- customization choices (Kind 'option': Slot = ChrCustomizationOption, Value = ChrCustomizationChoice) and the
-- outfit items drawn in her equipment slots (Kind 'slot': Slot = equipment slot, Value = item, from 098).
-- Apply to the `world` database; restart worldserver.
DROP TABLE IF EXISTS `lore_companion_look`;
CREATE TABLE `lore_companion_look` (
  `Companion` VARCHAR(32) NOT NULL,
  `Kind` VARCHAR(8) NOT NULL COMMENT 'option or slot',
  `Slot` INT UNSIGNED NOT NULL,
  `Value` INT UNSIGNED NOT NULL,
  PRIMARY KEY (`Companion`, `Kind`, `Slot`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
INSERT INTO `lore_companion_look` (`Companion`, `Kind`, `Slot`, `Value`) VALUES
  ('jaina', 'option', 14, 86),
  ('jaina', 'option', 15, 107),
  ('jaina', 'option', 464, 4160),
  ('jaina', 'option', 526, 5059),
  ('jaina', 'option', 516, 4963),
  ('jaina', 'option', 970, 15677),
  ('jaina', 'option', 16, 136),
  ('jaina', 'option', 17, 162),
  ('jaina', 'option', 501, 4752),
  ('jaina', 'option', 8523, 54353),
  ('jaina', 'option', 8790, 56653),
  ('jaina', 'slot', 2, 8104125),
  ('jaina', 'slot', 3, 8104126),
  ('jaina', 'slot', 5, 8104127),
  ('jaina', 'slot', 6, 8104128),
  ('jaina', 'slot', 7, 8104129),
  ('whitemane', 'option', 14, 95),
  ('whitemane', 'option', 15, 102),
  ('whitemane', 'option', 464, 15744),
  ('whitemane', 'option', 526, 5059),
  ('whitemane', 'option', 516, 4963),
  ('whitemane', 'option', 970, 15672),
  ('whitemane', 'option', 16, 134),
  ('whitemane', 'option', 17, 165),
  ('whitemane', 'option', 501, 4752),
  ('whitemane', 'option', 8523, 54353),
  ('whitemane', 'option', 8790, 56653),
  ('whitemane', 'slot', 0, 8104130),
  ('whitemane', 'slot', 2, 8104131),
  ('whitemane', 'slot', 3, 8104132),
  ('whitemane', 'slot', 4, 8104133),
  ('whitemane', 'slot', 6, 8104134),
  ('whitemane', 'slot', 7, 8104135),
  ('whitemane', 'slot', 9, 8104136),
  ('whitemane', 'slot', 18, 8104137);
