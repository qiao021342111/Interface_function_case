---
name: test-case-compile
description: >-
  在人确认用例通过之后，把 YAML 导出到 .export/（禅道 CSV、Postman/Apifox、
  httpyac、pytest、Playwright）。再得到同意才同步进 tests/。Use when the user
  says 导出, 导出禅道, 生成脚本, Postman, pytest, Playwright, 进 tests, or 同步到测试目录.
---

# 用例编译（人开口才做）

人用自然语言说即可，不设斜杠命令。写用例过程中不要走本 Skill。

## 两道人的门

1. **一次确认（解开「要不要出代码」）：** `review.status=approved` 且 `review.confirmed_by=human`。没有则拒绝，提示先确认这版用例。
2. **导出到 `.export/`：** 人再说「导出 / 导出禅道 / 给我 Postman / 生成 pytest / 生成 Playwright」。生成物只进 `.export/`，不要写进 `tests/`。功能评审用的 `.xlsx` 在写用例时已经放到 `cases/<module>/`，不要等这道门。
3. **再同意才进 `tests/`：** 人再说「进 tests / 同步到测试目录 / 正式入库自动化」。这时才 `promote`。没说就停在 `.export/`。

同一句话里既确认又要求导出（「通过，帮我导出禅道」）视为门 1 + 门 2 一起开，仍不自动进 `tests/`。

## 前置

1. 当前项目若没有 `scripts/tcase.py`，从本插件仓库复制过去（仓库根目录 `scripts/tcase.py`，或本 Skill 的 `scripts/tcase.py`）。
2. 先跑 `python scripts/tcase.py validate cases/<module>`。
3. 导出命令的 `-o` 必须在 `.export/` 下。脚本会拒绝写到 `tests/`。
4. YAML 仍是唯一真相。schema 用工作区 `testops/schemas/` 或 `test-case-authoring/references/schemas/`。

## Agent 执行（人不要记这些命令）

```bash
python scripts/tcase.py validate cases/<module>
python scripts/tcase.py export-xlsx cases/<module> -o cases/<module>/<模块>-功能用例.xlsx --allow-draft
python scripts/tcase.py export-csv cases/<module> -o .export/zentao.csv
python scripts/tcase.py export-http cases/<module> -o .export/api.http
python scripts/tcase.py export-postman cases/<module> -o .export/postman.json
python scripts/tcase.py export-pytest cases/<module> -o .export/pytest
python scripts/tcase.py export-playwright cases/<module> -o .export/playwright
```

人同意入库后：

```bash
python scripts/tcase.py promote --src .export/pytest --dest tests/generated/api
python scripts/tcase.py promote --src .export/playwright --dest tests/generated/e2e
python scripts/tcase.py promote --src .export/api.http --dest tests/generated/http/api.http
python scripts/tcase.py promote --src .export/postman.json --dest tests/generated/postman/collection.json
python scripts/tcase.py promote --src .export/zentao.csv --dest tests/generated/zentao.csv
```

## 生成物规则

- **httpyac / Postman**：只编译 `layer: api`（async 里带 HTTP 回调的也可）。Oracle 变成状态码与 JSON 断言注释；做不到的副作用写成 `# MANUAL`。
- **pytest**：函数名 = 用例 id 小写替换；每个 test 以 docstring 保存中文标题；未实现的副作用 `pytest.skip` 并写明缺什么。
- **Playwright**：只编译 `layer: functional`。步骤变成 `test.step("中文动作")`；**不要发明选择器**，用 `test.skip` + 注释「补 locator」。
- 优先级映射到禅道：P0→1，P1→2，P2→3，P3→4。

## 禁止

- 为了让脚本能跑而改写 YAML 的 Oracle
- 把选择器写回 suite.yaml
- 把 `confirmed_by` 写成 `human` 来绕过确认
- 导出 `draft` / `recommended` / `rejected`（用户说「草稿也导出」时才 `--allow-draft`，并警告）
- 未再同意就把 `.export/` 拷进 `tests/`
