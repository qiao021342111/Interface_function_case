# 内部接口 / 功能测试用例 Skill

GitHub：**https://github.com/qiao021342111/Interface_function_case**

把资深测试的判断力编码成 Cursor Agent Skill：**先建模和覆盖，再写 YAML**。禅道、Excel、Postman、pytest、Playwright 都是导出，不是源头。

技术评审请先读 **[docs/TECH-REVIEW.md](docs/TECH-REVIEW.md)**（项目是什么、Skill 怎么分工、人怎么用、机器怎么卡住）。

给测试工程师和 AI 用：在 Cursor 里用自然语言说「写用例」，或丢来 OpenAPI / PRD / 原型。**不设斜杠命令。**

## 在任意项目中安装（你和别人都用这条路径）

仓库已打成 Cursor 插件。安装路径就是上面的 GitHub URL。

### 方法 A：Cursor 里用 GitHub 路径装（推荐）

1. 打开任意项目
2. 侧边栏 **Customize** → **From GitHub Repository**（或 Plugins 里从 GitHub 导入）
3. 粘贴：`https://github.com/qiao021342111/Interface_function_case`
4. 安装插件 `test-case-authoring`，范围选 **user**（本机所有项目）或 **project**（仅当前项目）
5. 新开一个 Agent 对话，说「写接口用例」即可

别人：把同一条 URL 发给他们，按同样步骤装。仓库是 **public**，有链接就能装。

### 方法 B：拷进项目（适合 Cloud Agent / 业务仓内置）

把 `.cursor/skills/`、`testops/`、`scripts/` 放进目标仓库并提交。克隆该仓库的人不用再装插件。

Teams / Enterprise 还可以把本仓库加到团队 Marketplace，同事在 Customize 里一键安装。

## 一次人工确认解开的矛盾

你既要自动化脚本，又不想写用例时就倒出代码。做法是把开关交给人，只确认一次：

1. Agent 写 `cases/` 里的 YAML，并立刻给出 **功能评审 Excel（.xlsx）**。评审最多标成 `recommended`。
2. 你说「确认 / 通过 / 同意这版」→ 才变成 `approved` + `confirmed_by: human`。
3. 你再说「导出禅道 / 给我 Postman / 生成 pytest」→ 才编译到 **`.export/`**。
4. 你以后再说「进 tests」→ 才从 `.export/` 同步到 `tests/generated/`。

同一句话里「通过，帮我导出禅道」视为确认 + 导出，仍然不会自动进 `tests/`。

GitHub CI 只校验 YAML 和本仓库单测，不导出、不打真实接口。那是资产门禁，不是「出代码」的开关。

## 这套东西怎么用

1. 把 `.cursor/skills/`、`testops/`、`scripts/` 放进业务仓或测试仓（或直接在本仓库练习）。
2. 说：「按内部 Skill 给 `POST /v1/orders` 写接口用例和结算旅程功能用例」。
3. Agent **只按你给的文档**写 `cases/<module>/`（YAML + **功能 Excel**）。文档打架或写不全，先问你，确认前不落用例。Catalog 不能当需求用。
4. 确认后若要脚本 / 禅道 CSV，再说导出；默认进 `.export/`。功能 Excel 不用等这步。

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
