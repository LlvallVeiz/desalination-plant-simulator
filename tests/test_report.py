import unittest

from desalination import PlantConfig, scenarios, simulate
from desalination.report import format_result, markdown_report, scenario_table


class TestReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = PlantConfig()
        cls.result = simulate(cls.config)

    def test_format_result_mentions_key_outputs(self):
        text = format_result(self.config, self.result)
        for token in ("Permeate", "SEC", "OPEX", "Feed pressure"):
            self.assertIn(token, text)

    def test_scenario_table_rows(self):
        table = scenario_table(scenarios.run_scenarios())
        self.assertEqual(len(table.splitlines()), 2 + 5)

    def test_markdown_report_sections(self):
        text = markdown_report(self.config, self.result,
                               scenarios.run_scenarios())
        for token in ("## Operating point", "## Validation",
                      "## Scenario comparison", "PASS"):
            self.assertIn(token, text)


if __name__ == "__main__":
    unittest.main()
