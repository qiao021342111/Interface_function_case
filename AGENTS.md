# Agent 约定

当用户要求编写、补齐、评审或导出 **接口测试用例 / 功能测试用例 / API test cases** 时：

1. 先读并遵循 [`.cursor/skills/test-case-authoring/SKILL.md`](.cursor/skills/test-case-authoring/SKILL.md)。
2. 按层再读 `api-test-design`、`functional-test-design`、`test-data-design`。
3. 交付前必须走 `test-case-review`。作者不得自己宣布完备。
4. Agent 只能把评审标成 `recommended` 或 `rejected`。`approved` + `confirmed_by: human` 必须等人用自然语言确认。
5. 人确认之后，并且人再说「导出 / 生成脚本 / 导出禅道」等，才走 `test-case-compile`，产物只进 `.export/`。
6. 人再说「进 tests / 同步到测试目录」才 `promote`。不要主动拷进 `tests/`。
7. 不设斜杠命令。人怎么说都行。
8. 用例唯一真相是 `cases/**/*.yaml`。决策锁定见 [`docs/DECISIONS.md`](docs/DECISIONS.md)。
9. **禁止臆造。** 只根据用户给出的文档/契约/确认回复写用例。有冲突或缺口先问人，确认前不要写 YAML/Excel。Catalog 不能当需求用。
