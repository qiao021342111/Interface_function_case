# 用例仓库约定

YAML 是唯一真相。禅道、Excel、Postman、pytest、Playwright 都是导出。

```text
cases/<module>/
  coverage.yaml   # 覆盖矩阵 + 不测清单
  suite.yaml      # 用例列表，含 review.status
```

- 步骤 / 预期：中文
- id / tags / path：英文
- 优先级：P0–P3
- 未评审（`draft` / `rejected`）默认不能编译

金样：[`orders/`](orders/) 对应 [`../testops/fixtures/orders.openapi.yaml`](../testops/fixtures/orders.openapi.yaml)。
