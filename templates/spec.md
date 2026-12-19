Allow-Files: src/module_a.py, tests/test_module_a.py
Forbid-Files: src/core_config.py
Verify-Cmd: python -m unittest tests/test_module_a.py

## 1. 任务目标
- 一句话说明本次修改要达成的外部可观测行为变化。

## 2. 精确切入点与必须复用的上下文
- 修改位置：`src/module_a.py` 第 45-80 行 `process_items()` 函数附近。
- 必须复用：异常处理请复用 `src/errors.py` 中的 `ValidationError`，禁止新建重复异常类。

## 3. 分步实现规格与避坑清单（核心约束）
- 步骤 1：写明输入输出数据结构、字段名与默认值。
- 步骤 2：写明状态流转与边界分支（空输入、超时、并发锁等）。
- 避坑要求：
  - Windows 下文件读写必须显式指定 `encoding="utf-8"`。
  - 保持原有函数对外返回签名向后兼容，新增信息放在可选字典键中。

## 4. 明确禁止的做法
- 禁止引入任何第三方依赖库。
- 禁止通过删除或弱化现有单元测试断言来凑通过。
- 禁止使用空的 `except Exception: pass` 吞掉底层错误。
