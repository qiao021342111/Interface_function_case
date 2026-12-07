# Agent 约定

当用户要求编写、补齐、评审或导出 **接口测试用例 / 功能测试用例 / API test cases** 时：

1. 先读并遵循 [`.cursor/skills/test-case-authoring/SKILL.md`](.cursor/skills/test-case-authoring/SKILL.md)。
2. 按层再读 `api-test-design`、`functional-test-design`、`test-data-design`。
3. 交付前必须走 `test-case-review`。作者不得自己宣布完备。
4. 只有用户明确要求生成脚本或导出时，才走 `test-case-compile`。
5. 用例唯一真相是 `cases/**/*.yaml`。决策锁定见 [`docs/DECISIONS.md`](docs/DECISIONS.md)。
