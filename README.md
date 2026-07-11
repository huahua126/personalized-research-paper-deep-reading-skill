# Personalized Research Paper Deep Reading Skill

> A personalized Codex Skill that learns how a user reads research papers and applies those habits to explain the logic of methods.

Codex Skill ID: `$read-methods-my-way`

[中文说明](#中文说明) · [English](#english)

## 中文说明

### 这是什么

`read-methods-my-way` 不是通用的“论文摘要生成器”，而是一个学习并执行个人科研阅读习惯的 Codex Skill。

它从“论文原文—用户理解文档”样例中分析用户如何选择重点、恢复问题因果链、拆解方法、解释公式、组织语言和重画流程。面对一篇新论文时，它会按照已经学到的阅读习惯解释方法，而不是机械模仿样例中的句子或技术内容。

当前版本包含对抗攻击论文的领域适配器，但核心阅读档案与方法分析流程不依赖某一篇论文，也不把 Patch、IoU、目标跟踪等样例机制写成固定模板。

### 解决什么问题

普通论文总结经常存在以下问题：

- 对摘要、相关工作、方法和实验平均用力，抓不住真正重要的方法逻辑；
- 只复述专业术语和模块名称，没有解释作者为什么这样设计；
- 分别介绍每个模块，却没有说明模块之间传递了什么；
- 公式只翻译符号，没有解释变量来源、计算过程和后续用途；
- 原论文框架图过于抽象，读完仍不知道一个样本如何经过完整方法；
- 语言过于学术化，或者为了通俗而改变论文原意；
- 没有清楚区分论文事实、合理推断和系统构造的辅助示例；
- 每次阅读都要重新输入一大段个性化要求，输出风格仍不稳定。

这个 Skill 把这些阅读要求保存为可执行、可验证、可更新的个人阅读档案。

### 核心能力

#### 1. 从样例学习阅读习惯

输入一组或多组：

```text
论文原文 + 用户自己的理解文档
```

Skill 会对齐两份文档，识别用户进行了哪些阅读操作：

- 保留或忽略了什么；
- 如何调整原论文的解释顺序；
- 如何从模型性质连接到方法困难；
- 如何区分研究空白与可直接解决的机制缺陷；
- 是否偏好原因优先、具体后果、模块衔接或样本流程；
- 需要怎样的语言、公式粒度、证据定位和互动方式。

学习结果带有来源、适用范围和置信度，避免从单个样例过度推断。

#### 2. 建立 Introduction 的问题因果链

将论文重新组织为：

```text
现有方法如何处理
→ 存在什么不足
→ 为什么产生这个不足
→ 造成什么具体后果
→ 作者由此产生什么思考
→ 提出什么设计
→ 为什么可能缓解问题
```

#### 3. 拆解方法和模块衔接

对整体方法和每个核心模块优先回答：

```text
为什么需要
→ 对应什么问题
→ 作者的核心思考
→ 输入是什么
→ 内部如何处理
→ 输出是什么
→ 交给下一步做什么
→ 为什么可能有效
→ 对整体任务有什么作用
```

#### 4. 提供三层解释

- **正式解释**：保留准确的技术逻辑、变量和约束；
- **通俗解释**：用自然语言解释作者的思考过程；
- **具体示例**：让一个简单样本经过模块，展示中间状态。

三层解释必须保持一致，通俗解释不能引入论文不存在的机制。

#### 5. 解释并校验公式案例

重要公式会说明：

- 为什么出现在这里；
- 每个变量来自哪里；
- 输入、计算和输出分别是什么；
- 输出如何影响下一步；
- 为什么采用这种形式。

上下文充分时，Skill 会构造数值案例，并用脚本复核算术结果。所有自构造内容都会明确标记：

> 用于辅助理解的示例，并非论文中的真实实验数据。

#### 6. 用具体样本重画方法流程

不简单复刻作者的框架图，而是显示：

```text
输入样本
→ 第一步操作
→ 中间结果
→ 为什么需要该结果
→ 下一模块如何使用
→ 判断与循环
→ 最终输出
→ 如何完成论文任务
```

#### 7. 证据定位与防止误读

- 关键解释关联页码、章节、公式号或图号；
- 区分论文直接陈述、有证据支持的推断和辅助案例；
- 发现图文冲突、变量缺失或疑似排版错误时明确标注；
- 不根据实验提升数字反推方法机制；
- 默认不评价论文质量或详细分析实验表格。

#### 8. 基于方法签名推荐论文

先理解任务、输入模态、方法条件、反馈、瓶颈和核心机制，再检索真实论文。推荐关系包括：

- 相同问题的不同解法；
- 当前方法的前置工作；
- 后续扩展；
- 有助于理解某个核心模块的论文。

### 如何安装

将整个文件夹复制到 Codex 的个人 Skill 目录：

```text
~/.codex/skills/read-methods-my-way/
```

Windows 通常对应：

```text
C:\Users\<用户名>\.codex\skills\read-methods-my-way\
```

如果技能列表没有立即更新，请新建任务或重新启动 Codex。

### 如何使用

#### 按个人习惯阅读一篇新论文

```text
使用 $read-methods-my-way 阅读这篇论文。
先识别任务和研究条件，再梳理 Introduction 的问题因果链，最后拆解整体方法和模块关系。
```

#### 从新的样例学习阅读习惯

```text
使用 $read-methods-my-way 对比这篇论文和我的理解文档，提取新的阅读习惯候选。
不要直接覆盖现有阅读档案，先告诉我哪些规则值得更新。
```

#### 只深入一个模块

```text
使用 $read-methods-my-way 解释方法中的第二个模块：
为什么需要、输入输出是什么、怎样与上一模块衔接，并给一个具体样本。
```

#### 解释公式

```text
使用 $read-methods-my-way 解释公式 (6)。
说明变量来源和后续用途；如果上下文充分，给一个可计算的数值例子。
```

#### 生成交互式阅读材料

```text
使用 $read-methods-my-way 为这篇论文生成 paper-model.json、阅读指南、Mermaid 流程图和交互式 HTML 阅读器。
```

### 输出形式

一次完整阅读可以生成：

```text
paper-reading/
├── reading-guide.md
├── method-reader.html
├── paper-model.json
├── evidence-map.json
├── diagrams/
│   └── overall-flow.mmd
└── related-reading.md
```

不要求一次生成全部内容。可以先建立任务坐标和问题链，再逐模块深入。

### 项目结构

```text
read-methods-my-way/
├── SKILL.md
├── README.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── reading-profile.json
│   ├── profile-learning.md
│   ├── method-reasoning.md
│   ├── formula-and-example.md
│   ├── evidence-policy.md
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

### 适用边界

- 最适合以方法创新为核心、需要理解因果设计和数据流的研究论文；
- 当前对抗攻击适配器覆盖白盒/黑盒条件、攻击反馈、扰动形式、约束和任务类型；
- PDF 的复杂公式和多栏排版仍可能需要渲染页面进行视觉核对；
- 个人阅读档案来自有限样例时，观察规则应保持中等或较低置信度，等待更多反馈验证；
- Skill 帮助理解论文，不替代原文核对，也不自动评价论文质量。

---

## English

### What it is

`read-methods-my-way` is not a generic paper summarizer. It is a Codex Skill that learns and executes a user's personal research-paper reading habits.

It compares source papers with the user's own understanding notes to learn how the user selects important content, reconstructs causal problem chains, decomposes methods, explains formulas, organizes language, and redraws workflows. When given a new paper, it applies those reading operations instead of copying sentences or technical mechanisms from the examples.

The current version includes an adversarial-attack domain adapter, while the core reading profile and method-reasoning workflow remain domain-independent.

### Problems it solves

Generic paper summaries often:

- summarize every section with similar weight;
- repeat technical terms without explaining why a design is needed;
- describe modules independently without tracing their handoffs;
- translate formula symbols without showing variable origins or downstream effects;
- reproduce an abstract framework without showing how one sample moves through it;
- use language that is too academic or oversimplifies the original method;
- mix paper facts, model inferences, and invented examples;
- require the user to repeat the same long reading instructions for every paper.

This Skill stores those preferences as an executable, evidence-aware, and updateable reading profile.

### Main capabilities

#### 1. Learn reading habits from paired examples

Given one or more pairs of:

```text
source paper + user's own understanding notes
```

the Skill aligns the two documents and identifies operations such as selection, omission, reordering, causal expansion, plain-language rewriting, example construction, and visual restructuring.

Each learned rule keeps its origin, scope, evidence, and confidence so that one paper-specific mechanism is not mistaken for a global reading preference.

#### 2. Reconstruct the Introduction as a causal chain

```text
existing approach
→ limitation
→ cause of the limitation
→ concrete consequence
→ author's reasoning
→ proposed design
→ why the design may help
```

#### 3. Decompose methods and module handoffs

For the overall method and every important module, it asks:

```text
Why is it needed?
→ What problem does it address?
→ What is the author's idea?
→ What is the input?
→ What happens internally?
→ What is the output?
→ How does the next step use it?
→ Why may it work?
→ What role does it play in the full task?
```

#### 4. Provide three explanation layers

- **Formal**: preserves technical logic, variables, and constraints;
- **Plain-language**: explains the author's reasoning naturally;
- **Concrete example**: traces a simple sample through intermediate states.

The three layers must remain consistent with each other.

#### 5. Explain formulas with verified examples

For important formulas, the Skill explains why the formula appears, where variables come from, how the calculation works, and how the result affects later steps.

When the context is sufficient, it constructs small numeric examples and verifies the arithmetic with a bundled script. Every invented example is labeled as an aid to understanding rather than paper data.

#### 6. Redraw a sample-centered workflow

Instead of copying the authors' architecture figure, it traces:

```text
input sample
→ operation
→ intermediate result
→ why that result is needed
→ next module
→ decisions and loops
→ final output
→ completion of the research task
```

#### 7. Preserve evidence and uncertainty

- attaches page, section, equation, or figure locators to important explanations;
- separates direct paper statements, supported inferences, and constructed examples;
- surfaces internal conflicts and suspected typesetting errors;
- avoids inferring method mechanisms from experimental improvements;
- keeps experiments secondary unless they are necessary to understand the method.

#### 8. Recommend related papers by method signature

The Skill first identifies the task, modality, conditions, feedback, main bottleneck, constraints, and core mechanism. It then searches for verified prior work, alternative solutions, follow-up extensions, or papers that clarify a core module.

### Installation

Copy the complete folder to your personal Codex skills directory:

```text
~/.codex/skills/read-methods-my-way/
```

On Windows, this is usually:

```text
C:\Users\<username>\.codex\skills\read-methods-my-way\
```

Start a new task or restart Codex if the Skill does not appear immediately.

### Usage

#### Read a new paper using the personal profile

```text
Use $read-methods-my-way to read this paper.
Identify the task and research conditions, reconstruct the Introduction causal chain,
and then explain the overall method and module handoffs.
```

#### Learn from another paper-note pair

```text
Use $read-methods-my-way to compare this paper with my own notes.
Propose new reading-profile rules, but do not overwrite the stable profile until I approve them.
```

#### Deepen a single module

```text
Use $read-methods-my-way to explain the second module:
why it is needed, its inputs and outputs, its relationship with the previous module,
and one concrete sample trace.
```

#### Explain a formula

```text
Use $read-methods-my-way to explain Equation (6).
Trace every variable to its source and show a numeric example if the context is sufficient.
```

#### Generate a portable reading package

```text
Use $read-methods-my-way to generate paper-model.json, a reading guide,
a Mermaid method flow, and an interactive HTML reader for this paper.
```

### Outputs

A complete run can produce:

```text
paper-reading/
├── reading-guide.md
├── method-reader.html
├── paper-model.json
├── evidence-map.json
├── diagrams/
│   └── overall-flow.mmd
└── related-reading.md
```

The workflow is progressive: users can begin with task coordinates and the problem chain, then expand individual modules only when needed.

### Repository structure

```text
read-methods-my-way/
├── SKILL.md
├── README.md
├── agents/
├── references/
├── scripts/
└── assets/
```

### Limitations

- Best suited to method-centered research papers where causal design and data flow matter;
- the current adversarial-attack adapter covers knowledge settings, feedback types, perturbation forms, constraints, and downstream tasks;
- complex PDF equations and multi-column layouts may still require rendered-page inspection;
- habits inferred from a small number of examples should retain limited confidence until confirmed by more feedback;
- the Skill supports understanding and evidence tracing, but does not replace checking the original paper or automatically judge paper quality.
