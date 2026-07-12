# `paper-model.json` 轻量输出约定

这个中间模型用于组织完整论文阅读结果。它不是要求模型把每个方法模块强行补成统一模板，但核心阅读阶段必须保留，不能因为暂时没有提取到内容而省略。

## 固定核心阅读字段

完整论文阅读必须包含以下顶层字段：

- `paper`：对象；
- `task_coordinates`：对象；
- `abstract_preview`：对象；
- `intro_chain`：列表；
- `method_graph`：对象；
- `formulas`：列表；
- `sample_flow`：对象；
- `uncertainties`：列表；
- `stage_status`：对象，覆盖除 `paper` 外的七个核心阅读阶段。

字段存在不代表必须强行填满。无法得到内容时，必须通过 `stage_status` 说明原因：

- `completed`：已经根据论文原文完成分析，对应字段必须有实际内容；
- `not_stated`：重新核对相关原文后，确认论文没有明确说明；必须填写 `note`，并尽可能记录 `checked_locations`；
- `unresolved`：当前解析结果或模型暂时无法确认；必须填写 `note`，并尽可能记录 `checked_locations`。这不能用于断言论文没有说明；
- `not_applicable`：该阶段不适用于当前论文；必须填写 `note` 说明原因。

没找到不等于论文没写。不得使用领域常识填补论文没有说明的步骤或机制。`related_reading` 仍是可选列表，只在用户明确要求检索相关阅读时使用；缺失或为空不产生 warning。

## 完整示例

```json
{
  "paper": {
    "title": "Example Paper"
  },
  "task_coordinates": {
    "problem": "论文研究的问题"
  },
  "abstract_preview": {
    "method_outline": "摘要中的方法轮廓"
  },
  "intro_chain": [
    {
      "type": "现有方法",
      "statement": "现有方法的基本情况"
    }
  ],
  "method_graph": {
    "overview": "整体方法的运行逻辑",
    "modules": [
      {
        "id": "m1",
        "name": "核心模块",
        "description": "模块的主要作用"
      }
    ]
  },
  "formulas": [],
  "sample_flow": {},
  "uncertainties": [
    {
      "description": "当前无法确认公式结构"
    }
  ],
  "stage_status": {
    "task_coordinates": {
      "status": "completed"
    },
    "abstract_preview": {
      "status": "completed"
    },
    "intro_chain": {
      "status": "completed"
    },
    "method_graph": {
      "status": "completed"
    },
    "formulas": {
      "status": "unresolved",
      "note": "PDF文本提取没有完整保留公式，需要核对原始页面。",
      "checked_locations": [
        "PDF p.5"
      ]
    },
    "sample_flow": {
      "status": "unresolved",
      "note": "当前无法确认模块之间的数据传递形式。"
    },
    "uncertainties": {
      "status": "completed"
    }
  }
}
```

该示例会通过核心结构检查，并针对 `sample_flow` 缺少 `checked_locations`、两个 `unresolved` 阶段需要重新核对原文以及示例模块缺少可选字段产生 warning。

## 方法图与模块

`method_graph` 必须包含 `overview`、`summary`、`description`、`flow` 或 `modules` 中至少一项可用内容。`modules` 存在时必须是列表；每个模块只硬性要求：

- 非空 `id`；
- 非空 `name`；
- `description`、`process`、`formal`、`plain`、`summary` 或 `role` 中至少一项主要说明。

模块 ID 不能重复。`input`、`process`、`output`、`next`、`role`、`reason` 等字段是可选的；缺失时校验器只提示重新检查原文，不要求模型自行补齐。

## 模块内部可选状态

模块内部字段与阶段状态分开。模块字段可按需使用：

- `explicit`：论文明确说明，必须有具体内容；
- `not_stated`：核对原文后，论文没有明确说明；
- `not_applicable`：该字段不适用于当前模块。

不要把阶段状态 `completed` 或 `unresolved` 用于模块内部字段，也不要求每个字段都填写状态。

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

## 原文位置与不确定性

可以直接使用 `locator`，也可以在 `evidence`、`sources` 或 `source_locations` 列表中保存定位。缺少 locator 只产生 warning。补充定位前必须重新检查原文，不能编造页码。

原文明确说明的内容才能作为事实；根据多处上下文得到的理解必须使用限制性语言；当前系统没有识别出来时使用阶段状态 `unresolved`，不能直接写成“论文未说明”。

## 构造示例

任意层级的自行构造数值、样本或类比必须包含：

```json
{
  "constructed": true,
  "disclaimer": "用于辅助理解的示例，并非论文中的真实实验数据。"
}
```

只在信息充分时构造公式数值例子。确定性算术可以写入 `checks`，并使用 `scripts/validate_numeric_examples.py` 复核。

## 校验器边界

`scripts/validate_analysis.py` 只检查 JSON、固定核心字段、类型、阶段状态与内容的一致性、重复模块 ID、显式状态的空内容和构造示例免责声明。它不读取或理解论文语义，不判断某条结论是否真的得到原文支持，也不调用大模型。
