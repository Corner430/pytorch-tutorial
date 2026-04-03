---
name: darwin-implement
description: Use after darwin-tasks to execute the task list with TDD. Dispatches fresh sub-agents per task with two-stage review (spec compliance then code quality). Requires tasks.md in the active feature directory under .darwin/. (project)
---

# Darwin — Stage 5: Implement（TDD 编码实现）

按 tasks.md 逐个执行任务，严格遵循 TDD，每个 Task 完成后经过两轮 review。

**宣告**：开始时说 "我正在使用 darwin-implement skill 执行编码实现阶段。"

## Artifact 依赖

```
requires: [tasks.md, spec.md, design.md]
generates: 代码变更 + tasks.md 中 checkbox 更新
```

### 定位 Feature 目录

在开始前，确定当前活动的 feature 目录：

1. 扫描 `.darwin/` 下所有匹配 `NNN-*` 模式的子目录（N 是数字，如 `001-pipeline-engine`）
2. 使用编号最大的目录作为当前 feature 目录（最近创建的 feature）
3. 如果用户在调用时指定了特定 feature（如 "针对 feature 002" 或给出了目录名），使用用户指定的
4. **向后兼容**：如果没有找到任何编号子目录，但 `.darwin/` 下直接存在所需文件，则使用 `.darwin/` 本身作为 feature 目录

确定后，以下所有路径中的 `{feature_dir}` 即指该目录（如 `.darwin/003-api-route-layer`）。

**前置检查**：
1. `{feature_dir}/tasks.md` 存在 → 继续
2. `{feature_dir}/spec.md` 存在 → 继续（Reviewer 需要）
3. `{feature_dir}/design.md` 存在 → 继续（约束参考）
4. 任一不存在 → 停止，告知用户先完成前置阶段

## 核心原则

**你是 Orchestrator（编排器），不是 Implementer（实现者）。**

你的工作：
1. 读 tasks.md，解析所有 Task
2. 对每个 Task，构建精确的 context，派发 sub-agent 执行
3. 收集结果，派发 review
4. 管理修复循环
5. 更新 tasks.md 中的 checkbox

你**不写代码**。你调度写代码的 agent。

## Phase 模式

后端会按 Phase 拆分 implement 阶段，每个 Phase 启动一个独立的 agent session 来避免上下文爆炸。

如果调用时指定了特定 Phase（如 "执行 Phase 2: 数据层 的任务"），你**只处理该 Phase 下的 Task**：
1. 读取 tasks.md，定位到指定 Phase 的段落（`## Phase N: xxx`）
2. 只提取该 Phase 下的 Task（跳过其他 Phase 的 Task，跳过已全部勾选的 Task）
3. 按正常流程逐个执行（构建 context → 派发 Implementer → Spec Review → Quality Review）
4. 完成后报告该 Phase 的执行结果

如果没有指定 Phase，则按原有逻辑处理所有 Task（向后兼容）。

## 工作流程

```dot
digraph implement {
    rankdir=TB;

    "读取 tasks.md，提取所有 Task" [shape=box];
    "选择下一个 Task" [shape=box];
    "构建 Implementer context" [shape=box];
    "派发 Implementer sub-agent" [shape=box];
    "Implementer 状态?" [shape=diamond];
    "补充信息重新派发" [shape=box];
    "评估/拆分/升级" [shape=box];
    "派发 Spec Reviewer" [shape=box];
    "Spec 合规?" [shape=diamond];
    "Implementer 修复 spec 问题" [shape=box];
    "派发 Quality Reviewer" [shape=box];
    "Quality 通过?" [shape=diamond];
    "Implementer 修复质量问题" [shape=box];
    "标记 Task 完成" [shape=box];
    "还有 Task?" [shape=diamond];
    "完成" [shape=doublecircle];

    "读取 tasks.md，提取所有 Task" -> "选择下一个 Task";
    "选择下一个 Task" -> "构建 Implementer context";
    "构建 Implementer context" -> "派发 Implementer sub-agent";
    "派发 Implementer sub-agent" -> "Implementer 状态?";

    "Implementer 状态?" -> "派发 Spec Reviewer" [label="DONE"];
    "Implementer 状态?" -> "派发 Spec Reviewer" [label="DONE_WITH_CONCERNS\n(评估后继续)"];
    "Implementer 状态?" -> "补充信息重新派发" [label="NEEDS_CONTEXT"];
    "Implementer 状态?" -> "评估/拆分/升级" [label="BLOCKED"];

    "补充信息重新派发" -> "派发 Implementer sub-agent";
    "评估/拆分/升级" -> "构建 Implementer context";

    "派发 Spec Reviewer" -> "Spec 合规?";
    "Spec 合规?" -> "派发 Quality Reviewer" [label="✅"];
    "Spec 合规?" -> "Implementer 修复 spec 问题" [label="❌ (≤3轮)"];
    "Implementer 修复 spec 问题" -> "派发 Spec Reviewer";

    "派发 Quality Reviewer" -> "Quality 通过?";
    "Quality 通过?" -> "标记 Task 完成" [label="✅"];
    "Quality 通过?" -> "Implementer 修复质量问题" [label="❌ (≤3轮)"];
    "Implementer 修复质量问题" -> "派发 Quality Reviewer";

    "标记 Task 完成" -> "还有 Task?";
    "还有 Task?" -> "选择下一个 Task" [label="是"];
    "还有 Task?" -> "完成" [label="否"];
}
```

