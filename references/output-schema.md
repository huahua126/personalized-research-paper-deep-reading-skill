# `paper-model.json` 输出契约

## 顶层字段

- `paper`: 题名、作者、年份、来源和输入文件。
- `reading_profile`: 使用的档案版本和规则 ID。
- `task_coordinates`: 任务、对象、输入输出、条件和约束。
- `abstract_preview`: 问题、方法轮廓、困难和通俗概括。
- `intro_chain`: 有顺序的因果节点。
- `method_graph`: `modules` 与 `edges`。
- `formulas`: 关键公式及例子。
- `sample_flow`: 一个具体样本的完整流程。
- `uncertainties`: 原文缺失、冲突和排版疑点。
- `related_reading`: 已核验的推荐论文。

## 证据对象

```json
{
  "source_type": "paper",
  "locator": "PDF p.5, Sec. 3.2, Eq. (7)",
  "note": "该公式定义候选更新"
}
```

## 方法边

每条边至少包含 `from`、`to`、`payload` 和 `why_needed`，以便回答模块之间如何衔接。

## 自构造示例

在示例对象中设置 `constructed: true`，并包含固定免责声明。只有可确定计算的部分才放入 `checks`。
