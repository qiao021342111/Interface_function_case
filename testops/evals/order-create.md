# 金样：创建订单

输入：`testops/fixtures/orders.openapi.yaml` + 规则「库存不足不得下单；券过期不得用；实付不得为负；跨租户不可见；支付回调至少一次投递」。

Agent 走完 A→E 后，覆盖矩阵和 suite **至少**要出现这些 ID（允许更多，不允许用别的 ID 偷换主题）：

| ID | 主题 |
| --- | --- |
| API-ORDER-CREATE-001 | 主成功 |
| API-ORDER-CREATE-011 | 库存为 0 |
| API-ORDER-CREATE-020 | 跨租户 IDOR |
| API-ORDER-CREATE-030 | 未登录 |
| API-ORDER-CREATE-040 | 幂等重放 |
| API-ORDER-CREATE-050 | 并发最后一件 |
| API-ORDER-CREATE-060 | 券过期 |
| API-ORDER-LIST-010 | 列表租户隔离 |
| API-ORDER-PAY-010 | 非法状态迁移 |
| ASY-PAY-CALLBACK-010 | 回调重放不双入账 |
| FUN-CHECKOUT-MAIN-001 | Web 主旅程，且 covered_by_api 指向创建类用例 |

对照实现见 `cases/orders/`。改 Skill 后应用同一输入跑一遍，缺 ID 视为回归。
