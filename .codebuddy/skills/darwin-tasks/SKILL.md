---
name: darwin-tasks
description: Use after both darwin-spec and darwin-design are complete. Decomposes spec and design into an ordered, TDD-embedded task list. Requires spec.md and design.md in the active feature directory under .darwin/. (project)
---

# Darwin — Stage 4: Tasks（任务拆分）

将 spec.md 和 design.md 拆分为可直接执行的、有序的、内嵌 TDD 步骤的任务列表。

**宣告**：开始时说 "我正在使用 darwin-tasks skill 执行任务拆分阶段。"

## Artifact 依赖

```
requires: [spec.md, design.md]
generates: tasks.md
```

### 定位 Feature 目录

在开始前，确定当前活动的 feature 目录：

1. 扫描 `.darwin/` 下所有匹配 `NNN-*` 模式的子目录（N 是数字，如 `001-pipeline-engine`）
2. 使用编号最大的目录作为当前 feature 目录（最近创建的 feature）
3. 如果用户在调用时指定了特定 feature（如 "针对 feature 002" 或给出了目录名），使用用户指定的
4. **向后兼容**：如果没有找到任何编号子目录，但 `.darwin/` 下直接存在所需文件，则使用 `.darwin/` 本身作为 feature 目录

确定后，以下所有路径中的 `{feature_dir}` 即指该目录（如 `.darwin/003-api-route-layer`）。

**前置检查**：
1. 读取 `{feature_dir}/spec.md`。不存在 → 停止，告知用户先调用 `darwin-spec`。
2. 读取 `{feature_dir}/design.md`。不存在 → 停止，告知用户先调用 `darwin-design`。

## 工作流程

### Step 1：提取材料

从 spec.md 提取：
- 所有 Scenario（每个 Scenario 将成为至少一个 Task 的验证标准）
- 覆盖矩阵（确保所有 FR/AC 都有 Task 覆盖）

从 design.md 提取：
- 文件变更清单（每个文件变更对应 1-N 个 Task）
- 数据模型（实体定义 → 模型层 Task）
- 接口设计（API 定义 → 路由层 Task）
- 决策记录（约束条件纳入 Task 描述）

### Step 1.5：前后端联动判定

分析 spec.md 和 design.md，判断本次开发是否涉及前后端联动。

**判定条件**（满足任一即为联动）：
- design.md 中同时涉及后端（API / Service / 数据库）和前端（页面 / 组件 / 样式）的变更
- spec.md 中存在描述用户浏览器交互行为的 Scenario（页面访问、表单操作、导航跳转、实时数据展示等）
- 存在前后端数据流关联（前端调用后端 API、WebSocket 通信等）

**判定结果**：
- ✅ 前后端联动 → Step 2 中增加 E2E 测试 Phase，Step 3 中规划 E2E Task
- ❌ 纯后端 / 纯前端 → 无需 E2E，流程不变

将判定结果记录，后续步骤根据此结果决定是否规划 E2E 测试 Task。

### Step 2：确定 Phase

```
Phase 1: 基础设施 — 项目脚手架、配置、依赖
Phase 2: 数据层 — 模型、数据库迁移、Repository
Phase 3: 业务层 — Service、核心逻辑
Phase 4: 接口层 — API 路由、输入验证
Phase 5: 集成与收尾 — 端到端集成、文档
```

Phase 可以根据项目调整，但**必须从底层到上层**（数据 → 业务 → 接口）。

**E2E 测试 Phase（前后端联动时）**：如果 Step 1.5 判定为前后端联动，Phase 5（集成与收尾）**必须**包含 E2E 测试 Task：
- E2E 环境搭建 Task（安装 Playwright + 浏览器 + 编写 `playwright.config.ts`）— 如果项目尚无 E2E 基础设施
- E2E 测试编写 Task（每个涉及前后端交互的 Scenario 至少对应 1 个 E2E 测试用例），遵循 TDD 流程

### Step 3：拆分 Task

