import unittest

from desalination import PlantConfig, simulate
from desalination import scenarios
from desalination.validation import all_passed, validate_result


class TestValidation(unittest.TestCase):
    def test_baseline_passes_all_literature_checks(self):
        config = PlantConfig()
        checks = validate_result(config, simulate(config))
        self.assertTrue(all_passed(checks),
                        [c for c in checks if not c.passed])

    def test_brackish_passes(self):
        config = scenarios.get_scenario("brackish")
        checks = validate_result(config, simulate(config))
        self.assertTrue(all_passed(checks),
                        [c for c in checks if not c.passed])

    def test_checks_have_details(self):
        config = PlantConfig()
        for check in validate_result(config, simulate(config)):
            self.assertTrue(check.name)
            self.assertTrue(check.detail)


if __name__ == "__main__":
    unittest.main()
