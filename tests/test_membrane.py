import unittest

from desalination import membrane
from desalination.config import BRACKISH_MEMBRANE, SEAWATER_MEMBRANE


class TestMembraneTransport(unittest.TestCase):
    def test_flux_proportional_to_ndp(self):
        self.assertAlmostEqual(membrane.water_flux_lmh(0.9, 10), 9.0)
        self.assertAlmostEqual(
            membrane.net_driving_pressure_bar(9.0, 0.9), 10.0)

    def test_fouling_reduces_effective_a(self):
        clean = membrane.effective_a(SEAWATER_MEMBRANE, 25, 1.0)
        fouled = membrane.effective_a(SEAWATER_MEMBRANE, 25, 0.6)
        self.assertAlmostEqual(fouled, 0.6 * clean)

    def test_warm_water_more_permeable(self):
        self.assertLess(membrane.effective_a(SEAWATER_MEMBRANE, 15, 0.85),
                        membrane.effective_a(SEAWATER_MEMBRANE, 32, 0.85))

    def test_salt_permeability_rises_faster_with_temperature(self):
        ratio_a = (membrane.temperature_correction_a(35)
                   / membrane.temperature_correction_a(25))
        ratio_b = (membrane.temperature_correction_b(35)
                   / membrane.temperature_correction_b(25))
        self.assertGreater(ratio_b, ratio_a)

    def test_permeate_tds_solution_diffusion(self):
        cp = membrane.permeate_tds_mg_l(0.055, 52_000, 14.0)
        self.assertGreater(cp, 100)
        self.assertLess(cp, 500)

    def test_higher_flux_dilutes_permeate_salt(self):
        self.assertGreater(membrane.permeate_tds_mg_l(0.055, 52_000, 8),
                           membrane.permeate_tds_mg_l(0.055, 52_000, 20))

    def test_brackish_membrane_more_permeable(self):
        self.assertGreater(
            BRACKISH_MEMBRANE.water_permeability_a_lmh_per_bar,
            SEAWATER_MEMBRANE.water_permeability_a_lmh_per_bar)

    def test_salt_rejection(self):
        self.assertAlmostEqual(membrane.salt_rejection(35_000, 350), 0.99)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            membrane.net_driving_pressure_bar(10, 0)
        with self.assertRaises(ValueError):
            membrane.permeate_tds_mg_l(0.05, 50_000, 0)


if __name__ == "__main__":
    unittest.main()
