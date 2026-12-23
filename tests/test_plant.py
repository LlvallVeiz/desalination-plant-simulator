import unittest

from desalination import PlantConfig, simulate


class TestBaselinePlant(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = PlantConfig()
        cls.result = simulate(cls.config)

    def test_flows_and_recovery(self):
        r = self.result
        self.assertAlmostEqual(r.permeate_flow_m3_h, 45.0)
        self.assertAlmostEqual(r.brine_flow_m3_h, 55.0)
        self.assertAlmostEqual(r.permeate_m3_day, 1080.0)

    def test_water_balance_closes(self):
        self.assertAlmostEqual(self.result.water_balance_error_m3_h, 0.0,
                               places=9)

    def test_salt_balance_closes(self):
        self.assertAlmostEqual(self.result.salt_balance_error_kg_h, 0.0,
                               places=6)

    def test_sec_in_swro_literature_band(self):
        self.assertGreaterEqual(self.result.sec_kwh_m3, 2.5)
        self.assertLessEqual(self.result.sec_kwh_m3, 4.0)

    def test_permeate_below_500_mg_l(self):
        self.assertLess(self.result.permeate_tds_mg_l, 500)

    def test_feed_pressure_swro_range(self):
        self.assertGreaterEqual(self.result.feed_pressure_bar, 50)
        self.assertLessEqual(self.result.feed_pressure_bar, 70)
        self.assertFalse(self.result.exceeds_pressure_limit)

    def test_brine_concentrated_about_twofold(self):
        ratio = self.result.brine_tds_mg_l / self.result.feed_tds_mg_l
        self.assertGreater(ratio, 1.7)
        self.assertLess(ratio, 2.0)

    def test_salt_rejection_above_98_percent(self):
        self.assertGreater(self.result.salt_rejection_percent, 98.0)

    def test_erd_saving_reported(self):
        self.assertGreater(self.result.erd_saving_percent, 35)
        self.assertGreater(self.result.sec_without_erd_kwh_m3,
                           self.result.sec_kwh_m3)


class TestMonotonicity(unittest.TestCase):
    def test_higher_recovery_higher_pressure_and_brine_tds(self):
        low = simulate(PlantConfig(recovery=0.35))
        high = simulate(PlantConfig(recovery=0.55))
        self.assertLess(low.feed_pressure_bar, high.feed_pressure_bar)
        self.assertLess(low.brine_tds_mg_l, high.brine_tds_mg_l)
        self.assertLess(low.permeate_tds_mg_l, high.permeate_tds_mg_l)

    def test_fouling_raises_pressure_and_sec(self):
        clean = simulate(PlantConfig(fouling_factor=0.95))
        fouled = simulate(PlantConfig(fouling_factor=0.60))
        self.assertLess(clean.feed_pressure_bar, fouled.feed_pressure_bar)
        self.assertLess(clean.sec_kwh_m3, fouled.sec_kwh_m3)

    def test_higher_feed_tds_higher_pressure(self):
        low = simulate(PlantConfig(feed_tds_mg_l=25_000))
        high = simulate(PlantConfig(feed_tds_mg_l=42_000))
        self.assertLess(low.feed_pressure_bar, high.feed_pressure_bar)

    def test_warm_feed_lower_pressure_worse_rejection(self):
        cold = simulate(PlantConfig(temperature_c=15))
        warm = simulate(PlantConfig(temperature_c=32))
        self.assertGreater(cold.feed_pressure_bar, warm.feed_pressure_bar)
        self.assertLess(cold.permeate_tds_mg_l, warm.permeate_tds_mg_l)

    def test_sec_u_shaped_in_recovery(self):
        secs = [simulate(PlantConfig(recovery=y)).sec_kwh_m3
                for y in (0.30, 0.40, 0.50, 0.60)]
        self.assertLess(secs[1], secs[0])   # falls first ...
        self.assertLess(secs[1], secs[3])   # ... then rises


class TestConfigValidation(unittest.TestCase):
    def test_invalid_recovery(self):
        with self.assertRaises(ValueError):
            PlantConfig(recovery=0.95)

    def test_invalid_tds(self):
        with self.assertRaises(ValueError):
            PlantConfig(feed_tds_mg_l=90_000)

    def test_invalid_fouling(self):
        with self.assertRaises(ValueError):
            PlantConfig(fouling_factor=1.2)


if __name__ == "__main__":
    unittest.main()
