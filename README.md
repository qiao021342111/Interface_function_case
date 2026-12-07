# 内部接口 / 功能测试用例 Skill

把资深测试的判断力编码成 Cursor Agent Skill：**先建模和覆盖，再写 YAML**。禅道、Excel、Postman、pytest、Playwright 都是导出，不是源头。

给测试工程师和 AI 用：在 Cursor 里用自然语言说「写用例」，或丢来 OpenAPI / PRD / 原型。**不设斜杠命令。**

## 一次人工确认解开的矛盾

你既要自动化脚本，又不想写用例时就倒出代码。做法是把开关交给人，只确认一次：

1. Agent 写 `cases/` 里的 YAML，评审最多标成 `recommended`。
2. 你说「确认 / 通过 / 同意这版」→ 才变成 `approved` + `confirmed_by: human`。
3. 你再说「导出禅道 / 给我 Postman / 生成 pytest」→ 才编译到 **`.export/`**。
4. 你以后再说「进 tests」→ 才从 `.export/` 同步到 `tests/generated/`。

同一句话里「通过，帮我导出禅道」视为确认 + 导出，仍然不会自动进 `tests/`。

GitHub CI 只校验 YAML 和本仓库单测，不导出、不打真实接口。那是资产门禁，不是「出代码」的开关。

## 这套东西怎么用

1. 把 `.cursor/skills/`、`testops/`、`scripts/` 放进业务仓或测试仓（或直接在本仓库练习）。
2. 说：「按内部 Skill 给 `POST /v1/orders` 写接口用例和结算旅程功能用例」。
3. Agent 先给覆盖矩阵和不测清单，再写 `cases/<module>/`，再给出评审建议，然后**停下来等你确认**。
4. 确认后若要脚本，再说导出；默认进 `.export/`。

金样在 [`cases/orders/`](cases/orders/)，契约在 [`testops/fixtures/orders.openapi.yaml`](testops/fixtures/orders.openapi.yaml)。

## 本地校验

```bash
python3 -m pip install -r requirements.txt
python3 scripts/tcase.py validate cases
python3 -m pytest tests/test_tcase.py -q
```

人确认之后，Agent 才会跑导出（你不必记命令）。产物在 `.export/`。同意入库后再 `promote` 到 `tests/generated/`。

CSV 列兼容 Excel，并可往禅道 / MeterSphere 靠：模块、前置、步骤、预期、优先级，外加编号、追溯、类型。

## GitHub CI

[`.github/workflows/validate-cases.yml`](.github/workflows/validate-cases.yml) 在 push / PR 时运行 `validate` 和 `tests/test_tcase.py`。不会调用 `export-*`。

## 仓库结构

```text
.cursor/skills/          # Cursor 项目级 Skill Pack
.github/workflows/       # 只校验 YAML
testops/                 # schema、catalog、清单、反例
cases/<module>/          # 用例唯一真相
.export/                 # 人确认并要求导出后的生成物（不入库）
tests/generated/         # 再同意才从 .export 同步过来
scripts/tcase.py
docs/DECISIONS.md
```

## 已锁定的关键约束

详见 [`docs/DECISIONS.md`](docs/DECISIONS.md)。技术方案：[`docs/TECHNICAL-SCHEME.md`](docs/TECHNICAL-SCHEME.md)。

## 设计原则

1. 对象模型 → 风险覆盖 → Oracle → 数据，最后才是表格字段
2. 接口拥有契约/鉴权/错误码；功能拥有旅程和可观察结果；禁止混层
3. 作者 Skill 和评审 Skill 分开；**通过必须人签一次**
4. 覆盖矩阵和不测清单与用例列表一起交付
