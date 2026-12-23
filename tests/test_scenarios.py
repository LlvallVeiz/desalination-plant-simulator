import unittest

from desalination import scenarios, simulate


class TestScenarios(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = scenarios.run_scenarios()

    def test_headline_scenarios_present(self):
        self.assertEqual(list(self.results), scenarios.HEADLINE_SCENARIOS)

    def test_heavy_fouling_costs_energy(self):
        self.assertGreater(self.results["heavy-fouling"].sec_kwh_m3,
                           self.results["baseline"].sec_kwh_m3)
        self.assertGreater(self.results["heavy-fouling"].feed_pressure_bar,
                           self.results["baseline"].feed_pressure_bar)

    def test_high_recovery_more_permeate_more_pressure(self):
        high, base = self.results["high-recovery"], self.results["baseline"]
        self.assertGreater(high.permeate_flow_m3_h, base.permeate_flow_m3_h)
        self.assertGreater(high.feed_pressure_bar, base.feed_pressure_bar)

    def test_brackish_far_cheaper_than_seawater(self):
        brackish = self.results["brackish"]
        self.assertLess(brackish.sec_kwh_m3, 1.5)
        self.assertLess(brackish.feed_pressure_bar, 20)
        self.assertLess(brackish.permeate_tds_mg_l, 100)

    def test_warm_feed_saves_pressure_loses_quality(self):
        warm, base = self.results["warm-feed"], self.results["baseline"]
        self.assertLess(warm.feed_pressure_bar, base.feed_pressure_bar)
        self.assertGreater(warm.permeate_tds_mg_l, base.permeate_tds_mg_l)

    def test_no_erd_scenario(self):
        result = simulate(scenarios.get_scenario("no-erd"))
        self.assertGreater(result.sec_kwh_m3, 4.0)
        self.assertEqual(result.booster_pump_kw, 0.0)

    def test_unknown_scenario_rejected(self):
        with self.assertRaises(ValueError):
            scenarios.get_scenario("does-not-exist")

    def test_sweeps_are_monotonic_where_expected(self):
        pressures = [r.feed_pressure_bar
                     for _, r in scenarios.sweep_recovery()]
        self.assertEqual(pressures, sorted(pressures))
        fouling_secs = [r.sec_kwh_m3 for _, r in scenarios.sweep_fouling()]
        self.assertEqual(fouling_secs, sorted(fouling_secs))

    def test_fouling_timeline_cleaning_drops_sec(self):
        timeline = scenarios.fouling_timeline(days=90)
        by_day = {day: r for day, _, r in timeline}
        self.assertLess(by_day[45.0].sec_kwh_m3, by_day[44.0].sec_kwh_m3)


if __name__ == "__main__":
    unittest.main()
