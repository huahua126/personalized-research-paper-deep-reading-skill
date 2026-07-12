# personalized-research-paper-deep-reading-skill

中文 | [English](#english)

`personalized-research-paper-deep-reading-skill` 是一个基于论文原文、按照用户个人思考逻辑链讲解科研论文的 Codex Skill。

它会从“论文原文—用户理解文档”中提炼用户的阅读操作与思考方式，并在阅读新论文时按照相同逻辑组织内容：

任务坐标 → 摘要初步理解 → Introduction 问题因果链 → 作者解决思路 → 整体方法流程 → 核心模块输入与输出 → 模块之间的衔接 → 关键公式 → 具体样本流程

所有解释都以当前论文原文为基础。论文没有说明的原因、步骤、变量或连接会被明确标记，而不是由模型自行补全。

Skill 调用名称：`$personalized-research-paper-deep-reading-skill`

## 它解决什么问题

普通论文总结常常平均概括各章节、复述术语，或者为了让叙述连贯而补充作者没有写出的原因。这个 Skill 把重点放在“方法是怎样被推导并运行的”：

- 先确定论文究竟在解决什么任务，而不是直接进入模块名词。
- 追踪“问题—原因—作者思路—设计”的因果链，并允许原文缺失其中某一环。
- 按输入、处理、输出和下一步拆解方法模块，明确模块之间传递什么。
- 区分论文直接说明、基于多处原文的谨慎理解、辅助示例和论文未说明。
- 解释公式在方法中的位置、变量来源和输出用途；信息充分时才构造数值例子。
- 用一个具体样本重走论文真实流程，不添加论文不存在的步骤。
- 实验内容只在帮助确认方法变量、配置、约束或实现细节时使用。

它不是论文质量评价器、实验表格解读器或审稿助手。

## 证据边界

每个关键结论使用以下证据类型之一：

| 类型 | 含义 | 输出要求 |
| --- | --- | --- |
| `direct_statement` | 正文、公式、算法、图注或附录直接说明 | 给出页码、章节、公式或图等定位 |
| `supported_interpretation` | 多处原文共同支持的谨慎理解 | 使用“结合前后文可以理解为”等限制性表达 |
| `constructed_example` | 为理解而构造的数值、样本或类比 | 必须声明不是论文真实实验数据 |
| `not_stated` | 论文没有说明或证据不足 | 直接指出缺少什么，不用常识补齐 |
| `external` | 用户明确要求检索时使用的外部真实来源 | 核验题名、作者、年份、来源和链接 |

设计原因与有效性解释还分别记录状态：`explicit`、`supported_interpretation` 或 `not_stated`。因此，模块可以只有可靠的运行过程，而没有被迫生成作者未说明的设计动机。

### 简单示例

论文原文明确说明：模块根据目标模型返回的分数更新候选扰动。

论文未说明：论文没有进一步解释为什么选择当前更新形式。

通俗理解：可以把这一过程理解为根据每次查询返回的结果判断当前候选是否更有效。该说法只用于帮助理解反馈更新过程，不代表论文使用了额外机制。

## 阅读流程

1. 解析 PDF、DOCX、TXT、Markdown 或 HTML，建立可回溯的页码或文档块索引。
2. 识别任务坐标。对抗攻击论文还会检查攻击条件、模型反馈、载体、约束、停止条件和攻击结果。
3. 只根据摘要解释问题、困难、方法轮廓和一句话理解，不提前混入方法细节。
4. 按原文梳理 Introduction 因果链。缺失节点保留为 `not_stated`。
5. 从正文、图、公式、算法和必要的附录或实验设置还原方法图。
6. 逐模块解释位置、输入、处理、输出、下一步、原因状态、有效性状态和整体作用。
7. 对关键公式解释方法位置、变量来源、计算、输出和后续用途；数值示例是可选项。
8. 在原文证据充分时，用具体样本生成流程和可选的交互式 HTML 阅读器。
9. 只有用户明确提出时，才按当前论文的方法签名检索并核验相关阅读。

输出不要求一次完成。可以先建立任务坐标和问题链，再按模块继续深入。

## 个性化阅读档案

输入一篇论文原文和用户自己的理解文档后，Skill 学习的是阅读操作，不是样例论文的技术答案。它会比较：

- 用户优先关注和主动忽略什么；
- 用户如何调整论文原顺序；
- 用户如何追问问题的原因和后果；
- 用户如何拆解模块输入、处理、输出与连接；
- 用户如何解释公式、组织通俗语言和承认不确定性。

候选习惯分为：

- `global`：跨论文可稳定复用；
- `domain:adversarial-attacks`：只用于对抗攻击论文；
- `paper-specific`：只属于当前样例，不进入稳定档案。

单个样例中的模型名、变量、数据集、模块名和攻击机制不会直接成为通用规则。

## 安装

克隆仓库：

```bash
git clone https://github.com/huahua126/personalized-research-paper-deep-reading-skill.git
```

将完整目录放入 Codex skills 目录：

```text
~/.codex/skills/personalized-research-paper-deep-reading-skill/
```

Windows 常见位置：

```text
C:\Users\<用户名>\.codex\skills\personalized-research-paper-deep-reading-skill\
```

重新启动 Codex 或重新加载 Skill 后即可调用。

## 使用

### 阅读一篇新论文

```text
使用 $personalized-research-paper-deep-reading-skill 阅读这篇论文。请先建立任务坐标和 Introduction 问题链，再逐步讲解方法；论文没有说明的内容直接指出。
```

### 从样例学习阅读习惯

```text
使用 $personalized-research-paper-deep-reading-skill 对比这篇论文原文和我的理解 Word。只提取可迁移的阅读操作，区分 global、domain:adversarial-attacks 和 paper-specific。
```

### 深入一个模块

```text
使用 $personalized-research-paper-deep-reading-skill 解释方法中的第二个模块：说明它的位置、输入、处理、输出、下一步、提出原因和有效性证据。原文没有说明时不要推测。
```

### 解释一个公式

```text
使用 $personalized-research-paper-deep-reading-skill 解释公式 (6) 在方法中的位置、变量来源、计算结果和后续用途。只有信息充分时才给数值例子。
```

### 请求相关阅读

```text
使用 $personalized-research-paper-deep-reading-skill 根据当前论文的方法签名检索 5 篇相关论文，并核验题名、作者、年份、来源和链接。
```

## 轻量项目结构

```text
personalized-research-paper-deep-reading-skill/
├── SKILL.md
├── README.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── reading-profile.json
│   ├── profile-learning.md
│   ├── evidence-policy.md
│   ├── method-reasoning.md
│   ├── formula-and-example.md
│   ├── domain-adversarial-attacks.md
│   ├── search-and-recommendation.md
│   └── output-schema.md
├── scripts/
│   ├── extract_document.py
│   ├── build_profile_candidates.py
│   ├── validate_reading_profile.py
│   ├── validate_analysis.py
│   ├── validate_numeric_examples.py
│   └── render_method_reader.py
└── assets/
    └── method-reader/
```

`SKILL.md` 负责工作流路由，`references/` 保存可维护的阅读规则与证据契约，`scripts/` 提供文档提取和机械校验，`assets/` 提供可选阅读界面。它不依赖大型后端服务。

## 校验命令

```bash
python scripts/validate_reading_profile.py references/reading-profile.json
python scripts/validate_analysis.py paper-model.json
python scripts/validate_numeric_examples.py paper-model.json
python scripts/render_method_reader.py paper-model.json --output method-reader.html
```

`validate_analysis.py` 接受 `not_stated`，不要求完整 Introduction 链、不要求每个模块都有设计原因，也不要求每个公式都有例子。`validate_numeric_examples.py` 只校验实际存在的算术检查和免责声明。

## 当前限制

- PDF 公式、复杂双栏排版和方法图仍可能需要页面截图或人工核对。
- 原论文没有提供的信息无法由 Skill 恢复；它只会明确暴露缺口。
- 一对样例只能产生候选偏好，多篇样例才能提高稳定档案的可信度。
- 相关阅读依赖当前可用的网页检索能力和外部来源可访问性。
- 交互式 HTML 是可选视图，核心输出仍是轻量的 Markdown/JSON。

---

## English

`personalized-research-paper-deep-reading-skill` is a Codex Skill that explains research papers from the original text and organizes the explanation around a user's personal reasoning chain.

It learns reading operations from a source-paper/user-notes pair, then applies the transferable habits to new papers:

task coordinates → abstract preview → Introduction causal chain → author reasoning → overall method flow → module inputs and outputs → module handoffs → key formulas → sample-centered flow

Every explanation is grounded in the current paper. Missing reasons, steps, variables, or handoffs are marked explicitly instead of being completed from domain convention.

Skill invocation: `$personalized-research-paper-deep-reading-skill`

## What it solves

Generic summaries often cover every section evenly, repeat terminology, and silently invent connective reasoning. This Skill instead:

- identifies the exact task before explaining modules;
- reconstructs the problem–cause–reasoning–design chain while allowing missing links;
- traces every method module through input, processing, output, and next consumer;
- separates direct statements, supported interpretations, constructed examples, missing information, and external sources;
- explains a formula's place, variable origins, output, and downstream use before considering a numerical example;
- walks one concrete sample through only the steps supported by the paper;
- uses experiments only when they clarify method definitions or implementation details.

It is not a paper-ranking, experiment-review, or reviewer-style evaluation tool.

## Evidence model

The five evidence types are:

- `direct_statement`: explicitly stated in the paper, with a source locator;
- `supported_interpretation`: a cautious interpretation supported by multiple passages;
- `constructed_example`: a teaching example carrying the mandatory non-paper-data disclaimer;
- `not_stated`: absent or unsupported information, with the missing item named;
- `external`: verified external information used only for explicitly requested literature search.

Design reasons and effectiveness explanations use `explicit`, `supported_interpretation`, or `not_stated`. A module is therefore allowed to have a well-supported execution process without an invented design motivation.

## Installation

```bash
git clone https://github.com/huahua126/personalized-research-paper-deep-reading-skill.git
```

Place the complete directory at:

```text
~/.codex/skills/personalized-research-paper-deep-reading-skill/
```

Restart Codex or reload Skills.

## Usage

Read a new paper:

```text
Use $personalized-research-paper-deep-reading-skill to read this paper. Establish the task coordinates and Introduction causal chain first, then explain the method step by step. Mark anything not stated by the paper.
```

Learn from a paper/notes pair:

```text
Use $personalized-research-paper-deep-reading-skill to compare this source paper with my notes. Learn transferable reading operations, separating global, domain:adversarial-attacks, and paper-specific observations.
```

Deepen a module:

```text
Use $personalized-research-paper-deep-reading-skill to explain the second module: its position, input, processing, output, handoff, design-reason status, and effectiveness evidence. Do not infer missing mechanisms.
```

Explain a formula:

```text
Use $personalized-research-paper-deep-reading-skill to explain Equation (6), including its method position, variable origins, output, and downstream use. Add a numerical example only if the paper provides enough information.
```

## Lightweight architecture

The repository remains a small Codex Skill: `SKILL.md` routes the workflow, `references/` stores maintainable policies and profiles, `scripts/` performs extraction and deterministic checks, and `assets/` contains an optional self-contained reader. No heavyweight backend is required.

## Validation

```bash
python scripts/validate_reading_profile.py references/reading-profile.json
python scripts/validate_analysis.py paper-model.json
python scripts/validate_numeric_examples.py paper-model.json
python scripts/render_method_reader.py paper-model.json --output method-reader.html
```

The validators accept missing causal links and optional numerical examples while still checking evidence typing, source locators, arithmetic, and disclaimers.

## Limitations

- Complex PDF layouts, formulas, and figures may still require page-level visual inspection.
- The Skill cannot recover information absent from the paper; it exposes that absence.
- One example pair yields candidate habits, while repeated examples are needed for a high-confidence stable profile.
- Related-paper recommendations depend on available web search and accessible primary sources.
- The HTML reader is optional; Markdown and JSON remain the core outputs.
