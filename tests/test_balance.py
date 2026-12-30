import json
import tempfile
import unittest
from pathlib import Path
from balance import Upgrade, simulate, load_config, main


class BalanceTests(unittest.TestCase):
    def test_rounding_and_leftover(self):
        rows = simulate(0, 3, [Upgrade("A", 10, 2), Upgrade("B", 7, 0)])
        self.assertEqual((rows[0].wait, rows[0].cash, rows[0].rate), (4, 2, 5))
        self.assertEqual((rows[1].wait, rows[1].elapsed, rows[1].cash), (1, 5, 0))

    def test_exact_purchase(self):
        self.assertEqual(simulate(0, 10, [Upgrade("A", 100, 0)])[0].wait, 10)

    def test_affordable_without_income(self):
        self.assertEqual(simulate(10, 0, [Upgrade("A", 10, 5)])[0].wait, 0)

    def test_unreachable(self):
        with self.assertRaisesRegex(ValueError, "Unreachable"):
            simulate(0, 0, [Upgrade("A", 1, 1)])

    def test_free_upgrade_unlocks_income(self):
        rows = simulate(0, 0, [Upgrade("A", 0, 5), Upgrade("B", 10, 0)])
        self.assertEqual(rows[1].elapsed, 2)

    def test_invalid_integer(self):
        for value in [-1, True, 1.5, "10"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                simulate(value, 1, [])

    def test_duplicate_names(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text(json.dumps({"starting_cash": 0, "starting_income": 1,
                "upgrades": [{"name": "A", "cost": 1, "income": 1}] * 2}))
            with self.assertRaises(ValueError):
                load_config(path)

    def test_csv_export(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "out.csv"
            config = Path(__file__).resolve().parents[1] / "examples" / "simulator.json"
            self.assertEqual(main([str(config), "--csv", str(path)]), 0)
            rows = path.read_text().splitlines()
            self.assertEqual(len(rows), 6)
            self.assertIn("SLOW", rows[-1])

    def test_empty_plan(self):
        self.assertEqual(simulate(0, 0, []), [])


if __name__ == "__main__":
    unittest.main()
