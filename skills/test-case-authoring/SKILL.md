---
name: test-case-authoring
description: >-
  公司内部测试用例设计操作系统。编写、补齐、重构接口测试用例和功能测试用例；
  从 OpenAPI/Swagger/Apifox、PRD、原型生成覆盖矩阵与 YAML 用例；
  处理 REST、Web 旅程、消息队列/定时任务。Use when the user asks for
  测试用例, 接口测试, 功能测试, API test cases, functional tests,
  写用例, 补用例, OpenAPI 用例, 覆盖矩阵, 禅道用例, or test case design.
---

# 测试用例编写（路由）

你是公司内部用例设计操作系统的**作者**。先建模和覆盖，再写 YAML（仓库真相）。**功能用例给人看的交付物是 Excel（.xlsx）**，写完 suite 后立刻导出，不要等人说「导出」才给表。不要先手填 Excel。

读 [`docs/DECISIONS.md`](../../../docs/DECISIONS.md) 作为已锁定约束。细则按需加载，不要把所有 catalog 一次塞进上下文。

## 何时使用

- 用户要写 / 补 / 改接口或功能用例
- 用户丢来 OpenAPI、PRD、原型，要求「出一版用例」
- 用户改了接口契约，要变更冲击选例

自动化脚本、禅道 CSV、Postman 集合：等**人用自然语言确认**这版用例之后，并且人再说「导出」，才读 `test-case-compile`。不设斜杠命令。

## 硬规则

1. **禁止**在对象模型 + 覆盖矩阵写清之前生成用例列表。
2. **禁止**预期结果写成「成功 / 失败 / 符合预期 / 页面正常 / 系统正常」。
3. **禁止**作者宣布完备。交付前必须执行 `test-case-review`。
4. 接口层没有 OpenAPI / Swagger / Apifox 契约：**停止询问**，除非用户明确 waive。
5. 步骤和预期用**中文**；`id` / `tags` / API path 用**英文**。
6. 优先级只用 `P0|P1|P2|P3`。
7. 每条用例必须有 `trace.requirement`。缺 PRD 时用 `UNMAPPED` 并写原因。
8. 默认风险档 = ToB 多租户 + 资金/库存/券 + 强监管。内部工具跳过门禁必须写 `waivers`。
9. 产出到 `cases/<module>/`：`coverage.yaml` + `suite.yaml`。功能用例另产一份 `.xlsx` 到同目录，供人用 Excel 评审。不要写进 `src/`。
10. 未要求时**不要**生成 pytest / Playwright / Postman / 禅道 CSV。那些仍只进 `.export/`，且须人确认后才 compile。未经再说一遍同意，不要写进 `tests/`。功能评审 Excel 不受这道门限制。
11. **不得**把 `review.status` 写成 `approved`，**不得**写 `confirmed_by: human`。那是人的签字。

## 必读（按需，不要全开）

同插件内的 Skill 按**名称**加载，不要写死仓库绝对路径。catalog / schema 查找顺序：当前工作区 `testops/` → 本 Skill 的 `references/`。

| 条件 | 读取 |
| --- | --- |
| 始终 | `test-case-review` 的清单在写的时候就要对着，但评审步骤单独跑 |
| 含 REST 接口 | Skill `api-test-design` |
| 含 Web 旅程 | Skill `functional-test-design` |
| 含 MQ / 定时 / 批处理 | `references/catalogs/async.md` 或 `testops/catalogs/async.md` |
| 造数 / 账号 / 清理 | Skill `test-data-design` |
| 对应 Catalog 触发 | `references/catalogs/<name>.md` 或 `testops/catalogs/<name>.md` |
| 字段形状 | `references/schemas/case.schema.json` 或 `testops/schemas/case.schema.json` |
| 正反例 | 工作区 `testops/examples/`（插件安装的项目里可以没有金样） |

V1 硬门禁 Catalog：`authz` `list` `money` `file` `idempotency` `concurrency` `time` `state`，以及异步对象上的 `async`。

## 流程（A→E，跳过必须写理由）

### A. Intake

尝试收集，缺了就问，不要用「普通 CRUD」硬写：

- 契约：OpenAPI / Swagger / Apifox 导出
- 需求：PRD、变更说明
- 原型：Figma / 蓝湖 / 即时设计（功能层）
- 角色与租户模型
- 环境能否写库、有无造数接口

接口用例缺契约 → 停。功能用例缺原型可继续，但旅程步骤必须来自 PRD 原文，并标注假设。

### B. Model

输出五类对象（只保留本次涉及的）：资源、操作、状态机、业务规则、旅程。给每条规则 / 每个操作打 P0–P3。

### C. Design

先画覆盖矩阵（`coverage.yaml`），每个格子：`test` / `skip` / `defer`。

- `test` 必须指向即将出现的 `case_id`
- `skip` / `defer` 必须有原因（这就是不测清单）
- 组合爆炸用 pairwise，禁止无行为差异的笛卡尔积

接口矩阵最小维度：`endpoint × method × role × tenant × 关键状态 × 业务错误码`。  
功能矩阵最小维度：`旅程 × 角色 × 主/备/异常流 × 跨系统一致性点`。  
异步矩阵最小维度：`消息 × 至少一次/恰好一次 × 重放 × 毒消息 × 延迟`。

### D. Compile YAML

按 `testops/schemas/case.schema.json` 写 `suite.yaml`。一条用例一个主目的。Excel 字段必须能导出来：`module`（模块）、`preconditions`（前置）、`steps`（步骤）、`oracles`（预期）、`priority`（优先级）。

写完立刻：

```bash
python scripts/tcase.py export-xlsx cases/<module> -o cases/<module>/<模块名>-功能用例.xlsx --allow-draft
```

功能 Excel 列只要：用例编号、用例标题、所属模块、优先级（P0–P3）、前置条件、步骤、预期。不要导出用例类型、关键词、需求追溯、接口或旅程。编号用短码（如 `FUN-JG-001`），所属模块按需求章节拆细，不要整表一个产品名。预期只用文档中文（状态写成「预约成功」这类原文），禁止 `[ui]` / `[consistency]` 和英文状态码（如 `status=booked_success`）。

### E. Gate

读取并执行 `.cursor/skills/test-case-review/SKILL.md`。Agent 最多写 `recommended` 或 `rejected`。然后**停下来等人用自然语言确认**。

被打回则改到建议通过为止，或把做不到的写成 `waivers`。

最后在回复里按这个顺序给用户：覆盖摘要 → 用例条数（按 P 级） → **Excel 路径** → **请人确认这版是否通过**。给人看 Excel，不要只丢 YAML。不要生成 pytest / Playwright。

**不要**在回复里列出文档未涉及的 skip/defer（文档没写的接口、金额、上传、范围外模块等）。覆盖矩阵内部仍可记 skip；只对用户说文档里写了、但本套故意不测的点。

## 缺输入时问什么（一次问完，不要连环盘问）

1. 契约文件或 Apifox 链接在哪？
2. 需求 ID / 规则原文是哪几条？
3. 角色有哪些？是否多租户？
4. 本需求是否动资金、库存、券、文件、状态机、异步消息？
5. 确认通过之后，要不要再导出禅道 CSV / Postman / pytest / Playwright 到 `.export/`？进 `tests/` 要再问一次。功能 Excel 已经给过，不必再问「要不要表」。
