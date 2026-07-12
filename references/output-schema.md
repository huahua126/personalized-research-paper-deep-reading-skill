# `paper-model.json` 输出契约

这个中间模型用于把“论文原文、谨慎理解、辅助示例、论文未说明、外部检索”分开保存。字段是证据边界，不是要求模型把论文没有写的内容补齐。

## 顶层结构

必需字段：

- `paper`：题名、作者、年份、来源和输入文件。
- `reading_profile`：使用的档案版本和规则 ID。
- `task_coordinates`：每个任务坐标都是独立的结论对象。
- `abstract_preview`：只使用摘要中的内容。
- `intro_chain`：按顺序保存问题链节点；允许缺少环节。
- `method_graph`：包含 `modules` 与 `edges`。

可选字段：

- `formulas`：只收录理解方法所需的关键公式；公式可以没有数值示例。
- `sample_flow`：原文足以支持时，用具体样本串联流程。
- `uncertainties`：缺失、冲突、排版疑点和无法确认的衔接。
- `related_reading`：只有用户明确要求检索时才生成。

## 通用结论字段

任务坐标、摘要节点、Introduction 节点、模块、边和公式中的关键结论应支持：

```json
{
  "value": "结论或解释",
  "evidence_type": "direct_statement",
  "evidence": [
    {
      "locator": "PDF p.5, Sec. 3.2, Eq. (7)",
      "note": "该位置直接定义候选更新"
    }
  ],
  "uncertainty": "",
  "missing_information": [],
  "constructed": false,
  "disclaimer": ""
}
```

`evidence_type` 只能是：

- `direct_statement`
- `supported_interpretation`
- `constructed_example`
- `not_stated`
- `external`

`not_stated` 可以没有证据定位，但必须在 `missing_information` 或 `uncertainty` 中说明缺少什么。`supported_interpretation` 必须保留原文定位和限制性表达。`external` 的证据对象必须含真实 URL。

## Introduction 节点

```json
{
  "type": "cause",
  "statement": "论文指出了现象，但没有解释具体成因。",
  "evidence_type": "not_stated",
  "evidence": [],
  "uncertainty": "不能用领域常识补充成因。",
  "missing_information": ["问题产生的具体原因"]
}
```

不要求 `intro_chain` 达到固定长度，也不要求问题、原因、后果、思路和设计全部存在。

## 方法模块

每个模块记录：`id`、`name`、`position`、`input`、`process`、`output`、`next`、`role`、`reason_status`、`effectiveness_status`、`evidence_type`、`evidence`、`uncertainty` 和 `missing_information`。可选字段包括 `reason`、`author_idea`、`why_effective`、`formal`、`plain` 和 `example`。

```json
{
  "id": "m2",
  "name": "候选更新",
  "position": "模型反馈之后",
  "reason": "论文未说明为什么选择这一具体更新形式。",
  "reason_status": "not_stated",
  "input": "上一轮候选与目标模型返回的分数",
  "process": ["根据论文给出的规则计算新候选"],
  "output": "更新后的候选",
  "next": "送入下一轮查询",
  "why_effective": "论文未进一步说明理论原因。",
  "effectiveness_status": "not_stated",
  "role": "推进攻击候选迭代",
  "evidence_type": "direct_statement",
  "evidence": [{"locator": "PDF p.6, Algorithm 1"}],
  "uncertainty": "更新形式的选择动机无法确认。",
  "missing_information": ["设计原因", "理论有效性解释"]
}
```

`reason_status` 与 `effectiveness_status` 只能是 `explicit`、`supported_interpretation` 或 `not_stated`。状态为 `not_stated` 时不要求生成原因或有效性机制。

模块顶层 `evidence_type` 描述已写出的运行过程；`reason_status` 与 `effectiveness_status` 独立描述设计原因和有效性是否有依据，不能因为过程有直接证据就把未说明的原因标成 `explicit`。

## 方法边

每条边至少记录 `from`、`to`、`payload`，并使用通用证据字段说明模块衔接是否明确。`why_needed` 可以省略；论文未说明时不得为了填字段而推测。

## 公式与示例

公式对象支持 `position`、`why_here`、`variables`、`process`、`output`、`next`、`reason_status`、通用证据字段和可选的 `examples`。

自行构造的例子必须设置：

```json
{
  "constructed": true,
  "evidence_type": "constructed_example",
  "disclaimer": "用于辅助理解的示例，并非论文中的真实实验数据。"
}
```

只有可验证的算术写入 `checks`。如果变量、范围或计算过程不足，保留 `examples: []`，并在 `missing_information` 中说明原因。

## 输出原则

- 不为了满足结构而生成论文没有提供的内容。
- 通俗解释与正式解释共享同一证据边界。
- 具体样本流程的每一步都带证据类型；无法确认的连接用 `not_stated`。
- 推荐论文只使用 `external`，不能与当前论文原文证据混用。
