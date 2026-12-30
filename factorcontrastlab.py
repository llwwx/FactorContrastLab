"""Compute paired factorial main and interaction contrasts without confounded controls."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "FactorContrastLab"
TAGLINE = "Compute paired factorial main and interaction contrasts without confounded controls."


def _contrasts(factors, cells, max_order):
    """Apply pairwise means and half-differences, one binary factor at a time."""
    from itertools import combinations

    n = len(factors)
    values = [cells[key] for key in sorted(cells)]
    for axis in range(n):
        stride = 1 << axis
        for base in range(0, len(values), 2 * stride):
            for low in range(base, base + stride):
                high = low + stride
                a, b = values[low] / 2, values[high] / 2
                values[low], values[high] = a + b, b - a
    for width in range(1, max_order + 1):
        for indices in combinations(range(n), width):
            mask = sum(1 << (n - 1 - i) for i in indices)
            # Each requested contrast uses a difference rather than a half-difference.
            effect = num(values[mask] * (2**width))
            yield {"factors": [factors[i] for i in indices], "effect": effect}


def analyze(data, base_dir):
    from itertools import product

    f = data["factors"]
    seeds = data["seeds"]

    def valid(v):
        return (
            isinstance(v, list)
            and all(isinstance(k, str) and k for k in v)
            and len(v) == len(set(v))
        )

    if (
        not valid(f)
        or not 2 <= len(f) <= 8
        or not valid(seeds)
        or not seeds
        or len(seeds) * 2 ** len(f) > 100000
    ):
        raise ValueError("invalid design")
    max_order = integer(data.get("max_order", 2), 1, len(f))
    cells = {s: {} for s in seeds}
    universe = set(product((0, 1), repeat=len(f)))
    for r in rows(data, "records"):
        s = r["seed"]
        lev = r["levels"]
        v = num(r["value"])
        if (
            not isinstance(s, str)
            or s not in cells
            or not isinstance(lev, dict)
            or lev.keys() != set(f)
        ):
            raise ValueError("invalid cell")
        key = tuple(integer(lev[k], 0, 1) for k in f)
        if key in cells[s]:
            raise ValueError("duplicate cell")
        cells[s][key] = v
    incomplete = []
    effects = []
    for s in seeds:
        c = cells[s]
        missing = sorted(universe - c.keys())
        if missing:
            incomplete.append(
                {"seed": s, "missing": [dict(zip(f, x, strict=True)) for x in missing]}
            )
            continue
        out = list(_contrasts(f, c, max_order))
        effects.append({"seed": s, "contrasts": out})
    avg = []
    if effects and not incomplete:
        for j, r in enumerate(effects[0]["contrasts"]):
            avg.append(
                {
                    "factors": r["factors"],
                    "mean_effect": math.fsum(
                        e["contrasts"][j]["effect"] / len(effects) for e in effects
                    ),
                }
            )
    return report(
        not incomplete,
        {
            "factors": len(f),
            "seeds": len(seeds),
            "complete_seeds": len(effects),
            "missing_cells": sum(len(x["missing"]) for x in incomplete),
        },
        {"missing": incomplete, "per_seed": effects, "aggregate": avg},
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, OverflowError, OSError, RecursionError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
