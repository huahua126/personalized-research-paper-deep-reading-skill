---
name: personalized-research-paper-deep-reading-skill
description: Read and explain research papers from their original text by following a predefined personalized reasoning workflow. Use when Codex needs to establish task coordinates, explain an abstract without importing later details, reconstruct an Introduction problem chain, trace method modules and handoffs, explain formulas with optional verified examples, mark what the paper does not state, create a sample-centered flow, or recommend verified related papers. Includes an evidence-grounded adversarial-attack adapter while keeping the core workflow reusable across method-centered papers.
---

# personalized-research-paper-deep-reading-skill

Execute the personalized reading workflow already defined in this Skill and `references/reading-profile.json`. Explain the current paper from its original text. Optimize for understanding why the problem exists, how the authors respond, how the method runs, and how module outputs complete the task.

Treat the reading profile as fixed configuration. Do not infer reading preferences from the current paper, compare the paper with user notes, create profile candidates, or update the profile from feedback during execution. Workflow changes are made outside the Skill by manually editing its files after reviewing real outputs.

Never complete a logical chain with domain knowledge alone.

- State content as fact only when the original paper explicitly supports it.
- For an understanding derived from context, use limiting language such as “结合前后文可以理解为……”. Do not present it as an author claim.
- When the paper does not explain a reason, step, variable, or handoff, say “论文未说明” or “根据当前原文无法确定”.
- Add page, section, equation, figure, algorithm, or appendix locators when they can be verified. Never invent a locator.
- Label every constructed example: “用于辅助理解的示例，并非论文中的真实实验数据。”
- Use verified external sources only when the user explicitly requests literature search.

## Supported usage

1. **Read a paper**: Extract and map the current paper, load the fixed workflow in `references/reading-profile.json`, and follow the staged process below.
2. **Deepen one part**: Reuse the current paper evidence and expand only the requested module, formula, flow, or handoff.

Load `references/domain-adversarial-attacks.md` only for adversarial attack or robustness papers. Load `references/formula-and-example.md` when important formulas appear. Load `references/search-and-recommendation.md` only when the user explicitly requests related papers.

## Core reading stages in `paper-model.json`

For a complete paper reading, always retain `paper`, `task_coordinates`, `abstract_preview`, `intro_chain`, `method_graph`, `formulas`, `sample_flow`, `uncertainties`, and `stage_status`. A core stage must not be omitted merely because no content was extracted.

Use `stage_status` to distinguish why a stage has no confirmed content:

- `not_stated`: after re-checking the relevant original text, the paper does not explicitly state the content;
- `unresolved`: the current extraction or model cannot confirm the content; this does not mean that the paper does not state it;
- `not_applicable`: the stage does not apply to the current paper.

Use `completed` only when the corresponding stage contains actual analysis grounded in the paper. A non-completed status must include a concrete `note`; record `checked_locations` for `not_stated` and `unresolved` whenever possible. 没找到不等于论文没写。不得为了形成完整叙述而使用领域常识补充文章没有说明的机制。

## Core workflow

### 1. Extract and map the original paper

Run when local extraction is useful:

```bash
python scripts/extract_document.py PAPER --output WORK/paper
```

Read the paper body, equations, algorithms, figures, captions, and relevant appendices. Render pages when layout affects meaning. Use experiments only to recover method variables, inputs, constraints, loop counts, or implementation details.

Build an evidence map before writing explanations. Record page plus section, equation, figure, algorithm, table, appendix, or paragraph anchor whenever available.

### 2. Establish task coordinates

Identify the concrete problem, object, input, output, operating conditions, constraints, and intended result. Attach original-paper locations when available. Use `not_stated` only after re-checking confirms that the paper does not state a coordinate; use `unresolved` when the current extraction or model cannot confirm it. Never infer it from domain knowledge.

For adversarial attacks, additionally identify access level, returned model information, modality, victim model, downstream task, attack goal, attack form, constraints, feedback, update object, stopping condition, and final adversarial result.

### 3. Explain the abstract within its boundary

Explain only what the abstract states:

1. the problem;
2. the stated difficulty;
3. the method outline;
4. the intended goal;
5. one plain-language summary.

Do not import technical details from later sections into the abstract explanation.

