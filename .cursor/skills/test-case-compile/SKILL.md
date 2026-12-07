---
name: test-case-compile
description: >-
  把已评审的 YAML 用例编译为禅道/Excel CSV、Postman/Apifox 集合、httpyac、
  pytest 骨架、Playwright 骨架。Use when exporting 禅道, MeterSphere, Excel,
  Postman, Apifox, httpyac, pytest, Playwright, or generating automation stubs.
---

# 用例编译（按需）

只在用户明确要求导出或生成脚本时使用。写用例过程中不要主动倒出代码。

## 前置

1. `cases/<module>/suite.yaml` 的 `review.status` 必须是 `approved`。否则拒绝，让用户先跑 `test-case-review`。
2. 先跑 `python scripts/tcase.py validate cases/<module>`。
3. YAML 仍是唯一真相。生成物放 `.export/` 或用户指定目录，默认不要覆盖手写测试，除非用户要求写进 `tests/`。

## 命令

```bash
python scripts/tcase.py validate cases/<module>
python scripts/tcase.py export-csv cases/<module> -o .export/zentao.csv
python scripts/tcase.py export-http cases/<module> -o .export/api.http
python scripts/tcase.py export-postman cases/<module> -o .export/postman.json
python scripts/tcase.py export-pytest cases/<module> -o .export/pytest
python scripts/tcase.py export-playwright cases/<module> -o .export/playwright
```

CSV 列（兼容 Excel，并可导入禅道 / MeterSphere）：用例编号、用例标题、所属模块、用例类型、优先级、前置条件、步骤、预期、关键词、需求追溯、接口或旅程。

## 生成物规则

- **httpyac / Postman**：只编译 `layer: api`（async 里带 HTTP 回调的也可）。Oracle 变成状态码与 JSON 断言注释；做不到的副作用写成 `# MANUAL`。
- **pytest**：函数名 = 用例 id 小写替换；每个 test 以 docstring 保存中文标题；未实现的副作用 `pytest.skip` 并写明缺什么。
- **Playwright**：只编译 `layer: functional`。步骤变成 `test.step("中文动作")`；**不要发明选择器**，用 `test.skip` + 注释「补 locator」。
- 优先级映射到禅道：P0→1，P1→2，P2→3，P3→4。

## 禁止

- 为了让脚本能跑而改写 YAML 的 Oracle
- 把选择器写回 suite.yaml
- 编译 `rejected` 或 `draft` suite（用户说 `--allow-draft` 除外，并在回复里警告）