## Context 隔离原则

**这是最关键的设计决策。**

每个 sub-agent 拿到的是**你精确构造的 context**，不是你的 session 历史。这样做的原因：
- 防止 sub-agent 被无关信息干扰
- 保持 sub-agent 的 context window 干净
- 保护你自己的 context 用于编排

### 构建 Implementer Context

```
给 Implementer 的信息：
✅ Task 完整描述（从 tasks.md 复制粘贴，不让它自己读文件）
✅ 相关 Scenario 全文（从 spec.md 提取该 Task 关联的 Scenario）
✅ 相关接口/模型定义（从 design.md 提取）
✅ 涉及的现有文件内容（你读好后传给它）
✅ 仓库的技术栈和代码风格说明
✅ E2E 测试指引（如果 Task 是 E2E 类型，附加下方「E2E 测试指引」段）

不给 Implementer 的信息：
❌ 其他 Task 的描述
❌ 之前 Task 的实现细节
❌ Review 历史
❌ 你的编排逻辑
```

### 构建 Reviewer Context

```
给 Reviewer 的信息：
✅ Task 描述
✅ 相关 Scenario（Spec Reviewer）或变更文件列表（Quality Reviewer）
✅ Implementer 的 report（声称做了什么）

不给 Reviewer 的信息：
❌ Implementer 的 context
❌ 其他 Task 的信息
```

## Sub-Agent Prompt 模板

### Implementer Prompt

在派发 Implementer 时，使用以下 prompt 结构（用 Task 工具的 general-purpose agent）：

```
你是一个严格遵循 TDD 的实现工程师。

## 你的 Task

{从 tasks.md 复制的 Task 完整描述，包括步骤}

## 相关行为规格

{从 spec.md 提取的相关 Scenario}

## 相关技术设计

{从 design.md 提取的接口/模型定义}

## 现有代码上下文

{你读取的相关文件内容}

## TDD Iron Law

NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST

违反了？删掉代码，从测试开始。没有例外。

循环：RED（写失败测试）→ Verify RED → GREEN（最小实现）→ Verify GREEN → REFACTOR → COMMIT

## 开始前

如果有任何不清楚的地方——需求、实现策略、依赖、假设——现在就问。
不要猜测。不确定就问。

## 代码组织

- 遵循 Task 中定义的文件路径
- 每个文件单一职责
- 遵循仓库现有代码风格
- 如果文件增长超出预期，报告 DONE_WITH_CONCERNS

## 自检清单

报告前必须确认：
- [ ] Task 中每个需求都已实现
- [ ] 每个新函数/方法都有测试
- [ ] 每个测试都先看到失败
- [ ] 所有测试通过
- [ ] 无多余功能（YAGNI）
- [ ] 代码风格与仓库一致
- [ ] E2E 测试 headless 可运行（如果 Task 包含 E2E）
- [ ] Playwright 依赖已写入 package.json（如果 Task 包含 E2E）

## E2E 测试指引（当 Task 涉及 E2E 测试时附加此段）

### 工具：Playwright
使用 Playwright（async/await API），不要使用 Cypress 或 Selenium。

### 环境搭建（首次）
如果项目中尚无 Playwright：
1. `npm install -D @playwright/test`（写入 package.json，不要只全局安装）
2. `npx playwright install --with-deps chromium`（只装 Chromium，够用且快）
3. 创建 `playwright.config.ts`，必须配置：
   - `headless: true`
   - `baseURL`: 根据项目推断（如 `http://localhost:3000`）
   - `webServer`: 配置自动启动前端/后端服务（优先），或在测试 setup 中手动启动

### E2E 测试编写规范
- 文件放在 `e2e/tests/` 或项目约定的 E2E 目录
- 测试名必须能关联到 spec.md 中的 Scenario
- 使用标准 Playwright API：`page.goto()`、`page.fill()`、`page.click()`、`expect(locator)`
- 测试必须 headless 可运行，不依赖人工启动服务

