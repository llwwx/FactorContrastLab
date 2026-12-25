# FactorContrastLab

**Compute paired factorial main and interaction contrasts without confounded controls.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Interactive local demo

Open [demo/index.html](demo/index.html) in a browser, edit the examples and analyze locally. Factor IDs in the browser demo must be ASCII.

![Actual browser demo](assets/browser.png)

## Why

Require every binary-factor combination for each declared seed, compute effect contrasts using sign-coded levels and equal weighting over other factors. Report missing cells per seed; compute no partial contrasts on incomplete seeds.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
factorcontrastlab examples/clean.json
factorcontrastlab examples/flagged.json --json
```

Or run without installing: `python factorcontrastlab.py examples/clean.json`.

## Input contract

factors list 2–8 unique names; seeds unique strings; records [{seed,levels:{factor:0/1},value}]. All 2^k combinations required for each seed; maximum 100000 cells; report main and pairwise interactions. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from factorcontrastlab import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
factors: 2
seeds: 1
complete_seeds: 1
missing_cells: 0
exit: 0
```
### Flagged fixture

```text
factors: 2
seeds: 1
complete_seeds: 0
missing_cells: 1
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

Descriptive contrast of measured values, not significance. Main effect is mean(high)-mean(low); pairwise interaction is mean difference-of-differences averaged over other factors.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.
