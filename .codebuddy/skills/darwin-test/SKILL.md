---
name: darwin-test
description: Use after darwin-implement to run all tests and generate a test report with scenario coverage verification. Requires completed implementation. (project)
---

# Darwin — Stage 6: Test（测试验证）

运行所有测试，验证 Scenario 覆盖，生成测试报告。

**宣告**：开始时说 "我正在使用 darwin-test skill 执行测试验证阶段。"

## Artifact 依赖

```
requires: [实现代码, spec.md]
generates: test-report.md
```

### 定位 Feature 目录

在开始前，确定当前活动的 feature 目录：

1. 扫描 `.darwin/` 下所有匹配 `NNN-*` 模式的子目录（N 是数字，如 `001-pipeline-engine`）
2. 使用编号最大的目录作为当前 feature 目录（最近创建的 feature）
3. 如果用户在调用时指定了特定 feature（如 "针对 feature 002" 或给出了目录名），使用用户指定的
4. **向后兼容**：如果没有找到任何编号子目录，但 `.darwin/` 下直接存在所需文件，则使用 `.darwin/` 本身作为 feature 目录

确定后，以下所有路径中的 `{feature_dir}` 即指该目录（如 `.darwin/003-api-route-layer`）。

**前置检查**：
1. `{feature_dir}/tasks.md` 中所有 Task 已完成（checkbox 已勾选）
2. `{feature_dir}/spec.md` 存在（用于覆盖验证）

## 工作流程

### Step 1：发现测试

用 Glob 找到所有测试文件：
```
**/test_*.py
**/*_test.py
**/*.test.ts
**/*.spec.ts
**/tests/**
```

列出找到的测试文件，确认不为空。

#### E2E 测试发现

在发现单元/集成测试文件之外，额外检测项目是否包含 E2E 测试：

1. 检测 E2E 框架配置文件：
   - `playwright.config.ts` / `playwright.config.js`
   - `cypress.config.ts` / `cypress.config.js`
2. 检测 E2E 测试目录：`e2e/`、`tests/e2e/`、`test-e2e/`
3. 检测 E2E 测试文件：`**/*.e2e.ts`、`**/*.e2e-spec.ts`

如果检测到 E2E 测试存在，标记为“项目包含 E2E 测试”，后续 Step 2 需分层运行。

### Step 2：运行测试

#### 2a：运行单元/集成测试

检测项目类型并运行对应命令：

```bash
# Python
pytest --tb=short -v --no-header 2>&1

# Node.js / TypeScript
npm test 2>&1

# Go
go test ./... -v 2>&1

# 其他：根据项目配置文件推断
```

**关键**：捕获完整输出和 exit code。

#### 2b：运行 E2E 测试（如果 Step 1 检测到 E2E 测试存在）

1. **依赖检查**：
   - Playwright 项目：检查 `node_modules/@playwright/test` 是否存在，不存在 → `npm install && npx playwright install --with-deps chromium`
   - Cypress 项目：检查 `node_modules/.bin/cypress` 是否存在，不存在 → `npm install`
2. **运行 E2E**：
   ```bash
   # Playwright 项目（检测到 playwright.config.*）
   npx playwright test --reporter=list 2>&1

   # Cypress 项目（检测到 cypress.config.*）
   npx cypress run 2>&1
   ```
3. **捕获**：完整输出 + exit code，与单元测试分开记录

### Step 3：分析结果

从测试输出中提取：
- 总测试数
- 通过数
- 失败数
- 跳过数
- 执行时间
- 每个失败测试的错误信息

如果运行了 E2E 测试，分别提取单元测试和 E2E 测试的统计指标，在报告中分两节呈现。

### Step 4：Scenario 覆盖验证

读 `{feature_dir}/spec.md`，提取所有 Scenario。
对每个 Scenario，在测试文件中找到对应的测试函数/用例。

匹配规则：
- 测试名或注释中包含 Scenario 关键词
- 测试文件路径与 Scenario 关联的模块对应
- 测试的断言与 Scenario 的 Then 一致

### Step 5：生成报告

## 产出格式

写入 `{feature_dir}/test-report.md`：

