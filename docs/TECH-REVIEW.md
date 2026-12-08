# 接口 / 功能测试用例 Skill —— 技术评审说明

**仓库：** https://github.com/qiao021342111/Interface_function_case  
**插件名：** `test-case-authoring`（就是这套 Skill 的安装包，不是另装的软件）  
**版本：** V1  
**评审用途：** 讲清楚「这是什么、为什么这样设计、文件怎么分工、人怎么用、机器怎么卡住」

---

## 1. 一句话

这不是测试平台，也不是 Excel 模板。  
这是一套给 **Cursor Agent** 用的内部规范：**把资深测试怎么想问题，写成 Agent 必须遵守的提示词（Skill）**，让人和 AI 写接口/功能用例时走同一套流程。

同事在任意项目里说「写用例」，Agent 应**只根据给出的文档/契约**建模、画覆盖矩阵，再写 YAML。文档冲突或缺口必须先问人，确认前不得臆造补洞。等人确认后才能导出禅道/Postman/pytest。

---

## 2. 要解决什么问题

常见失败：先做 30 列表格 → 要求「正向反向边界」→ 三个月后几千条用例，线上故障仍然测不出来。

根因不是「字段不够」，而是：

| 现象 | 真正缺的 |
| --- | --- |
| 表格很全 | 没有「测什么才够」 |
| 每条都写等价类 | 没有对象模型和风险分层 |
| 一条用例又点页面又断言 JSON | 接口层和功能层混在一起 |
| 预期写「成功 / 符合预期」 | 没有判定标准（Oracle） |
| 生成即交付 | 作者和评审是同一个 prompt |

本项目把「判断力」编码进 Skill，把「格式」放在最后。

---

## 3. Skill 是什么（评审时最容易被问）

**Skill = 提示词 + 触发条件 + 按需参考资料。**  
没有单独的 `prompt.txt`。每个目录里的 `SKILL.md` 就是 Agent 的指令。

```text
---
name: test-case-authoring          # 必须和文件夹名一致
description: 何时启用、触发词……   # Agent 靠这段决定要不要用
---

正文：角色、硬规则、步骤、禁止项、YAML 范例
```

Cursor 读到「写用例 / 接口测试 / OpenAPI」等词，把对应 `SKILL.md` 拉进上下文，按里面的流程干活。

**插件**只是把这些 Skill 打成一个能用 GitHub 地址安装的包。  
「安装插件 test-case-authoring」= 安装这套 Skill，不是再装一个别的东西。

---

## 4. 六个 Skill 怎么分工

| Skill | 人格 | 干什么 | 不干什么 |
| --- | --- | --- | --- |
| `test-case-authoring` | 总导演 / 作者 | 采集输入、建模、画矩阵、写 YAML、停下来等人 | 不自己宣布通过、不主动出脚本 |
| `api-test-design` | 接口设计师 | REST + 异步：契约、鉴权、错误码、幂等、并发 | 不写点浏览器 |
| `functional-test-design` | 功能设计师 | Web 旅程、可观察结果、和接口去重 | 不逐字段校验 schema |
| `test-case-review` | **独立评审** | 对照清单打回坏用例；最多建议通过 | **不准**代人写 `confirmed_by: human` |
| `test-data-design` | 数据 | 工厂造数、租户隔离、脱敏 | 不准依赖「库里碰巧有 id=1」 |
| `test-case-compile` | 编译器 | 人确认且说「导出」后，YAML → CSV/Postman/pytest/Playwright | 不改 Oracle 来迁就脚本 |

作者和评审必须拆开：同一个 Agent 既写又给自己打分，质量会塌。

---

## 5. 核心设计（四个模型）

模板挂在这四个模型上。缺一个，Skill 就会退化成填空。

1. **对象模型**  
   先拆成：资源、操作、状态机、业务规则、用户旅程。对象没写清，禁止出用例列表。

