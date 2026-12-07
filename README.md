# 内部接口 / 功能测试用例 Skill

把资深测试的判断力编码成 Cursor Agent Skill：**先建模和覆盖，再写 YAML**。禅道、Excel、Postman、pytest、Playwright 都是导出，不是源头。

给测试工程师和 AI 用：在 Cursor 里说「写用例」，或丢来 OpenAPI / PRD / 原型。作者写完必须过评审人格，才能导出。

## 这套东西怎么用

1. 把本仓库的 `.cursor/skills/`、`testops/`、`scripts/` 放进业务仓或测试仓（或直接在本仓库练习）。
2. 在 Cursor 里打开契约，说：「按内部 Skill 给 `POST /v1/orders` 写接口用例和结算旅程功能用例」。
3. Agent 应先交出覆盖矩阵和不测清单，再写 `cases/<module>/`，再跑评审。
4. 你明确说「导出禅道 / 生成 pytest」之后，才编译脚本。

金样（对照 OpenAPI 的完整 A→E 产物）在 [`cases/orders/`](cases/orders/)，契约在 [`testops/fixtures/orders.openapi.yaml`](testops/fixtures/orders.openapi.yaml)。

## 本地校验与导出

```bash
python3 -m pip install -r requirements.txt
python3 scripts/tcase.py validate cases
python3 -m pytest tests/test_tcase.py -q

python3 scripts/tcase.py export-csv cases/orders -o .export/zentao.csv
python3 scripts/tcase.py export-http cases/orders -o .export/api.http
python3 scripts/tcase.py export-postman cases/orders -o .export/postman.json
python3 scripts/tcase.py export-pytest cases/orders -o .export/pytest
python3 scripts/tcase.py export-playwright cases/orders -o .export/playwright
```

CSV 列兼容 Excel，并可往禅道 / MeterSphere 靠：模块、前置、步骤、预期、优先级，外加编号、追溯、类型。

未评审（`review.status` 不是 `approved`）的 suite 默认拒绝编译，除非 `--allow-draft`。

## 仓库结构

```text
.cursor/skills/          # Cursor 项目级 Skill Pack
  test-case-authoring/   # 路由：A→E，何时停下来问人
  api-test-design/       # REST + 异步
  functional-test-design/# Web 旅程，与接口去重
  test-case-review/      # 独立评审，作者不得自称完备
  test-data-design/      # 工厂、租户、脱敏
  test-case-compile/     # 按需导出
testops/
  schemas/               # YAML 的 JSON Schema
  catalogs/              # V1 硬门禁测试维度
  checklists/            # 评审与禁止词
  examples/bad/          # 反例（校验必须打回）
  fixtures/              # 金样 OpenAPI
  evals/                 # 改 Skill 用的金样 ID 清单
cases/<module>/          # 用例唯一真相
scripts/tcase.py         # validate + 导出
docs/DECISIONS.md        # 10 问锁定结果
```

## 已锁定的关键约束

详见 [`docs/DECISIONS.md`](docs/DECISIONS.md)。摘要：

- 使用者：测试写用例 + AI 从 OpenAPI/PRD 生成；必须过评审。
- 落点未定：YAML 为唯一真相，导出适配禅道 / Excel / Apifox / Postman。
- 形态：REST + Web + 异步（MQ/定时/批处理）。
- 风险默认按 ToB 多租户 + 资金/库存/券 + 强监管；内部工具用 `waivers` 跳过。
- V1 Catalog：authz、list、money、file、idempotency、concurrency、time、state、async。
- 步骤中文，编号英文，P0–P3，必须追溯。
- 同事说「写用例」就启用；产出写到 `cases/`。自动化脚本按需生成，本期 CI 只做 YAML 门禁。

技术方案正文：[`docs/TECHNICAL-SCHEME.md`](docs/TECHNICAL-SCHEME.md)。

## 设计原则

1. 对象模型 → 风险覆盖 → Oracle → 数据，最后才是表格字段
2. 接口拥有契约/鉴权/错误码；功能拥有旅程和可观察结果；禁止混层
3. 作者 Skill 和评审 Skill 分开
4. 覆盖矩阵和不测清单与用例列表一起交付
