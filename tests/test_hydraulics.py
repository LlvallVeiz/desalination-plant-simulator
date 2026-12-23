import unittest

from desalination import hydraulics


def _energy(erd=True, px=0.96):
    return hydraulics.energy_breakdown(
        feed_flow_m3_h=100.0, recovery=0.45, feed_pressure_bar=59.3,
        module_pressure_drop_bar=2.0, use_energy_recovery=erd,
        px_efficiency=px, hp_pump_efficiency=0.82,
        booster_pump_efficiency=0.80, auxiliary_sec_kwh_m3=0.35)


class TestHydraulics(unittest.TestCase):
    def test_pump_power_known_value(self):
        # 36 m3/h = 0.01 m3/s at 10 bar, eta=1 -> 10 kW.
        self.assertAlmostEqual(hydraulics.pump_power_kw(36, 10, 1.0), 10.0)

    def test_pump_efficiency_penalty(self):
        self.assertGreater(hydraulics.pump_power_kw(36, 10, 0.5),
                           hydraulics.pump_power_kw(36, 10, 1.0))

    def test_erd_saves_substantial_energy(self):
        with_erd, without = _energy(True), _energy(False)
        self.assertLess(with_erd.sec_kwh_m3, without.sec_kwh_m3)
        saving = 1 - with_erd.sec_kwh_m3 / without.sec_kwh_m3
        self.assertGreater(saving, 0.35)

    def test_better_px_less_booster_energy(self):
        self.assertLess(_energy(px=0.98).booster_pump_kw,
                        _energy(px=0.90).booster_pump_kw)

    def test_sec_components_sum(self):
        e = _energy()
        self.assertAlmostEqual(
            e.hp_sec_kwh_m3 + e.booster_sec_kwh_m3
            + e.auxiliary_sec_kwh_m3, e.sec_kwh_m3, places=9)

    def test_invalid_efficiency(self):
        with self.assertRaises(ValueError):
            hydraulics.pump_power_kw(36, 10, 0)


if __name__ == "__main__":
    unittest.main()