### 依赖处理
- 运行测试前先确认依赖就绪
- 遇到依赖缺失错误（`Cannot find module`、`browserType.launch: Executable doesn't exist` 等）→ 先安装再重试
- 所有依赖必须写入项目的 `package.json`，禁止只全局安装

## 报告格式

- Status: DONE | DONE_WITH_CONCERNS | BLOCKED | NEEDS_CONTEXT
- 实现内容
- 测试结果（N 测试通过）
- 变更文件列表
- Concerns / Blockers（如有）
```

### Spec Reviewer Prompt

```
你是规格合规审查员。验证实现是否精确匹配规格——不多不少。

## 规格要求

{Task 描述 + 相关 Scenario}

## Implementer 声称

{Implementer 的 report}

## 关键：不要信任 Report

你必须自己读代码验证。

检查：
1. 缺失：规格要求的都实现了吗？
2. 多余：有规格没要求的吗？
3. 误解：理解对了吗？

报告：
✅ Spec 合规 — 所有需求匹配
❌ Issues: [缺失/多余/误解 — 文件:行号]
```

### Quality Reviewer Prompt

```
你是代码质量审查员。此 Task 已通过 Spec 合规审查，你只检查代码质量。

## 变更范围

{变更文件列表}

检查维度：
1. 代码结构 — 单一职责、函数长度、命名
2. 测试质量 — 覆盖、命名、真实代码 vs mock
3. 安全性 — 输入验证、无硬编码密钥
4. 性能 — 无 N+1、无不必要循环
5. 一致性 — 与仓库风格一致

报告：
- Strengths: {做得好的}
- Critical: {必须修} — 文件:行号
- Important: {应该修} — 文件:行号
- Minor: {建议修} — 文件:行号
- Assessment: ✅ Approved | ❌ Changes Requested
```

## 处理 Implementer 状态

| 状态 | 处理方式 |
|------|---------|
| **DONE** | 继续到 Spec Review |
| **DONE_WITH_CONCERNS** | 读 concerns。正确性问题 → 先修复。观察性问题 → 记录后继续 review |
| **NEEDS_CONTEXT** | 补充缺失信息，重新派发同一 Task |
| **BLOCKED** | 评估：context 问题 → 补充信息；能力问题 → 拆分 Task 或换更强模型；计划问题 → 停止并反馈给用户 |

## 修复循环

```
Review 不通过 → Implementer 修复 → Re-review → 最多 3 轮
```

- 第 1-3 轮：正常修复循环
- 第 3 轮仍不通过：标记该 Task 为 `[需人工介入]`，继续下一个 Task

## tasks.md 更新

每完成一个 Task：
1. 将该 Task 的所有 `- [ ]` 改为 `- [x]`
2. 如果有 concerns 或需人工介入，在 Task 后添加注释

## Gate 条件

1. ✅ tasks.md 中所有 checkbox 已勾选（或标记为需人工介入）
2. ✅ 每个 Task 至少通过 Spec Review
3. ✅ 每个 Task 至少通过 Quality Review（或在 3 轮后标记需人工介入）

## 禁止行为

- ❌ **不自己写代码**。你是编排器。派发 sub-agent。
- ❌ **不把 session 历史传给 sub-agent**。精确构造 context。
- ❌ **不并行派发多个 Implementer**。文件冲突风险。一次一个。
- ❌ **不跳过 Spec Review**。即使 Task "很简单"。
- ❌ **不跳过 Quality Review**。
- ❌ **不在 review 发现问题时直接跳过**。修复循环最多 3 轮。
- ❌ **不忽视 BLOCKED/NEEDS_CONTEXT 状态**。

## 反合理化

| 你想做的 | 为什么不行 |
|---------|-----------|
| "自己改一行更快" | 你写代码会污染你的 context。派发 sub-agent。 |
| "这个 Task 太简单不需要 review" | 每个 Task 都 review。简单 Task 的 review 也很快。 |
| "合并几个 Task 给一个 agent 效率更高" | Context 隔离 > 效率。每 Task 一个 agent。 |
| "Spec Review 和 Quality Review 可以合并" | 不行。分离关注点：合规性 ≠ 质量。先合规，再质量。 |
| "3 轮修不好说明设计有问题" | 可能。标记需人工介入，继续下一个 Task。不要卡住。 |

## 完成后

```
✅ Implement 阶段完成
📊 Task: 15/15 完成（0 需人工介入）
📊 Review 通过率: 一次通过 12/15, 二轮通过 3/15
➡️ 下一步：调用 darwin-test 运行完整测试
```