**粒度标准**：
- 每个 Task 修改 1-3 个文件
- 每个 Task 可以独立测试
- 每个 Task 的实现步骤 ≤ 6 步

**TDD 嵌入**：每个非脚手架 Task 必须包含：
1. 写失败测试（RED）
2. 确认测试失败
3. 写最小实现（GREEN）
4. 确认测试通过
5. 重构（REFACTOR）
6. 提交（COMMIT）

### Step 4：标注依赖和并行

- 没有共享文件 + 没有数据依赖 → 标记 `[P]`（可并行）
- 否则 → 串行，标注 `前置依赖: Task N`

## 产出格式

写入 `{feature_dir}/tasks.md`：

```markdown
# 任务列表

> 基于 spec.md 和 design.md 生成。使用 darwin-implement 执行。

## 概览

| 统计 | 值 |
|------|-----|
| 总 Task 数 | N |
| 可并行 Task | M |
| Phase 数 | K |
| E2E Task 数 | E（前后端联动时 ≥ 1，否则 0） |

---

## Phase 1: 基础设施

### Task 1: {创建项目脚手架}
- **文件**: 新建 `src/__init__.py`, `src/config.py`, `tests/__init__.py`
- **关联**: 无（基础设施）
- **前置依赖**: 无
- **步骤**:
  - [ ] 1. 创建目录结构和初始文件
  - [ ] 2. 配置测试框架（pytest.ini / jest.config 等）
  - [ ] 3. 运行空测试确认框架正常
    ```bash
    pytest -v
    # 期望：0 tests collected，exit code 0 或 5
    ```
  - [ ] 4. 提交
    ```bash
    git add . && git commit -m "chore: init project scaffold"
    ```

---

## Phase 2: 数据层

### Task 2: {实现 User 模型}
- **文件**:
  - 新建: `src/models/user.py`
  - 新建: `tests/models/test_user.py`
- **关联 Scenario**: "用户邮箱登录成功"（spec.md）
- **关联 DR**: DR-1（design.md）
- **前置依赖**: Task 1
- **步骤**:
  - [ ] 1. **RED** — 写失败测试
    ```python
    # tests/models/test_user.py
    def test_user_creation():
        user = User(email="test@example.com", name="Test")
        assert user.email == "test@example.com"
        assert user.name == "Test"
    ```
  - [ ] 2. **Verify RED** — 运行测试确认失败
    ```bash
    pytest tests/models/test_user.py -v
    # 期望：FAIL - ImportError: cannot import name 'User'
    ```
  - [ ] 3. **GREEN** — 写最小实现
    ```python
    # src/models/user.py
    class User:
        def __init__(self, email: str, name: str):
            self.email = email
            self.name = name
    ```
  - [ ] 4. **Verify GREEN** — 运行测试确认通过
    ```bash
    pytest tests/models/test_user.py -v
    # 期望：PASS
    ```
  - [ ] 5. **REFACTOR** — 审查代码，添加类型注解/docstring
  - [ ] 6. **COMMIT**
    ```bash
    git add . && git commit -m "feat: add User model"
    ```

### Task 3: {实现 Session 模型} [P]
（[P] = 可与 Task 2 并行，无共享文件）
...

---

## Phase 3: 业务层
...

## Phase 4: 接口层
...

## Phase 5: 集成与收尾
...

### Task N: {搭建 E2E 测试环境 + 编写用户登录 E2E 测试}（前后端联动时）
- **文件**:
  - 新建: `e2e/playwright.config.ts`
  - 新建: `e2e/tests/login.spec.ts`
- **关联 Scenario**: "用户邮箱登录成功"、"用户登录密码错误"（spec.md）
- **前置依赖**: Task M（前后端功能实现完成）
- **步骤**:
  - [ ] 1. 安装 Playwright 依赖
    ```bash
    npm install -D @playwright/test
    npx playwright install --with-deps chromium
    ```
  - [ ] 2. 创建 `playwright.config.ts`（headless，baseURL 指向项目前端地址，配置 `webServer` 自动启动服务）
  - [ ] 3. **RED** — 编写 E2E 测试
    ```typescript
    // e2e/tests/login.spec.ts
    import { test, expect } from '@playwright/test';
    test('用户邮箱登录成功', async ({ page }) => {
      await page.goto('/login');
      await page.fill('[name="email"]', 'user@example.com');
      await page.fill('[name="password"]', 'correct-password');
      await page.click('button[type="submit"]');
      await expect(page).toHaveURL('/dashboard');
    });
    ```
  - [ ] 4. **Verify RED** — 运行 `npx playwright test` 确认测试失败
  - [ ] 5. **GREEN** — 确保前后端代码联通，测试通过
  - [ ] 6. **COMMIT**

---

## 依赖图

```text
Phase 1: Task1
              ↓
