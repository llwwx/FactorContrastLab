<div align="center">

<img src="assets/banner.svg" alt="FactorContrastLab · Changing C reverses the two-by-two pattern of A and B" width="100%">

**Explore main effects and higher-order interactions in binary factorial experiments, with incomplete seed grids reported before pooling.**

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/FactorContrastLab/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

What if every pairwise comparison is zero? [Set the maximum order to two, then three](demo/index.html) to see which interaction appears and check that every seed has a complete grid.

[Open the desktop preview](assets/browser.png)

## One minute · A three-way effect hidden by every pair

In a complete three-factor parity experiment, every main and pairwise effect is zero. Set `"max_order":3` to expose the joint contrast of 4. Try **Three-way interaction** in the [demo](demo/index.html).

Run from the checkout with Python 3.11+. No install needed.

```bash
python factorcontrastlab.py examples/three_way.json --json
```

[Input](examples/three_way.json) · [Full report](examples/three_way.report.json) · Exit `0` · `details.aggregate[6]`

```json
{"factors": ["A", "B", "C"], "mean_effect": 4.0}
```

Choose an integer from 1 through the factor count, default 2. Repeated means and differences average over unselected factors and contrast high minus low on selected factors. A k-way contrast is a k-fold difference, so its scale depends on order. Incomplete seeds still block cross-seed averages. These are descriptive estimates without significance tests.

<img src="assets/demo.svg" alt="three_way.json · FactorContrastLab terminal output and exit 0" width="100%">

## Why FactorContrastLab?

- One seed misses a treatment.
- A main effect is confounded.
- An interaction is averaged over incomplete cells.

<img src="assets/concept.svg" alt="Changing C reverses the two-by-two pattern of A and B" width="100%">

Rows encode A, columns encode B. At C = 0 the A × B contrast is −2, and at C = 1 it is +2. The three-way difference is **2 − (−2) = 4**.

## Quick start

[Watch the walkthrough](assets/walkthrough.mp4) · 13.5 seconds, silent with English captions.

Open [demo/index.html](demo/index.html) locally in your browser. Select either fixture or edit the input.

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python factorcontrastlab.py examples/clean.json
python -m pip install .
factorcontrastlab examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
factorcontrastlab examples/flagged.json
```

## How it works

Check each seed against every binary factor combination. A main effect is the mean at level 1 minus the mean at level 0. A pairwise interaction is the difference between those effects at the other factor’s high and low levels, averaging equally over all remaining factors.

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from factorcontrastlab import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["seeds"] = ["s0", "s1"]
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "factors": 2,
  "seeds": 2,
  "complete_seeds": 1,
  "missing_cells": 4
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
factorcontrastlab examples/clean.json --json > report.json
```

## Input and output

List 2–8 distinct names in `factors` and one or more unique strings in `seeds`. Each entry in `records` supplies a declared `seed`, `levels` mapping every factor to integer 0 or 1, and a finite numeric `value`. The design size, seed count times 2 raised to the factor count, cannot exceed 100,000 cells. Duplicate cells are invalid.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `factors` | array (2) | array (2) |
| `seeds` | array (1) | array (1) |
| `records` | array (4) | array (3) |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `factors` | `2` | `2` |
| `seeds` | `1` | `1` |
| `complete_seeds` | `1` | `0` |
| `missing_cells` | `0` | `1` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
factorcontrastlab [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Incomplete seeds list missing cells and produce no partial contrasts. Complete seeds keep their individual results, but a cross-seed mean requires every seed to be complete. The contrasts are descriptive. Causal interpretation depends on the experimental design.

## Development

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
