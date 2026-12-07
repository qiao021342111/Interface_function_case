# 已锁定决策（10 问）

来源：第二轮问卷。矛盾选项按「可执行的默认 + 显式降级」处理，不把互斥答案同时写进 Skill 硬规则。

## 结论一览

| # | 决策 | 锁定 |
| --- | --- | --- |
| 1 | 谁用 | 测试在 Cursor 里写用例 + AI 从 OpenAPI/PRD 自动生成。必须有独立评审人格。 |
| 2 | 落到哪 | 未定平台。**YAML 为唯一真相**；禅道 / Excel / Apifox / Postman 只做导出。 |
| 3 | 技术形态 | REST JSON + Web 功能 + 异步（MQ / 定时 / 批处理）。不做 GraphQL、gRPC、原生 App。 |
| 4 | 输入 | OpenAPI / Swagger / Apifox、PRD / 变更说明、原型。缺契约写接口用例必须停；缺 PRD 可降级但要标 `trace.requirement: UNMAPPED` 并说明。 |
| 5 | 自动化 | 见下方「矛盾处理」。 |
| 6 | 风险 | 默认按 **ToB 多租户 + 资金/库存/券 + 强监管审计** 写硬门禁。内部工具必须用 `waivers` 显式跳过。 |
| 7 | V1 Catalog | authz、list、money、file、idempotency、concurrency、time、state。另加 **async**（形态里选了异步）。compat / observability 本期不做硬门禁。 |
| 8 | 工具链 | Apifox、Postman、pytest、Playwright、禅道 / MeterSphere。 |
| 9 | 用例形态 | 步骤/预期中文；编号/tag/path 英文；P0–P3；必须追溯；必须过评审；导出兼容 Excel 列：模块、前置、步骤、预期、优先级。 |
| 10 | 调用 | 见下方「矛盾处理」。 |

## 矛盾处理

### 自动化：既选了生成脚本 / CI，又选了「放到 V2、现在不要生成代码」

**默认行为：** 写用例只交付设计件（覆盖矩阵 + YAML + 不测清单），**不**在未要求时倒出 pytest / Playwright。

**按需编译：** 用户明确说「生成脚本 / 导出禅道 / Postman / httpyac」时，走 `test-case-compile`。评审未通过的 suite 默认拒绝编译。

**本期 CI：** 只校验 YAML schema、Oracle 非空、禁止词、覆盖矩阵对齐。不在本仓库打真实接口，不把 SUT 冒烟当成 V1 完成标准。

### 调用：既选了 all_repos，又选了 test_repo_only

**默认行为：** 任意业务仓 / 测试仓，同事说「写用例」就启用（路由 Skill **不**设 `paths`，否则纯对话点不亮）。

**产出位置：** 一律写到当前仓库的 `cases/<module>/`，不要把用例散落到 `src/`。

**契约变更：** 打开或修改 OpenAPI / `*openapi*.yaml` 时应提示补用例（`on_openapi`）。

## 对 Agent 的硬含义

1. 作者 Skill 不得宣布「已完备」；必须再跑评审 Skill。
2. 接口层缺 OpenAPI（或等价契约）时停止，除非用户书面 waive。
3. 涉及租户、金额、库存、券、支付、文件、状态机时，对应 Catalog 缺项 = 评审失败。
4. 功能用例必须标注 `covered_by_api`，禁止重复做字段类型校验。
5. 导出适配器不得反客为主：禅道字段不能进入对象模型。
