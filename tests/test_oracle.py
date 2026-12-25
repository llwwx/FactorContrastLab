import unittest
from itertools import product
from pathlib import Path

from factorcontrastlab import analyze


class InteractionOracle(unittest.TestCase):
    def test_three_factor_interaction(self):
        factors = ["A", "B", "C"]
        records = []
        for a, b, c in product((0, 1), repeat=3):
            records.append(
                {
                    "seed": "s",
                    "levels": {"A": a, "B": b, "C": c},
                    "value": 10 + 2 * a + 3 * b + 4 * c + 6 * a * b,
                }
            )
        result = analyze({"factors": factors, "seeds": ["s"], "records": records}, Path("."))
        self.assertEqual(
            [x["mean_effect"] for x in result["details"]["aggregate"]], [5, 6, 4, 6, 0, 0]
        )
