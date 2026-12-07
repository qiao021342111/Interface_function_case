---
name: test-data-design
description: >-
  为接口和功能用例设计可重复测试数据：工厂、租户隔离、清理、脱敏。Use when
  defining fixtures, factories, testdata, 造数, 账号池, 用例前置数据, or PII handling.
---

# 测试数据设计

用例能重复跑，数据策略必须写进 YAML 的 `data` 与前置，而不是留在某个人的本地库。

## 规则

1. 接口用例默认 **self-contained**：用 API 或明确 factory 造数，用完清理或使用独立租户。
2. 禁止前置「库里已有 id=1 / 用测试账号随便点」。
3. 每条用例声明所属租户与用户。ToB 默认：操作租户 T1 的资源时准备 T2 的对照用户做越权。
4. 资金、券、库存用**专用账户**，断言用相对变化或工厂注入的绝对值，不抢公共余额。
5. 强监管：真实手机号、证件、卡号、病历不得进入仓库。用明显假数据（`13800000000` 段以外的文档约定号，或 `PII-MASK-*`）。
6. 时间类数据用可预测的时间戳 / 可注入时钟，不靠 `sleep` 碰过期。
7. 文件类准备固定 fixture：空文件、超大、错误 MIME、合法最小件，路径写在 `data.files`。
8. 功能层可用账号池，但必须写角色、租户、脏数据风险和重置方式。

## YAML

```yaml
data:
  factory: order.cart_with_sku
  tenant: T1
  actors:
    actor: { id: U1, role: user, tenant: T1 }
    attacker: { id: U2, role: user, tenant: T2 }
  vars:
    sku: SKU-1
    stock: 0
  cleanup: api_delete_or_tenant_reset
```

`preconditions` 用中文把 factory 的业务含义写出来，让不会读 YAML 的人也能在禅道里执行。

## 造数失败怎么办

环境没有造数 API：在 coverage 里 `defer`，原因写「无造数手段」，并把手工步骤写成可复制的 SQL/运营后台操作。不要假装 self-contained。
