---
name: functional-test-design
description: >-
  设计 Web 功能测试用例与用户旅程，强调可观察结果、主备异常流、跨系统一致性，
  并与接口用例去重。Use when writing 功能测试用例, 场景用例, user journey tests,
  Playwright cases, checkout flows, or end-to-end functional tests.
---

# 功能用例设计

只设计 `layer: functional` 的 Web 旅程。字段类型、HTTP 错误码、schema 属于接口层。

**来源锁：** 只写本次 PRD/原型里出现的旅程。文档没写的刷新、多 Tab、空列表、越权、英文状态码，禁止补。走不到原句就停下来问人。

## 每个 Journey 必做（以文档为准，没有的条目跳过）

1. 文档里的主成功：用户目标达成（不是「页面打开了」）
2. 文档写了的备选流（返回、改约、放弃）才写
3. 文档写了的异常文案 / 失败原因才写
4. 文档写了的角色差异才写
5. 文档写了的跨系统同步点才写
6. **去重**：凡是接口层已覆盖的字段校验，这里只保留用户可观察结果，并填 `covered_by_api`

## 用例形状

- `id`: 短码 `FUN-<模块缩写>-<nnn>`（如 `FUN-JG-001`），不要 `FUN-BOOK-RESULT-001` 这种长编号
- `layer`: `functional`
- `journey`: 旅程 ID
- `trace.requirement` 必填；有原型则填 `trace.prototype`
- `covered_by_api`: 同一需求下的接口用例 ID 列表；没有接口层时显式 `[]` 并在 waiver 说明
- `steps`: 用户动作（中文），不要写 CSS 选择器
- `oracles`: 用户能看见的结果，**用文档原文**（「预约成功」不是 `booked_success`）。Excel 不得出现 `[ui]` / `[consistency]`

```yaml
steps:
  - action: 登录为租户 T1 的普通用户 U1
  - action: 在结算页将收货地址改为 ADDR-2 并提交订单
oracles:
  - type: ui
    expect: 结果页展示订单号，状态文案为「待支付」
  - type: consistency
    expect: 5 秒内 GET /v1/orders/{id} 的 status=created，地址为 ADDR-2
covered_by_api:
  - API-ORDER-CREATE-001
```

选择器、`data-testid`、Playwright locator 不属于用例，属于编译产物。

## 与接口层的边界

| 写在功能层 | 写在接口层 |
| --- | --- |
| 按钮是否可点、文案、多步向导 | 缺字段 400、枚举非法 |
| 支付失败后页上怎么恢复 | 回调重放是否双入账 |
| 列表筛选对用户是否好懂 | page/size 边界与稳定排序 |

混层评审失败。

## Catalog

功能层仍要触发业务 Catalog，但 Oracle 偏可观察结果：

- 钱 / 库存 / 券：页上金额与接口一致，失败不出现「已扣未下单」的用户可见状态
- 状态机：非法操作在页上被拒绝，且不把对象推到错误状态
- 文件：错误类型有明确提示，成功能看到文件名 / 预览
- 异步：提交后进入「处理中」，超时有失败可恢复，而不是无限转圈且无 Oracle

细节读 `test-case-authoring/references/catalogs/` 或工作区 `testops/catalogs/`。
