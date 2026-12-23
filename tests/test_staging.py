import unittest

from desalination.staging import size_array


class TestStaging(unittest.TestCase):
    def test_baseline_array(self):
        layout = size_array(3214.3, 37.0, 7)
        self.assertEqual(layout.elements, 87)
        self.assertEqual(layout.vessels, 13)
        self.assertGreaterEqual(layout.installed_area_m2, 3214.3)

    def test_rounds_up_to_whole_elements(self):
        layout = size_array(100.0, 37.0, 7)
        self.assertEqual(layout.elements, 3)
        self.assertEqual(layout.vessels, 1)

    def test_exact_fit(self):
        layout = size_array(74.0, 37.0, 7)
        self.assertEqual(layout.elements, 2)
        self.assertAlmostEqual(layout.area_utilization, 1.0)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            size_array(0, 37.0)
        with self.assertRaises(ValueError):
            size_array(100.0, 37.0, 0)


if __name__ == "__main__":
    unittest.main()