2. **风险与覆盖**  
   先画覆盖矩阵（测 / 不测 / 延后），再派生用例。  
   「不测」必须写原因。组合爆炸用 pairwise，禁止无意义笛卡尔积。

3. **Oracle（怎么知道过了）**  
   禁止整段预期为「成功、符合预期、页面正常」。  
   必须是：HTTP 码 + 业务错误码、库存不变量、有无副作用、页上可见文案等。

4. **数据与隔离**  
   接口用例默认自己造数、自己清理。ToB 默认准备跨租户攻击者账号。

---

## 6. 接口 vs 功能 vs 异步（必须拆层）

| 层 | 拥有 | 不拥有 |
| --- | --- | --- |
| 接口 `api` | 契约、字段、鉴权/越权、错误码、幂等、并发、副作用 | 按钮文案、多页点击 |
| 功能 `functional` | 用户旅程、页上结果、补偿流 | query 参数类型校验 |
| 异步 `async` | 回调/MQ 重放、毒消息、延迟 | 页面转圈动画本身 |

功能用例必须填 `covered_by_api`，标明字段校验已由哪条接口用例覆盖。混层评审失败。

---

## 7. 人怎么用（演示路径）

自然语言，**没有斜杠命令**。

```text
同事：给这份 OpenAPI 写接口用例和结算旅程
   ↓
Agent：读契约 → 对象模型 → 覆盖矩阵 → suite.yaml
       评审 Skill 标成 recommended（建议通过）
       停下来问：这版是否确认通过？
   ↓
同事：确认 / 通过
   ↓
Agent：review.status=approved 且 confirmed_by=human
   ↓
同事：导出禅道（或 Postman / pytest）
   ↓
Agent：生成物只进 .export/
   ↓
同事以后再说「进 tests」
   ↓
Agent：才从 .export/ 拷到 tests/generated/
```

**一次人确认**解开的矛盾：既要自动化脚本，又不想写用例时倒出代码。  
确认的是「这版 YAML 可以当公司资产」；进 `tests/` 是第二次、更窄的同意。

同一句话「通过，帮我导出禅道」= 确认 + 导出，仍不会自动进 `tests/`。

---

## 8. 仓库结构（讲解时可对着 GitHub 打开）

```text
Interface_function_case/
├── .cursor-plugin/          # 让 GitHub URL 能被 Cursor 当插件导入
│   ├── marketplace.json     # 市场清单，插件名 test-case-authoring
│   └── plugin.json
├── plugin.json              # Agent Plugins 标准清单（兼容）
├── .cursor/skills/          # 项目内 Skill（克隆本仓即生效）
├── skills/                  # 插件安装时用的同一套 Skill 副本
├── testops/                 # schema、catalog、清单、反例、金样契约
├── cases/orders/            # 金样：覆盖矩阵 + 16 条用例
├── scripts/tcase.py         # 校验 YAML；按需导出
├── tests/test_tcase.py      # 校验器自己的单测
├── .github/workflows/       # GitHub CI：只 validate，不导出、不打接口
└── docs/
    ├── TECH-REVIEW.md       # 本文件（给评审讲）
    ├── TECHNICAL-SCHEME.md  # 详细技术方案
    └── DECISIONS.md         # 10 个产品决策的锁定结果
```

**唯一真相是 YAML**（`cases/<模块>/coverage.yaml` + `suite.yaml`）。  
禅道、Excel、Postman、pytest、Playwright 都是导出，不能反过来改设计。

---

## 9. 提示词里真正写死的规则（评审重点）

1. 没有覆盖矩阵，不出用例列表  
2. 预期禁止「成功 / 符合预期 / 页面正常」  
3. 没 OpenAPI，接口用例停下来问人  
4. 步骤中文，编号/path 英文，优先级 P0–P3  
5. 必须追溯需求 ID  
6. 默认按 ToB 多租户 + 资金/券 + 强监管；内部工具要跳过必须写 `waivers`  
7. Agent 不得自己 `approved`，不得写 `confirmed_by: human`  
8. 未要求导出时不生成脚本；导出不得写入 `tests/`

