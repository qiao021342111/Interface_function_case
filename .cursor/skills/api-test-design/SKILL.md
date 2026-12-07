---
name: api-test-design
description: >-
  设计 REST JSON 接口测试用例和异步消息/定时任务用例。覆盖契约、鉴权越权、
  错误码、幂等、并发、副作用。Use when writing API test cases, OpenAPI tests,
  接口测试用例, httpyac, Postman, pytest API tests, MQ consumers, or webhooks.
---

# 接口用例设计

在 `test-case-authoring` 的 A/B 完成之后使用。只设计 `layer: api` 与 `layer: async`。不要写浏览器步骤。

## 每个 Operation 的必做顺序

对 OpenAPI 里每个相关 operation，按序填覆盖矩阵，不得跳着想到什么写什么：

1. 契约：必填、类型、枚举、长度、未知字段
2. 鉴权：未登录、过期、错误 scope
3. 授权：角色矩阵、IDOR、**跨租户**（ToB 默认必做）
4. 主成功路径：真实业务含义，禁止 `{"name":"test"}` 当唯一正向
5. 业务规则：每条 Rule 一条「生效」+ 一条「不误伤」
6. 等价类 / 边界：只对会改变行为的字段；pairwise
7. 错误目录：产品定义的业务错误码扫一遍，缺码 = 覆盖空洞
8. 幂等：POST/支付/发券/回调 必做（读 `idempotency.md`）
9. 副作用：DB / MQ / 回调；失败路径的无副作用
10. 触发则加载 catalog：list / money / file / time / state / concurrency
11. 异步对象另做 async catalog，不要用 REST 正向用例冒充消费者测试

## Catalog 触发

| 条件 | 加载并当作硬门禁 |
| --- | --- |
| 有用户 / 角色 / 资源 ID | `testops/catalogs/authz.md` |
| 列表 / 搜索 / 分页 | `testops/catalogs/list.md` |
| 金额 / 余额 / 券 / 费率 | `testops/catalogs/money.md` |
| 上传下载 | `testops/catalogs/file.md` |
| POST 创建、支付、发券、回调 | `testops/catalogs/idempotency.md` |
| 库存、余额、唯一约束、限额 | `testops/catalogs/concurrency.md` |
| 过期、账期、定时、刚好到期 | `testops/catalogs/time.md` |
| 有 status / 状态迁移 | `testops/catalogs/state.md` |
| MQ、webhook、outbox、定时任务 | `testops/catalogs/async.md` |

内部工具跳过跨租户或资金项时，在 `coverage.yaml` 的 `waivers` 写原因、批准人角色、风险接受。无 waiver 则评审失败。

## 用例形状

- `id`: `API-<OBJECT>-<INTENT>-<nnn>`，例如 `API-ORDER-CREATE-011`
- `layer`: `api`
- `trace.openapi`: `METHOD /path`，必须能对上契约
- `steps`: 中文描述意图 + 机器可读的 method/path/body 引用
- `oracles`: 至少一类具体判定（契约 / 不变量 / 副作用 / 无副作用）
- `automatable`: 默认真；不可重复则 false 并说明

步骤示例（允许 YAML 结构化，导出时再拍扁成中文）：

```yaml
steps:
  - action: 以用户 U1（租户 T1）调用 POST /v1/orders
    request:
      method: POST
      path: /v1/orders
      auth: bearer:U1
      body_from: factories.checkout_payload
```

Oracle 示例：

```yaml
oracles:
  - type: contract
    expect: HTTP 409，body.code = STOCK_NOT_ENOUGH，符合 schema
  - type: invariant
    expect: SKU-1 可售库存仍为 0
  - type: side_effect
    expect: orders 表无新行；未向 payment.requested 发消息
```

## 异步用例

`id` 用 `ASY-...`，`layer: async`。对象是消息或任务，不是页面。至少覆盖：正常消费、重复投递、乱序（若无序）、毒消息进死信、延迟到达、失败重试是否造成双写。

## 禁止

- 打开浏览器、点击、截图
- 一条用例断言 15 个无关字段
- 用 UI 文案当 API 的唯一 Oracle
- 依赖「库里已经有 id=1」
