# LocStat

[![GitHub](https://img.shields.io/badge/GitHub-RealBibus%2FLocStat-181717?logo=github)](https://github.com/RealBibus/LocStat)
[![Stable](https://img.shields.io/badge/Stable-feature--complete-lightgrey)](https://github.com/RealBibus/LocStat)
[![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)](https://www.python.org/)

**Count lines of code and number of script files in a project.**

## Features

- Counts total, code, comment and blank lines per language
- Counts number of script files
- Skips `node_modules`, `.venv`, `dist`, `build`, `.git`, etc.
- Custom excludes: `-e folder_name`
- Filter by extension: `--ext .py --ext .ts`
- Per-file breakdown: `--files`
- JSON output: `--json`

## Install

```bash
git clone https://github.com/RealBibus/LocStat.git
cd LocStat
pip install -e .
```

Or just run from the project root:

```bash
python -m locstat .
```

## Usage

```text
locstat [path] [options]
```

### Examples

```bash
locstat .
locstat . -e docs -e .cache
locstat . --ext .py --ext .ts
locstat . --files
locstat . --json
```

### Example output

```text
Language      Files   Total    Code  Comments   Blank
------------  -----  ------  ------  --------  ------
Python            8    1420    1105       180     135
JavaScript        3     420     340        40      40
TOTAL            11    1840    1445       220     175

Scripts: 11   Lines: 1840   Code: 1445   Comments: 220   Blank: 175
```

## Default excludes

`.git`, `node_modules`, `venv`, `.venv`, `__pycache__`, `.pytest_cache`,
`dist`, `build`, `.next`, `.nuxt`, `target`, `vendor`, `.idea`, `.vscode`,
`coverage`, `htmlcov` and more.

## License

Licensed under the [RealBibus Source-Available License 1.0](LICENSE). Non-commercial use requires attribution to RealBibus. Commercial use requires prior written agreement and a revenue share of 2–5%.

---

Stable - feature-complete, no further updates planned.
