# 评审清单

对照 `cases/<module>/coverage.yaml` 与 `suite.yaml` 和**用户给出的文档原文**。作者 Skill 不得自行勾过。来源锁见 `source-lock.md`。

## 交付物

- [ ] 有覆盖矩阵
- [ ] 有不测 / 延后清单（skip/defer + 原因）
- [ ] 有 suite，且每条 test 格子都有 case
- [ ] `review.status` 不是 `approved` 或缺少 `confirmed_by: human` 时不得导出
- [ ] Agent 不得代写 `confirmed_by: human`；等人用自然语言确认
- [ ] 导出只进 `.export/`；再同意才进 `tests/`

## 追溯与形态

- [ ] 步骤、预期为中文
- [ ] id / tags / path 为英文
- [ ] 优先级 P0–P3
- [ ] 每条有 `trace.requirement`
- [ ] api 层有 `trace.openapi` 且对得上契约
- [ ] functional 层有 `journey` 和 `covered_by_api`
- [ ] Excel 列可导出：模块、前置、步骤、预期、优先级

## 来源锁（先于 Catalog）

- [ ] 每条预期能在需求或契约原句中找到
- [ ] 没有英文状态码冒充页面文案（无契约的功能层）
- [ ] 没有文档未写的越权 / 空态 / 按钮 / 角色
- [ ] 文档冲突已向人确认，没有私自选边

## 层与 Catalog

- [ ] 无混层
- [ ] **文档已出现的** V1 Catalog 对象在矩阵中有格子
- [ ] 文档已写钱 / 库存 / 券 / 租户时：有负向与越权
- [ ] 文档已写状态机时：有文档中的不允许迁移
- [ ] 文档已写异步时：有文档中的重放/超时，不编毒消息

## Oracle 与数据

- [ ] 无禁止词整段预期
- [ ] 每条至少一种具体判定
- [ ] 有 factory 或等价可重复造数
- [ ] 无真实 PII
- [ ] `automatable: true` 名副其实

## 强监管

- [ ] id + requirement + oracles 三件套齐全（审计追溯）
- [ ] 内部工具跳过门禁用 waivers 写清原因
