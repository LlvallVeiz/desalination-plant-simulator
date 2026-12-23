import unittest

from desalination.fouling import (FoulingProfile, cleaning_days,
                                  fouling_factor_at, fouling_series)


class TestFouling(unittest.TestCase):
    def setUp(self):
        self.profile = FoulingProfile()

    def test_starts_at_initial_factor(self):
        self.assertAlmostEqual(fouling_factor_at(self.profile, 0),
                               self.profile.initial_factor)

    def test_declines_between_cleanings(self):
        self.assertGreater(fouling_factor_at(self.profile, 5),
                           fouling_factor_at(self.profile, 40))

    def test_cleaning_restores_permeability(self):
        before = fouling_factor_at(self.profile, 44)
        after = fouling_factor_at(self.profile, 45)
        self.assertGreater(after, before)

    def test_irreversible_fouling_cycle_starts_decline(self):
        starts = [fouling_factor_at(self.profile, d)
                  for d in (0, 45, 90, 135)]
        self.assertEqual(starts, sorted(starts, reverse=True))
        self.assertLess(starts[-1], starts[0])

    def test_never_below_floor(self):
        for _, ff in fouling_series(self.profile, 365):
            self.assertGreaterEqual(ff, self.profile.floor_factor - 1e-9)
            self.assertLessEqual(ff, 1.0)

    def test_series_length_and_cleaning_days(self):
        self.assertEqual(len(fouling_series(self.profile, 180)), 181)
        self.assertEqual(cleaning_days(self.profile, 180),
                         [45.0, 90.0, 135.0, 180.0])

    def test_invalid_profile_rejected(self):
        with self.assertRaises(ValueError):
            FoulingProfile(initial_factor=0.5, floor_factor=0.6)
        with self.assertRaises(ValueError):
            fouling_factor_at(self.profile, -1)


if __name__ == "__main__":
    unittest.main()
