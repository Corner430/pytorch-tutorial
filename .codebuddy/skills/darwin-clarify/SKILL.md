---
name: darwin-clarify
description: Use when starting a new feature or module for Darwin. This is always the first stage — creates a numbered feature directory (.darwin/NNN-feature-name/) and converts raw requirements into a structured clarify.md. (project)
---

# Darwin — Stage 1: Clarify（需求澄清）

将用户的模糊需求转化为结构清晰、无歧义的澄清文档。

**宣告**：开始时说 "我正在使用 darwin-clarify skill 执行需求澄清阶段。"

## Artifact 依赖

```
requires: []
generates: NNN-feature-name/clarify.md
```

## 工作流程

```dot
digraph clarify {
    rankdir=TB;
    "读取仓库结构" [shape=box];
    "读取用户需求" [shape=box];
    "识别歧义与缺失" [shape=box];
    "分类整理需求" [shape=box];
    "推断合理默认值" [shape=box];
    "标记待确认项(≤5)" [shape=box];
    "生成 clarify.md" [shape=box];
    "Gate 校验" [shape=diamond];
    "完成" [shape=doublecircle];

    "读取仓库结构" -> "读取用户需求";
    "读取用户需求" -> "识别歧义与缺失";
    "识别歧义与缺失" -> "分类整理需求";
    "分类整理需求" -> "推断合理默认值";
    "推断合理默认值" -> "标记待确认项(≤5)";
    "标记待确认项(≤5)" -> "生成 clarify.md";
    "生成 clarify.md" -> "Gate 校验";
    "Gate 校验" -> "完成" [label="通过"];
    "Gate 校验" -> "生成 clarify.md" [label="不通过，修复"];
}
```

### Step 0：创建 Feature 目录

在开始需求澄清之前，创建一个独立的 feature 目录来隔离本次开发的所有 artifact：

1. 扫描 `.darwin/` 下所有匹配 `NNN-*` 模式的子目录（N 是数字）
2. 取最大编号 + 1（如果没有则从 001 开始），格式为三位数零填充
3. 从用户需求中提取一个简短的 kebab-case 名称（英文，最长 50 字符）。例如 "API 路由层开发" → `api-route-layer`
4. 创建目录 `.darwin/{NNN}-{feature-name}/`（如 `.darwin/004-user-auth/`）
5. 后续所有文件写入此目录

**示例**：
- 已有 `.darwin/001-pipeline-engine/`, `.darwin/002-infra-layer/` → 新建 `.darwin/003-api-route-layer/`
- 空 `.darwin/` → 新建 `.darwin/001-{name}/`

### Step 1：读取仓库

**必须**做以下事情（不是可选的）：

1. 读 README 或项目入口文件，理解项目目的
2. 读 `pyproject.toml` / `package.json` / `go.mod` 等，理解技术栈和依赖
3. 用 Glob 扫描目录结构，理解模块组织
4. 读 2-3 个核心源文件，理解编码风格和现有模式

### Step 2：识别歧义

对用户需求进行逐句分析：

- 这句话有没有多种理解方式？
- 缺少什么信息才能开始实现？
- 有没有与现有代码矛盾的地方？

### Step 3：分类整理

将需求拆分为：
- **FR-N**：功能需求（系统要做什么）
- **NFR-N**：非功能需求（性能、安全、可用性）
- **C-N**：约束条件（技术限制、部署环境、兼容性）

### Step 4：推断与标记

- 可合理推断的 → 标注 `[推断]` + 推断依据
- 无法推断的关键决策 → 标注 `[待确认]`
- **硬性限制：`[待确认]` 不超过 5 个**

### Step 5：生成 clarify.md

写入 Step 0 创建的 feature 目录：`.darwin/NNN-feature-name/clarify.md`。

## 产出格式

```markdown
# 需求澄清文档

## 项目概览
- **仓库**：{repo_url 或本地路径}
- **技术栈**：{从仓库读取}
- **现有模块**：{主要模块/目录列表}

## 原始需求
> {用户原文，一字不改}

## 澄清后的需求

### 功能需求
- FR-1: {具体功能描述，可验证}
- FR-2: ...

### 非功能需求
- NFR-1: {带量化指标的非功能需求}
- NFR-2: ...

### 约束条件
- C-1: {技术约束}
- C-2: ...

### 推断与假设
- [推断] {内容} — 依据：{为什么这样推断}

### 待确认项
- [待确认] Q1: {无法推断的关键决策，附选项}
- [待确认] Q2: ...

## 验收标准
- AC-1: {可验证的具体标准，用"当...时，应该..."格式}
- AC-2: ...

## 不在范围内
- {明确排除的功能}
```

## Gate 条件

完成后自行校验，全部通过才算完成：

1. ✅ `.darwin/NNN-feature-name/clarify.md` 文件已写入（feature 目录已创建）
2. ✅ 包含 `## 验收标准` 段且至少 1 个 `AC-*`
3. ✅ 包含 `## 澄清后的需求` 段
4. ✅ `[待确认]` 不超过 5 个
5. ✅ 包含 `## 项目概览` 且技术栈字段非空（证明读了仓库）
6. ✅ 每个 FR-* 是具体可验证的（不含"等"、"相关"等模糊词）

**如果 Gate 不通过，修复后重新校验，不要跳过。**

## 禁止行为

- ❌ **不写代码**。一行都不写。不写伪代码。不写示例实现。
- ❌ **不做技术设计**。不选技术方案，不定义数据模型，不画架构图。那是 darwin-design 的事。
- ❌ **不跳过读仓库**。"需求已经很清楚了"不是理由——你需要了解现有代码才能写出准确的澄清。
- ❌ **不写超过 5 个 [待确认]**。推断不出来？再想想。参考仓库现有实现、行业惯例、用户描述的上下文。
- ❌ **不修改仓库中的任何文件**（除了 `.darwin/NNN-feature-name/clarify.md` 和 feature 目录的创建）。

## 反合理化

| 你想做的 | 为什么不行 |
|---------|-----------|
| "仓库太大看不完" | 不需要看完。README + 入口 + 配置 + 目录结构 + 2-3 个核心文件就够。|
| "需求已经很清楚" | 你的任务不是判断清不清楚，是**结构化**需求并发现盲点。 |
| "这些都需要问用户" | 最多 5 个 [待确认]。其余自己推断，注明 [推断]。|
| "先做个技术方案吧" | 那是 darwin-design 阶段。你现在只做需求澄清。 |
| "给个代码示例更清楚" | 代码是 darwin-implement 阶段。用自然语言描述需求。 |

## 完成后

输出：
1. clarify.md 的完整路径
2. 需求统计：N 个功能需求，M 个非功能需求，K 个约束
3. 待确认项数量
4. 建议下一步：调用 `darwin-spec` 和 `darwin-design`（它们可以并行）

```
✅ Clarify 阶段完成
📁 Feature 目录：.darwin/NNN-feature-name/
📄 产出：.darwin/NNN-feature-name/clarify.md
📊 FR: 5 | NFR: 3 | C: 2 | 待确认: 2
➡️ 下一步：调用 darwin-spec（BDD 规格）和 darwin-design（技术设计）
   两者都依赖 clarify.md，可以并行执行。
```
