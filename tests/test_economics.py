import unittest

from desalination import PlantConfig, simulate
from desalination.economics import CostAssumptions, operating_cost


class TestEconomics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = PlantConfig()
        cls.result = simulate(cls.config)
        cls.opex = operating_cost(cls.config, cls.result)

    def test_opex_components_sum(self):
        o = self.opex
        self.assertAlmostEqual(
            o.energy_usd_m3 + o.membrane_usd_m3 + o.chemicals_usd_m3
            + o.maintenance_usd_m3, o.total_usd_m3, places=9)

    def test_energy_is_largest_component(self):
        o = self.opex
        self.assertGreater(o.energy_usd_m3, o.membrane_usd_m3)
        self.assertGreater(o.energy_usd_m3, o.chemicals_usd_m3)

    def test_total_opex_plausible(self):
        self.assertGreater(self.opex.total_usd_m3, 0.25)
        self.assertLess(self.opex.total_usd_m3, 0.80)

    def test_higher_electricity_price_higher_opex(self):
        expensive = operating_cost(
            self.config, self.result,
            CostAssumptions(electricity_price_usd_kwh=0.30))
        self.assertGreater(expensive.total_usd_m3, self.opex.total_usd_m3)

    def test_annual_production(self):
        expected = 45.0 * 8760 * 0.92
        self.assertAlmostEqual(self.opex.annual_permeate_m3, expected)

    def test_invalid_costs_rejected(self):
        with self.assertRaises(ValueError):
            CostAssumptions(membrane_life_years=0)


if __name__ == "__main__":
    unittest.main()
