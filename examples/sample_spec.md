Allow-Files: calculator.py, test_calculator.py
Forbid-Files: README.md
Verify-Cmd: python -m unittest test_calculator.py

## 1. 任务目标
在 `calculator.py` 中新增支持安全除法与百分比表达式求值的 `safe_divide(a, b, default=None)` 函数，并在 `test_calculator.py` 补齐边界单测。

## 2. 精确切入点与复用要求
- `calculator.py`：在现有算术函数末尾追加 `safe_divide`。
- 参数类型：支持 `int | float`；若传入 `bool` 类型必须抛出 `TypeError`（注意 Python 中 `bool` 是 `int` 的子类，必须用 `isinstance(x, bool)` 先拦截！）。

## 3. 具体实现规格与避坑约束
- 当 `b == 0`（含 `0.0`）时，若调用方未显式要求抛错，返回 `default`（默认为 `None`），不得抛出 `ZeroDivisionError`。
- 正常情况下返回 `float(a) / float(b)`。
- 避坑：禁止修改 `calculator.py` 中已有的 `add` / `subtract` 函数签名。

## 4. 单元测试要求
- 在 `test_calculator.py` 中覆盖：正常整除/浮点除、`b=0` 返回默认 `None`、`b=0` 返回自定义 `default=0.0`、传入 `True`/`False` 抛出 `TypeError` 四种用例。