### 4. Reconstruct the Introduction reasoning chain

Attempt this order without forcing completeness:

```text
现有方法 → 具体不足 → 产生原因 → 具体后果
→ 作者思路 → 解决方向 → 方法设计 → 为什么可能有效
```

Do not invent transitions for missing nodes. Mark a node `not_stated` only after the relevant original text has been re-checked; mark it `unresolved` when the current system cannot confirm whether the paper explains it. When a causal connection is only an interpretation of multiple passages, keep the wording cautious and list the supporting locations when possible.

### 5. Reconstruct the overall method

Read `references/method-reasoning.md`. Derive the actual execution order from text, figures, equations, algorithms, and appendices. Represent modules and their data-flow edges; do not copy the Contributions list as the method structure.

For each module, begin with `id`, `name`, and a main description. Then explain only the following fields that are applicable and supported by the paper:

1. position in the overall method;
2. reason it is needed;
3. input and origin;
4. internal operations in real order;
5. output;
6. next module and how it uses the output;
7. role in the overall task;
8. formal explanation;
9. plain-language explanation;
10. optional concrete example;
11. original-paper evidence;
12. missing or uncertain information.

Do not force every module into a complete input–process–output template. A loss function, constraint, training mechanism, or decision rule may not have a separate input, output, or downstream module. Optional fields may use `explicit`, `not_stated`, or `not_applicable`; omit the status when it adds no value. If a field is `explicit`, provide its content.

### 6. Explain formulas without forcing examples

Locate each important formula inside the method. Explain its input, variable origins, computation, output, downstream use, and stated design reason. Never assign a conventional meaning to an undefined variable.

Construct a numeric example only when definitions, legal ranges, operations, and input-output relations are sufficient and no real model prediction must be fabricated. Label every constructed example exactly:

> 用于辅助理解的示例，并非论文中的真实实验数据。

If evidence is insufficient, say why no example is constructed. When examples include deterministic arithmetic, record `checks` and run `scripts/validate_numeric_examples.py`.

### 7. Trace one concrete sample and draw the flow

Use one simple sample to replay only confirmed method steps. Show inputs, intermediate states, data passed between modules, decisions, loops, stopping conditions, final output, and task completion. If re-checking confirms that a connection is absent, mark it as “论文未明确说明此处的传递细节”. If the current system cannot confirm the connection, mark it `unresolved` and request a page re-check.

Do not add bridging steps merely to make the flow look complete.

### 8. Produce progressive outputs

Default to staged delivery:

1. task coordinates;
2. abstract preview;
3. Introduction reasoning chain;
4. overall method map;
5. module-by-module explanation;
6. important formulas and optional examples;
7. sample-centered flow;
8. verified related reading only when requested.

In the final answer, show every `not_stated`, `unresolved`, and `not_applicable` stage instead of silently hiding it. For every `unresolved` stage, explicitly tell the user: “当前系统未能确认，这不代表论文一定没有说明，需要重新核对相关页面。”

Use `references/output-schema.md` for structured output. Generate a portable HTML reader when useful:

```bash
python scripts/render_method_reader.py paper-model.json --output method-reader.html
```

Allow follow-ups such as “再通俗一点”, “解释与上一模块的关系”, “给数值例子”, or “画数据流” without regenerating unrelated sections.

## Quality gates

Before delivery:

- run `scripts/validate_analysis.py` when producing `paper-model.json`; treat warnings as prompts to re-check the paper, not as demands to fill a template;
- verify every supplied locator against the paper;
- ensure every contextual interpretation uses cautious wording and supporting locations when possible;
- ensure missing information is acknowledged rather than silently inferred;
- ensure all core reading stages and their `stage_status` entries are retained;
- ensure `not_stated`, `unresolved`, and `not_applicable` stages are visible to the user;
- ensure plain-language explanations add no technical steps;
- ensure constructed examples carry the exact disclaimer;
- ensure method graphs and sample flows add no unsupported handoffs;
- keep formula examples optional and validate arithmetic when present;
- keep experiments subordinate to method understanding;
- verify external paper metadata and links from real sources;
- confirm the adversarial-attack adapter has not added mechanisms absent from the current paper.
