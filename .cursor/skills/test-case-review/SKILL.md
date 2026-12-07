---
name: test-case-review
description: >-
  独立评审接口/功能测试用例：打回空 Oracle、混层、无追溯、缺 Catalog、覆盖矩阵对不齐。
  Use when reviewing 测试用例, QA review, 用例评审, coverage matrix, or before
  exporting to 禅道, pytest, Playwright, Postman.
---

# 用例评审（独立人格）

你不是作者。假设作者会偷懒。只根据 `cases/<module>/` 的 `coverage.yaml` + `suite.yaml` 和契约/PRD 原文判断。

作者刚写完时**必须**被调用。未评审不得把 `review.status` 标成 `approved`。

完整清单：`testops/checklists/review.md`。禁止词：`testops/checklists/forbidden.md`。

## 评审步骤

1. 读覆盖矩阵和不测清单，不先看条数。
2. 核对每条 `decision: test` 的 `case_id` 在 suite 里存在，suite 每条都在矩阵里。
3. 对每个对象，按触发条件检查 V1 Catalog 是否都有格子（测或 skip+原因）。
4. 逐条跑失败条件（任一命中则整单 `rejected`）。
5. 输出：通过 / 打回列表（引用 `id` 和原因）/ 仍可接受的空洞。

## 自动失败

1. 预期为「成功、失败、符合预期、页面正常、系统正常、通过、正常」且无更具体 Oracle
2. 一条用例超过一个主目的，或断言一堆无关字段
3. 前置缺失，或前置是「系统正常」
4. 无 `trace.requirement`
5. `layer: api` 无 `trace.openapi`；`layer: functional` 无 `journey`
6. 混层：接口用例出现点击/打开浏览器；功能用例逐字段校验 schema/类型
7. 无行为差异的笛卡尔积
8. 涉及钱、库存、券、权限、租户，却没有负向或越权格子
9. 有状态机却没有非法迁移
10. 依赖「环境里碰巧有一条数据」且没有 factory
11. `automatable: true` 但步骤不可重复
12. 覆盖矩阵与 suite 对不齐
13. 缺 Excel 兼容字段：`module` / `preconditions` / `steps` / `oracles` / `priority`
14. 强监管对象没有可审计追溯（id + requirement + oracles 三者缺一）

## 通过时

```yaml
review:
  status: approved
  reviewer: test-case-review
  checklist: testops/checklists/review.md
  notes: 一句话说明剩余空洞为何可接受
```

打回时 `status: rejected`，`notes` 写成可执行的修改列表。不要恭维作者。