```markdown
# 测试报告

## 执行摘要

| 指标 | 值 |
|------|-----|
| 总测试数 | N |
| 通过 | N |
| 失败 | 0 |
| 跳过 | 0 |
| 执行时间 | X.Xs |
| Exit Code | 0 |

## 结果: ✅ ALL PASS / ❌ FAILURES DETECTED

---

## 通过的测试

| # | 测试 | 文件 |
|---|------|------|
| 1 | test_user_creation | tests/models/test_user.py |
| 2 | test_login_success | tests/services/test_auth.py |
| ... | | |

## 失败的测试（如有）

### ❌ test_name (文件:行号)

**失败原因**：{简述}

```text
{错误输出原文}
```

**可能原因分析**：{推断}

---

## E2E 测试结果（如果运行了 E2E 测试）

| 指标 | 值 |
|------|-----|
| E2E 测试数 | N |
| 通过 | N |
| 失败 | 0 |
| 执行时间 | X.Xs |
| Exit Code | 0 |
| 框架 | Playwright |

### E2E 通过的测试

| # | 测试 | 文件 |
|---|------|------|
| 1 | 用户邮箱登录成功 | e2e/tests/login.spec.ts |
| ... | | |

### E2E 失败的测试（如有）

（格式同单元测试失败部分）

---

## Scenario 覆盖

| Scenario (spec.md) | 覆盖测试 | 覆盖类型 | 状态 |
|--------------------|---------|---------|------|
| 用户邮箱登录成功 | test_login_success, e2e:login.spec.ts | 单元测试 + E2E | ✅ |
| 用户登录密码错误 | test_login_wrong_password | 单元测试 | ✅ |
| ... | | | |

**覆盖率**：N/M Scenario 已覆盖（X%）

## 未覆盖 Scenario（如有）

- ⚠️ {Scenario 名} — 未找到对应测试

---

## 原始测试输出

### 单元/集成测试

```bash
$ {执行的命令}
{完整输出，不截断}
```

### E2E 测试（如果运行了）

```bash
$ npx playwright test --reporter=list
{完整输出，不截断}
```
```

## Gate 条件

1. ✅ `{feature_dir}/test-report.md` 文件已写入
2. ✅ 所有单元/集成测试通过（失败数 = 0）
3. ✅ 单元/集成测试命令 exit code = 0
4. ✅ Scenario 覆盖率 = 100%（每个 Scenario 至少有 1 个对应测试）
5. ✅ 如果 E2E 测试被执行，E2E 全部通过（失败数 = 0，exit code = 0）

**如果 Gate 不通过**：
- 测试失败 → 报告失败，建议用户调用 `darwin-implement` 修复后重新运行 `darwin-test`
- 覆盖不全 → 列出未覆盖的 Scenario，建议补充测试

## 禁止行为

- ❌ **不修改生产代码**。测试失败了？报告失败。让 darwin-implement 修复。
- ❌ **不修改测试代码**。测试写错了？报告问题。让 darwin-implement 修复。
- ❌ **不跳过失败的测试**。不用 `skip`、`xfail`、`--ignore` 等。
- ❌ **不伪造测试结果**。原始输出必须完整包含在报告中。
- ❌ **不省略 Scenario 覆盖检查**。全部测试通过 ≠ 覆盖完整。

## 反合理化

| 你想做的 | 为什么不行 |
|---------|-----------|
| "这个测试 flaky，跳过吧" | 报告它失败。Flaky test 是 bug，不是可以忽略的。 |
| "改一行代码就能修" | 你是 Test 阶段，不是 Implement 阶段。报告问题，不修代码。 |
| "测试全通过，不需要查覆盖" | 通过 ≠ 完整。可能有 Scenario 根本没有对应测试。必须查覆盖矩阵。 |
| "有些 Scenario 是 UI 相关的，无法自动测" | 如果项目有 E2E 测试，UI Scenario 应该已被 E2E 覆盖。如果确实无法自动化（如涉及第三方 OAuth 回调），标注 `[需手动验证]`，但不能从覆盖表中删除。 |

## 完成后

```
✅ Test 阶段完成
📄 产出：{feature_dir}/test-report.md
📊 单元测试: 24/24 通过 | E2E: 6/6 通过 | Scenario 覆盖: 12/12 (100%)
➡️ 下一步：调用 darwin-review 进行代码审查
```

或者失败时：

```
❌ Test 阶段未通过
📄 产出：{feature_dir}/test-report.md
📊 单元测试: 22/24 通过 (2 失败) | E2E: 5/6 通过 (1 失败) | Scenario 覆盖: 11/12 (92%)
🔧 需要修复：
   - test_concurrent_login: AssertionError (tests/test_auth.py:45)
   - test_session_expire: TimeoutError (tests/test_session.py:78)
   - E2E: 用户登录跳转失败 (e2e/tests/login.spec.ts)
   - 未覆盖 Scenario: "用户 session 过期自动刷新"
➡️ 下一步：调用 darwin-implement 修复后重新运行 darwin-test
```
