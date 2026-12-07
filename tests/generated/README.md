# 人同意后才从 `.export/` 同步到这里

默认是空的。GitHub CI 不往这里写文件。

只有对话里的人明确说「进 tests / 同步到测试目录 / 正式入库自动化」之后，Agent 才允许 `tcase.py promote`。
