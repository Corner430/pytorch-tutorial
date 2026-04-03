---
name: darwin-design
description: Use after darwin-clarify to create a technical design document. Can run in parallel with darwin-spec. Requires clarify.md to exist in the active feature directory under .darwin/. (project)
---

# Darwin — Stage 3: Design（技术设计）

为当前需求设计技术方案，产出一份可执行的技术设计文档。

**宣告**：开始时说 "我正在使用 darwin-design skill 执行技术设计阶段。"

## Artifact 依赖

```
requires: [clarify.md]
generates: design.md
```

### 定位 Feature 目录

在开始前，确定当前活动的 feature 目录：

1. 扫描 `.darwin/` 下所有匹配 `NNN-*` 模式的子目录（N 是数字，如 `001-pipeline-engine`）
2. 使用编号最大的目录作为当前 feature 目录（最近创建的 feature）
3. 如果用户在调用时指定了特定 feature（如 "针对 feature 002" 或给出了目录名），使用用户指定的
4. **向后兼容**：如果没有找到任何编号子目录，但 `.darwin/` 下直接存在所需文件，则使用 `.darwin/` 本身作为 feature 目录

确定后，以下所有路径中的 `{feature_dir}` 即指该目录（如 `.darwin/003-api-route-layer`）。

**前置检查**：读取 `{feature_dir}/clarify.md`。如果不存在，停止并告知用户先调用 `darwin-clarify`。

**可选输入**：如果 `{feature_dir}/spec.md` 已存在（darwin-spec 先完成），读取它作为额外参考。但不要等它——Design 和 Spec 可以并行。

## 工作流程

### Step 1：深度分析仓库

这一步**不可跳过**。你必须真正理解现有代码：

1. 读入口文件（main.py、app.py、index.ts 等）
2. 读现有模型/数据层
3. 读现有路由/API 层
4. 读配置文件
5. 读 2-3 个核心业务文件

**目标**：回答这些问题：
- 项目用什么架构模式？（MVC/分层/DDD/...）
- 数据模型怎么组织的？
- API 风格是什么？（REST/GraphQL/RPC）
- 测试怎么写的？
- 有什么现有的约定和风格？

### Step 2：设计方案

**必须提出至少 2 个方案**并对比。即使你认为答案很明显，也要列出备选方案并解释为什么不选。

### Step 3：详细设计

对选定方案展开：
1. 数据模型（实体、字段、关系、约束）
2. 接口设计（API 签名、请求/响应格式、错误码）
3. 文件变更清单（精确到文件路径，标明新建/修改）
4. 关键决策记录（每个重要技术选择一个 DR）

### Step 4：写入 design.md

## 产出格式

写入 `{feature_dir}/design.md`：

```markdown
# 技术设计文档

## 设计概述
{一段话概括技术方案的核心思路}

## 方案对比

| 方案 | 描述 | 优点 | 缺点 |
|------|------|------|------|
| A: {名称} | {概述} | {优点} | {缺点} |
| B: {名称} | {概述} | {优点} | {缺点} |

**选定方案**：A
**理由**：{具体原因，不是"更好"这种空话}

## 架构设计

### 模块关系

```text
{ASCII 图，展示模块间的依赖/调用关系}
```

### 数据模型

```text
Entity: {实体名}
  Fields:
    - id: int [PK, auto-increment]
    - name: str [NOT NULL, max=100]
    - created_at: datetime [auto]
  Relationships:
    - has_many: OtherEntity
  Constraints:
    - unique: (name, tenant_id)
```

### 接口设计

```text
POST /api/v1/{resource}
  Description: {做什么}
  Auth: {认证要求}
  Request Body:
    {
      "field": "type — 说明"
    }
  Response 200:
    {
      "field": "type — 说明"
    }
  Response 400:
    {
      "code": "VALIDATION_ERROR",
      "message": "string"
    }
```

### 文件变更清单

| 操作 | 文件路径 | 职责说明 |
|------|---------|---------|
| 新建 | src/services/pipeline.py | 管线引擎核心逻辑 |
| 新建 | src/models/job.py | Job 数据模型 |
| 修改 | src/main.py:15-20 | 注册新路由 |
| 新建 | tests/test_pipeline.py | 管线引擎测试 |

## 决策记录

### DR-1: {决策标题}
- **上下文**：{面临什么问题/选择}
- **决策**：{选择了什么}
- **理由**：{具体原因}
- **备选方案**：{考虑过但放弃的}
- **后果**：{这个决策带来什么影响}

### DR-2: ...

## 遵循的现有模式
- {列出设计中遵循的仓库现有模式}
- 例：遵循现有的 Repository 模式访问数据库
- 例：遵循现有的 /api/v1/ 路由命名约定

## 风险与对策

| 风险 | 可能性 | 影响 | 对策 |
|------|--------|------|------|
| {风险} | 高/中/低 | {影响} | {对策} |
```

## Gate 条件

1. ✅ `{feature_dir}/design.md` 文件已写入
2. ✅ 包含 `## 方案对比` 且至少 2 行数据（2 个方案）
3. ✅ 包含 `## 决策记录` 且至少 1 个 DR-*
4. ✅ 包含 `### 文件变更清单` 且至少 1 行数据
5. ✅ 包含 `### 数据模型` 或 `### 接口设计`（至少一个）
6. ✅ 不存在 `[TODO]` 或 `[待定]` 标记
7. ✅ 包含 `## 遵循的现有模式`（证明你读了仓库）

## 禁止行为

- ❌ **不写实现代码**。接口签名和数据模型定义不是实现。不要写函数体。
- ❌ **不只给一个方案**。"方案很明显"不是理由。至少 2 个方案 + 对比。
- ❌ **不跳过读仓库**。你必须了解现有架构才能做出与之兼容的设计。
- ❌ **不省略决策记录**。每个重要技术选择都要记录为 DR-*，含上下文和理由。
- ❌ **不修改任何文件**（除了 `{feature_dir}/design.md`）。
- ❌ **不修改 clarify.md**。

## 反合理化

| 你想做的 | 为什么不行 |
|---------|-----------|
| "只有一个合理方案" | 不可能。至少有"自己写 vs 用现有库"、"同步 vs 异步"等维度。列出来。 |
| "仓库代码太烂，从零设计" | 不行。你必须在现有架构内工作，除非有充分理由重构（记录为 DR）。 |
| "写个示例实现更清楚" | 不行。定义接口签名足够。实现是 darwin-implement 阶段的事。 |
| "决策太小不值得记录" | 如果它影响文件结构、数据模型、或 API 设计，就值得记录。 |
| "文件变更清单太细了" | Tasks 阶段需要精确的文件路径。变更清单是它的输入。 |

## 完成后

```
✅ Design 阶段完成
📄 产出：{feature_dir}/design.md
📊 方案: 2 | 决策: 3 | 变更文件: 8（新建: 5, 修改: 3）
➡️ 下一步：确认 darwin-spec 也已完成，然后调用 darwin-tasks
```
