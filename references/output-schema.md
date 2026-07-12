# `paper-model.json` 轻量输出约定

这个中间模型用于组织论文阅读结果，不是要求模型补齐所有字段的严格模板。字段缺失时先重新检查原文；原文明示时补充，原文未说明时直接承认，不得为通过校验而使用领域常识推断。

## 最小核心结构

```json
{
  "paper": {
    "title": "论文题名"
  },
  "method_graph": {
    "modules": [
      {
        "id": "m1",
        "name": "核心方法",
        "description": "论文对核心方法的主要说明"
      }
    ]
  }
}
```

硬性核心只有：

- `paper`：非空对象，并至少提供题名、来源、输入文件或其他可识别信息之一；
- `method_graph`：非空对象，包含可继续使用的核心方法内容；
- `modules` 存在时必须是列表；
- 每个模块至少包含非空 `id`、`name`，以及 `description`、`process`、`formal`、`plain`、`summary` 或 `role` 中的一项主要说明；
- 模块 ID 不能重复。

## 推荐但非必填的顶层字段

- `reading_profile`
- `task_coordinates`
- `abstract_preview`
- `intro_chain`
- `formulas`
- `sample_flow`
- `uncertainties`
- `related_reading`

其中 `abstract_preview`、`intro_chain`、`formulas` 和 `sample_flow` 缺失时只产生 warning，不会使分析失效。`related_reading` 仅在用户明确要求检索相关阅读时使用，缺失或为空不产生 warning；字段存在时仍检查其数据类型。

## 方法模块的可选字段

不同模块可能是数据变换、损失函数、约束策略、训练机制或判断条件，因此不强制统一为完整输入—处理—输出结构。可按论文实际情况使用：

- `position`
- `reason`
- `input`
- `process`
- `output`
- `next`
- `role`
- `why_effective`
- `formal`
- `plain`
- `example`
- `locator`
- `missing_information`

缺少 `input`、`process`、`output`、`next`、`role` 或 `reason` 时，校验器只提醒重新检查原文。

## 可选状态

需要明确字段边界时，可以使用嵌套形式：

```json
{
  "input": {
    "status": "explicit",
    "value": "上一模块输出的候选特征"
  },
  "output": {
    "status": "not_stated",
    "note": "论文没有单独定义该模块的输出形式"
  },
  "next": {
    "status": "not_applicable"
  }
}
```

也兼容配对状态字段，例如 `reason_status` 与 `reason`。状态只允许：

- `explicit`：论文明确说明；必须有具体 `value` 或实际内容；
- `not_stated`：论文没有明确说明；允许没有 `value`，可以填写 `note`；
- `not_applicable`：该字段不适用；不要求内容。

状态完全可选，不要求所有字段都使用。

## 原文位置

可以直接使用：

```json
{
  "locator": "PDF p.5, Sec. 3.2, Eq. (7)"
}
```

也可以在 `evidence`、`sources` 或 `source_locations` 列表中保存定位。缺少 locator 只产生 warning。补充定位前必须重新检查原文，不能编造页码。

## 谨慎理解和缺失内容

不要求每个结论填写统一证据标签。输出仍必须遵守：

- 原文明确说明的内容才作为事实；
- 根据上下文得到的理解使用“结合前后文可以理解为……”等限制性表达；
- 原文没有说明时直接写“论文未说明”或“根据当前原文无法确定”；
- 通俗解释不能增加论文不存在的技术步骤。

## 公式和示例

`formulas` 是可选列表。公式可以只有表达式和主要解释，也可以包含位置、变量、计算、输出、下一步和示例。论文没有需要单独解释的公式时可以省略。

自行构造的数值或样本示例必须包含：

```json
{
  "constructed": true,
  "disclaimer": "用于辅助理解的示例，并非论文中的真实实验数据。"
}
```

只有可验证的确定性算术写入 `checks`，并使用 `scripts/validate_numeric_examples.py` 复核。

## 校验器边界

`scripts/validate_analysis.py` 只检查 JSON、核心结构、明显类型错误、重复模块 ID、状态与内容的明显矛盾，并对非固定内容给出 warning。它不读取或理解论文语义，也不能判断某个结论是否真的有原文支持。
