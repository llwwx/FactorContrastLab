<div align="center">

<img src="assets/banner.zh-CN.svg" alt="FactorContrastLab · 改变 C 后，A 和 B 的二乘二取值图样反转" width="100%">

**分析二水平析因试验的主效应与高阶交互，汇总前先列出各随机种子缺失的处理组合。**

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/FactorContrastLab/actions/workflows/ci.yml)

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

</div>

两两交互都为零时，还可能遗漏什么？[将最高阶数从二调至三](demo/index.html)，查看新出现的交互，并检查各随机种子的组合是否齐全。

[查看英文桌面截图](assets/browser.png)

## 一分钟上手 · 两两交互为零，三者联合仍有作用

在三因素奇偶实验中，所有主效应与两两交互均为零。设置 `"max_order":3` 可看到三阶对比为 4。打开[演示](demo/index.html) 点击 **Three-way interaction** 即可复现。

在仓库根目录使用 Python 3.11+，无需安装。

```bash
python factorcontrastlab.py examples/three_way.json --json
```

[完整输入](examples/three_way.json) · [完整报告](examples/three_way.report.json) · 退出码 `0` · `details.aggregate[6]`

```json
{"factors": ["A", "B", "C"], "mean_effect": 4.0}
```

取 1 至因素数的整数，默认 2。对未选因素取平均，对选中因素做高水平减低水平，逐维组合。k 阶对比是 k 重差分，量级会随阶数变化。任一种子缺少单元格时仍不输出跨种子均值。结果是描述性估计，不包含显著性检验。

<img src="assets/demo.zh-CN.svg" alt="three_way.json 的终端结果及退出码 0" width="100%">

## 为什么用 FactorContrastLab

- 某个种子缺少处理组合。
- 主效应被混杂。
- 交互效应在不完整的单元格上求平均。

<img src="assets/concept.zh-CN.svg" alt="改变 C 后，A 和 B 的二乘二取值图样反转" width="100%">

行对应 A，列对应 B。C = 0 时 A × B 对比为 −2，C = 1 时为 +2，三阶差分为 **2 − (−2) = 4**。

## 快速开始

[观看中文演示](assets/walkthrough.zh-CN.mp4) · 13.5 秒，无声，中文字幕。

下载仓库后，在浏览器中打开 [demo/index.html](demo/index.html)，可选择内置样例或直接修改输入。

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python factorcontrastlab.py examples/clean.json
python -m pip install .
factorcontrastlab examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
factorcontrastlab examples/flagged.json
```

## 工作原理

对每个种子核对所有二值因素组合。主效应为水平 1 的均值减去水平 0 的均值。二阶交互为另一因素在高、低水平下该主效应之差，其他因素的各组合等权平均。

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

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

预期摘要

```json
{
  "factors": 2,
  "seeds": 2,
  "complete_seeds": 1,
  "missing_cells": 4
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
factorcontrastlab examples/clean.json --json > report.json
```

## 输入与输出

`factors` 列出 2 至 8 个不同名称，`seeds` 列出至少一个不重复的字符串。`records` 每项提供已声明的 `seed`、将全部因素映射到整数 0 或 1 的 `levels`，以及有限数值 `value`。种子数乘以 2 的因素数次方不得超过 100,000 个单元。重复单元属于输入错误。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `factors` | 数组 (2) | 数组 (2) |
| `seeds` | 数组 (1) | 数组 (1) |
| `records` | 数组 (4) | 数组 (3) |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `factors` | `2` | `2` |
| `seeds` | `1` | `1` |
| `complete_seeds` | `1` | `0` |
| `missing_cells` | `0` | `1` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
factorcontrastlab [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

不完整种子会列出缺失单元，不计算部分对比。完整种子仍保留各自的结果，只有全部种子完整时才会给出跨种子均值。对比结果仅作描述，因果解释取决于实验设计。

## 开发验证

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，零运行依赖，版本 0.1.0，Ruff 0.17.8，0BSD" height="22">

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