V1 硬门禁 Catalog（有对应对象就必须在矩阵里出现）：

鉴权/越权、列表、金额、文件、幂等、并发、时间、状态机、异步。

---

## 10. 机器门禁（Skill 之外还有一层）

`scripts/tcase.py` 和 GitHub Actions 不替代人，只拦住明显坏资产：

| 检查 | 作用 |
| --- | --- |
| JSON Schema | 缺追溯、缺 Oracle、层和字段对不上 |
| 禁止词 | 整段预期/前置是空话 |
| 矩阵对齐 | 格子指向的用例 ID 必须存在，反之亦然 |
| 导出守卫 | 没有人确认 → 拒绝编译；目标在 `tests/` → 拒绝，必须 `promote` |
| 反例 | Agent 自行 approved、混层、预期「成功」必须失败 |

GitHub CI **只跑 YAML 校验和上述单测**，不跑真实接口，也不生成脚本。

---

## 11. 金样（演示用）

路径：`cases/orders/`  
契约：`testops/fixtures/orders.openapi.yaml`

覆盖结算域：下单、库存为 0、跨租户、未登录、幂等、并发抢库存、券过期、实付为负、列表隔离、超大发票、非法状态迁移、支付回调及重放、Web 主旅程。

用来证明：Skill 要求的矩阵、拆层、Oracle、人确认字段，是可以落地成可校验 YAML 的，不是口号。

---

## 12. 安装与分发

| 谁 | 怎么装 |
| --- | --- |
| 你自己，任意本地项目 | Customize → From GitHub Repository → 粘贴仓库 URL → 安装 `test-case-authoring`（选 **user** 则本机所有项目可用） |
| 同事 | 同一条 URL，同样步骤。仓库是 public |
| 业务仓 / Cloud Agent | 把 `.cursor/skills/` 提交进那个仓库更稳（云端不一定带你本机 user 插件） |

URL：`https://github.com/qiao021342111/Interface_function_case`

---

## 13. 本期明确不做

- 不是禅道/MeterSphere 替代品，只导出 CSV  
- 不是性能、安全扫描平台（只以 catalog 挂钩）  
- 不做 GraphQL、gRPC、原生 App  
- 不在写用例时自动生成可跑绿的 pytest/Playwright（骨架要等人开口，选择器不乱编）  
- CI 不充当环境冒烟

---

## 14. 评审时建议怎么讲（10 分钟节奏）

1. **问题**（1 min）：模板解决不了「测什么、怎么算过」  
2. **定义**（1 min）：Skill = 提示词；插件 = 安装包  
3. **流程**（2 min）：对着第 7 节画「写 → 评 → 人确认 → 导出」  
4. **拆层**（2 min）：接口 / 功能 / 异步各管什么  
5. **打开一个 Skill**（2 min）：`test-case-authoring/SKILL.md` 的硬规则 + `test-case-review` 的「人确认」  
6. **打开金样**（1 min）：`cases/orders/suite.yaml` 里一条库存不足用例的 Oracle  
7. **安装**（1 min）：GitHub URL，不是再装别的软件  

被追问「AI 会不会自己放行」：不会。脚本检查 `confirmed_by` 必须是 `human`；Agent 提示词禁止代写该字段。

被追问「会不会污染业务测试目录」：导出只进 `.export/`；进 `tests/` 要再说一次。

被追问「和 Apifox/禅道什么关系」：它们是导出目标。设计模型里不出现禅道字段名。

---

## 15. 相关文档

| 文档 | 用途 |
| --- | --- |
| 本文件 | 评审讲解 |
| [TECHNICAL-SCHEME.md](TECHNICAL-SCHEME.md) | 完整技术方案（模型、门禁、节奏） |
| [DECISIONS.md](DECISIONS.md) | 10 个问卷决策如何锁定 |
| [../README.md](../README.md) | 安装与本地命令 |
| `.cursor/skills/*/SKILL.md` | 实际提示词原文 |
