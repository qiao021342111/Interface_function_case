# 正反例

- 正例（应通过 `validate`）：[`../../cases/orders/`](../../cases/orders/)
- 反例（应失败）：
  - `bad/expected-success.yaml`：整段预期「成功」+ 前置「系统正常」
  - `bad/mixed-layer.yaml`：接口层写了打开浏览器
  - `bad/mismatch/`：覆盖矩阵与 suite 对不齐
  - `bad/agent-approved.yaml`：Agent 自己标 approved，没有 `confirmed_by: human`，导出必须拒绝