Phase 2: Task2 ──→ Task4
         Task3 [P]──→ Task5 [P]
              ↓
Phase 3: Task6 ──→ Task7
              ↓
Phase 4: Task8
              ↓
Phase 5: Task9
              ↓
         TaskN [E2E]（前后端联动时）
```

## Scenario 覆盖

| Scenario (spec.md) | 覆盖 Task | 覆盖类型 | 状态 |
|--------------------|----------|---------|------|
| 用户邮箱登录成功 | Task 2, 6, 8, N | 单元测试 + E2E | ✅ |
| 用户登录密码错误 | Task 6, 8, N | 单元测试 + E2E | ✅ |
| 数据校验拒绝空字段 | Task 5 | 单元测试 | ✅ |

> **覆盖类型说明**：涉及前后端交互的 Scenario 需要同时有单元测试和 E2E 覆盖；纯后端/纯前端 Scenario 仅需单元测试覆盖。
```

## Gate 条件

1. ✅ `{feature_dir}/tasks.md` 文件已写入
2. ✅ 至少 1 个 `### Task`
3. ✅ 每个非脚手架 Task 包含 RED/GREEN 步骤（搜索 `**RED**` 和 `**GREEN**`）
4. ✅ 每个 Task 包含 `- [ ]` 格式的步骤
5. ✅ 每个 Task 有 `文件` 字段且含具体路径
6. ✅ 包含 `## Scenario 覆盖` 段
7. ✅ spec.md 中每个 Scenario 在覆盖表中至少出现 1 次

## 禁止行为

- ❌ **不写完整实现代码**。Task 里的代码是骨架/示例，指导方向，不是可运行的完整实现。
- ❌ **不省略 TDD 步骤**。"太简单不需要测试" → 不行。配置文件也需要验证测试。
- ❌ **不创建巨型 Task**。"Task 1: 实现整个用户模块" → 不行。拆到 1-3 个文件。
- ❌ **不创建碎片 Task**。"Task 1: 创建空文件" → 不行。合并到有意义的单元。
- ❌ **不省略 Scenario 覆盖表**。必须证明 spec 中每个 Scenario 都有 Task 覆盖。
- ❌ **不修改 spec.md 或 design.md**。

## 反合理化

| 你想做的 | 为什么不行 |
|---------|-----------|
| "功能紧耦合，拆不开" | 找到最小可独立测试的边界。模型可以独立于 Service 测试，Service 可以 mock 模型。 |
| "脚手架不需要 TDD" | 脚手架 Task 可以不 TDD，但需要验证步骤（运行空测试、启动检查）。标为例外。 |
| "代码示例太多了" | 测试骨架是 Implementer 的导航。没有它，Implementer 会猜——猜就会偏。 |
| "全串行更安全" | 分析清楚哪些 Task 真的可以并行。不合理的串行浪费执行时间。 |
| "Scenario 覆盖太麻烦" | 覆盖表是你证明 Tasks 完整性的唯一方式。 |

## 完成后

```
✅ Tasks 阶段完成
📄 产出：{feature_dir}/tasks.md
📊 Phase: 5 | Task: 15 | 可并行: 6
📊 Scenario 覆盖率: 100%
➡️ 下一步：调用 darwin-implement 按 Task 逐个实现
```
