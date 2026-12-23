import unittest

from desalination import feedwater


class TestOsmoticPressure(unittest.TestCase):
    def test_seawater_osmotic_pressure_about_27_bar(self):
        self.assertAlmostEqual(
            feedwater.osmotic_pressure_bar(35_000, 25), 27.0, delta=1.5)

    def test_zero_tds_zero_pressure(self):
        self.assertEqual(feedwater.osmotic_pressure_bar(0), 0.0)

    def test_pressure_rises_with_tds(self):
        self.assertLess(feedwater.osmotic_pressure_bar(3_000),
                        feedwater.osmotic_pressure_bar(35_000))

    def test_pressure_rises_with_temperature(self):
        self.assertLess(feedwater.osmotic_pressure_bar(35_000, 10),
                        feedwater.osmotic_pressure_bar(35_000, 35))

    def test_brackish_pressure_low(self):
        self.assertLess(feedwater.osmotic_pressure_bar(3_000), 3.0)

    def test_negative_tds_rejected(self):
        with self.assertRaises(ValueError):
            feedwater.osmotic_pressure_bar(-1)


class TestClassificationAndAverages(unittest.TestCase):
    def test_classification_bands(self):
        self.assertIn("drinking", feedwater.classify_water(300))
        self.assertEqual(feedwater.classify_water(3_000), "brackish")
        self.assertIn("seawater", feedwater.classify_water(35_000))

    def test_average_feed_side_above_feed(self):
        avg = feedwater.average_feed_side_tds(35_000, 0.45)
        self.assertGreater(avg, 35_000)
        self.assertLess(avg, 63_470)  # below brine concentration

    def test_average_rises_with_recovery(self):
        self.assertLess(feedwater.average_feed_side_tds(35_000, 0.3),
                        feedwater.average_feed_side_tds(35_000, 0.6))

    def test_concentrate_tds_salt_balance(self):
        brine = feedwater.concentrate_tds(35_000, 200, 0.45)
        self.assertAlmostEqual(0.45 * 200 + 0.55 * brine, 35_000, places=6)

    def test_invalid_recovery_rejected(self):
        with self.assertRaises(ValueError):
            feedwater.average_feed_side_tds(35_000, 1.0)


if __name__ == "__main__":
    unittest.main()
