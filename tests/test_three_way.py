"""Regressions for three way."""

import json
import unittest
from itertools import product
from math import prod
from pathlib import Path

from factorcontrastlab import analyze

ROOT = Path(__file__).resolve().parents[1] / "examples"


def example(name="three_way"):
    return json.loads((ROOT / (name + ".json")).read_text(encoding="utf-8"))


class ThreeWayTests(unittest.TestCase):
    def test_published_report_and_input_stability(self):
        data = example()
        self.assertEqual(analyze(data, ROOT), example("three_way.report"))
        self.assertEqual(data, example())

    def test_parity_only_has_a_three_way_contrast(self):
        aggregate = analyze(example(), ROOT)["details"]["aggregate"]
        self.assertEqual([a["mean_effect"] for a in aggregate], [0] * 6 + [4])
        self.assertEqual(
            len(analyze(dict(example(), max_order=1), ROOT)["details"]["aggregate"]), 3
        )

    def test_transform_matches_direct_signed_sums(self):
        names = ["A", "B", "C", "D"]
        data = {"factors": names, "seeds": ["a"], "max_order": 4, "records": []}
        for i, key in enumerate(product([0, 1], repeat=4)):
            data["records"].append(
                {
                    "seed": "a",
                    "levels": dict(zip(names, key, strict=True)),
                    "value": (i * i + 5 * i) % 11,
                }
            )
        data["records"].reverse()
        for item in analyze(data, ROOT)["details"]["aggregate"]:
            factors = item["factors"]
            expected = sum(
                row["value"] * prod(2 * row["levels"][k] - 1 for k in factors)
                for row in data["records"]
            ) / 2 ** (4 - len(factors))
            self.assertEqual(item["mean_effect"], expected)

    def test_incomplete_blocks_higher_order_average(self):
        data = example()
        data["seeds"].append("absent")
        got = analyze(data, ROOT)
        self.assertEqual(got["summary"]["missing_cells"], 8)
        self.assertEqual(got["details"]["aggregate"], [])

    def test_invalid_orders(self):
        for value in (True, 0, 4, 1.5):
            with self.assertRaises(ValueError):
                analyze(dict(example(), max_order=value), ROOT)
