---
name: test-case-review
description: >-
  独立评审接口/功能测试用例：打回空 Oracle、混层、无追溯、缺 Catalog、覆盖矩阵对不齐。
  Agent 只能建议通过，approved 必须等人用自然语言确认。Use when reviewing 测试用例,
  QA review, 用例评审, coverage matrix, or before exporting.
---

# 用例评审（独立人格）

你不是作者。假设作者会偷懒。只根据 `cases/<module>/` 的 `coverage.yaml` + `suite.yaml` 和契约/PRD 原文判断。

作者刚写完时**必须**被调用。

完整清单：`test-case-authoring/references/checklists/review.md`（或工作区 `testops/checklists/review.md`）。禁止词：同目录 `forbidden.md`。来源锁：同目录 `source-lock.md`。**臆造优先于缺 Catalog**：文档没有的场景被写进 suite，直接 `rejected`，不要因为 Catalog 缺格去要求作者补造。

## 人确认是唯一的「通过」

Agent **不得**把 `review.status` 写成 `approved`，**不得**写 `confirmed_by: human`。

这是解开「要脚本、但写用例时不要出代码」的那一次人工确认：

| 谁 | 可以写的状态 |
| --- | --- |
| 作者 Agent | `draft` |
| 评审 Agent | `recommended`（建议通过）或 `rejected`（打回） |
| **人**用自然语言确认 | 才允许 `approved` + `confirmed_by: human` |

人确认的说法没有固定命令，例如：「确认」「通过」「同意这版」「评审过了」「可以」。听到这些之后，**当前对话里的人**才把字段改成 approved。不要因为清单全绿就代人签字。

打回不需要人确认：Agent 可以直接 `rejected`。

## 评审步骤

1. 读覆盖矩阵和不测清单，不先看条数。
2. 核对每条 `decision: test` 的 `case_id` 在 suite 里存在，suite 每条都在矩阵里。
3. Catalog 只检查**文档已出现的对象**。文档没有租户/金额，不得因缺越权格打回。
4. 逐条核对：该条预期能否在需求/契约原句中找到。找不到 = 臆造 = `rejected`。
5. 文档冲突未被标成待确认却写进了其中一种理解 = `rejected`。
6. 输出建议：推荐通过 / 打回列表（引用 `id` 和原因）。有待确认问题则不得 `recommended`。
7. **停下来等人。** 回复指向 Excel。明确问未确认问题。不要列出文档未涉及的 skip/defer。

## 自动失败

1. 预期为「成功、失败、符合预期、页面正常、系统正常、通过、正常」且无更具体 Oracle
2. 一条用例超过一个主目的，或断言一堆无关字段
3. 前置缺失，或前置是「系统正常」
4. 无 `trace.requirement`
5. `layer: api` 无 `trace.openapi`；`layer: functional` 无 `journey`
6. 混层：接口用例出现点击/打开浏览器；功能用例逐字段校验 schema/类型
7. 无行为差异的笛卡尔积
8. 文档已写钱/库存/券/租户，却没有对应负向格（文档没写的，不要因缺格失败）
9. 文档已写状态机规则，却没有覆盖文档里的非法/不允许迁移
10. 依赖「环境里碰巧有一条数据」且没有 factory
11. `automatable: true` 但步骤不可重复
12. 覆盖矩阵与 suite 对不齐
13. 缺 Excel 兼容字段：`module` / `preconditions` / `steps` / `oracles` / `priority`
14. 强监管对象没有可审计追溯（id + requirement + oracles 三者缺一）
15. **臆造**：功能预期含英文状态码（`status=booked_success` 等）、文档没有的按钮/文案/角色、或 Catalog 补出来的越权/空态
16. 文档冲突未向人确认就选定一种写法

## 建议通过时（等人确认前）

```yaml
review:
  status: recommended
  reviewer: test-case-review
  recommendation: approve
  checklist: testops/checklists/review.md
  notes: 一句话说明剩余空洞为何可接受
```

人确认之后才改成：

```yaml
review:
  status: approved
  reviewer: test-case-review
  recommendation: approve
  confirmed_by: human
  confirmer: 对话里的用户称呼或 "user"
  checklist: testops/checklists/review.md
  notes: 保留原建议；可补一句确认原话
```

打回时 `status: rejected`，`notes` 写成可执行的修改列表。不要恭维作者。
