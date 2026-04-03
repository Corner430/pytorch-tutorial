# 技术设计文档

## 设计概述
本设计为 PyTorch Tutorial 项目添加一个可视化 Dashboard 功能，采用前后端分离架构。后端使用 Flask 提供 REST API 服务，前端使用纯 HTML + JavaScript 实现单页面展示教程列表。整体架构简单清晰，符合项目现有的轻量级风格。

## 方案对比

| 方案 | 描述 | 优点 | 缺点 |
|------|------|------|------|
| A: Flask 统一服务 | Flask 同时提供 API 和静态文件服务 | 1. 部署简单，只需一个服务<br>2. 同源策略，无 CORS 问题<br>3. 配置集中，易于管理 | 1. Flask 不擅长静态文件服务<br>2. 生产环境可能需要 Nginx 分离 |
| B: 前后端独立服务 | 后端 Flask API (端口 5000)，前端独立 HTTP 服务器 (端口 8080) | 1. 职责分离，架构清晰<br>2. 前端可独立开发调试<br>3. 易于扩展为生产架构 | 1. 需配置 CORS<br>2. 启动脚本更复杂<br>3. 开发环境端口管理 |

**选定方案**：A (Flask 统一服务)
**理由**：
1. 项目是教程展示型应用，没有高并发需求，Flask 静态文件服务足够
2. 简化部署和启动流程，start.sh 只需启动一个服务
3. 避免开发环境 CORS 配置，降低复杂度
4. 符合项目"轻量级教程"的定位，不需要过度工程化

## 架构设计

### 模块关系

```text
┌─────────────────────────────────────────────────────────┐
│                      Flask Server                        │
│                     (localhost:5000)                     │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────┐         ┌──────────────────────────┐  │
│  │ /api/health  │         │     /api/tutorials       │  │
│  │  (健康检查)   │         │   (教程列表 API)         │  │
│  └──────────────┘         └──────────┬───────────────┘  │
│                                      │                  │
│                                      ▼                  │
│                          ┌─────────────────────┐       │
│                          │   tutorial_scanner  │       │
│                          │  (扫描 tutorials/)  │       │
│                          └─────────────────────┘       │
│                                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │              Static File Serving                  │  │
│  │  /          → web/index.html                      │  │
│  │  /index.js  → web/index.js                        │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                    测试层                                │
├─────────────────────────────────────────────────────────┤
│  tests/test_server.py      - 后端单元测试               │
│  e2e/tests/dashboard.spec.ts - Playwright E2E 测试     │
└─────────────────────────────────────────────────────────┘
```

### 数据模型

```text
Entity: Tutorial (非数据库实体，运行时从文件系统构建)
  Fields:
    - name: str [NOT NULL] - 教程显示名称，如 "PyTorch Basics"
    - path: str [NOT NULL] - 教程相对路径，如 "tutorials/01-basics/pytorch_basics"
    - category: str [NOT NULL] - 教程分类，如 "basics"、"intermediate"
    - order: int - 排序序号，从分类目录提取

  Source:
    - 扫描 tutorials/ 目录下的子目录结构
    - 路径格式: tutorials/{NN}-{category}/{tutorial_name}
    - 名称转换: 下划线转空格，首字母大写

  Example:
    tutorials/01-basics/pytorch_basics →
      name: "PyTorch Basics"
      path: "tutorials/01-basics/pytorch_basics"
      category: "basics"
      order: 1
```

### 接口设计

```text
GET /api/health
  Description: 检查服务健康状态
  Auth: 无
  Request: 无
  Response 200:
    {
      "status": "ok"
    }

---

GET /api/tutorials
  Description: 获取所有教程列表
  Auth: 无
  Request: 无
  Response 200:
    {
      "tutorials": [
        {
          "name": "PyTorch Basics",
          "path": "tutorials/01-basics/pytorch_basics",
          "category": "basics"
        },
        {
          "name": "Linear Regression",
          "path": "tutorials/01-basics/linear_regression",
          "category": "basics"
        }
      ],
      "total": 15
    }
  Response 500:
    {
      "error": "Failed to scan tutorials directory",
      "message": "具体错误信息"
    }

---

GET /
  Description: 返回前端页面
  Response 200: HTML 文件

---

GET /index.js
  Description: 返回前端 JavaScript 文件
  Response 200: JavaScript 文件
```

### 文件变更清单

| 操作 | 文件路径 | 职责说明 |
|------|---------|---------|
| 新建 | server/__init__.py | Flask 应用工厂，配置静态文件服务 |
| 新建 | server/app.py | Flask 主应用，路由注册 |
| 新建 | server/routes/api.py | API 路由定义 (/api/health, /api/tutorials) |
| 新建 | server/services/tutorial_scanner.py | 扫描 tutorials 目录，构建教程列表 |
| 新建 | server/config.py | Flask 配置（端口、静态文件路径等） |
| 新建 | web/index.html | 前端单页面 HTML |
| 新建 | web/index.js | 前端 JavaScript 逻辑（API 调用、DOM 渲染） |
| 新建 | tests/test_server.py | 后端 API 单元测试 |
| 新建 | e2e/playwright.config.ts | Playwright 配置文件 |
| 新建 | e2e/tests/dashboard.spec.ts | E2E 测试：验证页面标题和教程列表 |
| 新建 | e2e/package.json | E2E 测试依赖配置 |
| 新建 | start.sh | 一键启动脚本 |
| 新建 | requirements.txt | Python 依赖（Flask、pytest） |

## 决策记录

### DR-1: 采用 Flask 统一服务而非前后端独立服务
- **上下文**：需要选择如何提供前端静态文件服务，有两种方案：A) Flask 统一提供服务；B) 前后端独立服务
- **决策**：采用方案 A，Flask 同时提供 API 和静态文件服务
- **理由**：
  1. 项目定位为教程展示应用，无高并发需求
  2. 简化开发和部署流程，start.sh 只需启动一个服务
  3. 避免开发环境 CORS 配置复杂度
  4. 符合项目"轻量级"的整体风格
- **备选方案**：前后端独立服务（Flask API 端口 5000 + HTTP Server 端口 8080）
- **后果**：生产环境如需高性能静态文件服务，可引入 Nginx 反向代理，但当前阶段不必要

### DR-2: 教程数据从文件系统实时扫描而非预生成
- **上下文**：教程列表数据来源有两种方案：A) 运行时实时扫描文件系统；B) 预生成 JSON 文件
- **决策**：采用方案 A，运行时实时扫描 tutorials 目录
- **理由**：
  1. 教程目录结构是项目的核心数据源，实时扫描保证数据一致性
  2. 无需维护额外的数据同步机制
  3. 教程数量少（15 个），扫描性能可接受
  4. 添加新教程时无需更新配置或数据文件
- **备选方案**：预生成 tutorials.json 文件，需手动或脚本同步
- **后果**：启动时需扫描文件系统，但数据始终最新

### DR-3: E2E 测试使用独立目录 e2e/ 而非 tests/e2e/
- **上下文**：E2E 测试需要 Playwright 和 Node.js 环境，与 Python 后端测试环境不同
- **决策**：创建独立的 e2e/ 目录存放 Playwright 测试
- **理由**：
  1. Playwright 需要 Node.js 环境和 package.json，与 Python 测试环境隔离
  2. 遵循项目现有结构，tests/ 用于 Python 测试
  3. 独立配置，避免依赖冲突
  4. 用户需求明确指定路径为 e2e/tests/dashboard.spec.ts
- **备选方案**：将 E2E 测试放在 tests/e2e/ 目录
- **后果**：需要两套依赖管理（requirements.txt 和 package.json），但环境隔离更清晰

### DR-4: 使用 Python 3 而非 Python 2.7
- **上下文**：README 声明支持 Python 2.7 或 3.5+，但 Python 2.7 已于 2020 年 EOL
- **决策**：新功能全部使用 Python 3 编写
- **理由**：
  1. Python 2.7 已停止维护，安全风险高
  2. Flask 2.x 和现代 Python 库仅支持 Python 3
  3. 类型提示、f-string 等现代特性提升代码质量
  4. 符合行业最佳实践
- **备选方案**：编写 Python 2.7 兼容代码
- **后果**：新功能不兼容 Python 2.7，但这是合理的演进方向

### DR-5: 前端使用 Fetch API 而非 XMLHttpRequest
- **上下文**：前端需要调用后端 API 获取数据
- **决策**：使用现代 Fetch API
- **理由**：
  1. Fetch API 是现代浏览器标准，语法简洁
  2. 基于 Promise，易于处理异步
  3. 主流浏览器均已支持（IE 已被淘汰）
  4. 代码可读性更好
- **备选方案**：使用 XMLHttpRequest 以兼容旧浏览器
- **后果**：不支持 IE 浏览器，但符合现代开发实践

## 遵循的现有模式
- **目录命名风格**：新建目录使用小写+连字符命名（如 tutorial_scanner.py），与现有 tutorials/ 目录风格一致
- **README 结构**：新功能文档将遵循 README.md 的简洁风格，不过度描述
- **MIT License**：新代码遵循项目现有的 MIT 开源协议
- **轻量级原则**：整体设计保持简单，不引入不必要的复杂性，与项目"轻量级教程"定位一致

## 风险与对策

| 风险 | 可能性 | 影响 | 对策 |
|------|--------|------|------|
| Flask 静态文件服务性能不足 | 低 | 低 | 教程页面访问量低，性能要求不高；可后续引入 Nginx |
| 文件系统扫描失败（权限/路径） | 中 | 中 | 在 API 层添加异常处理，返回 500 错误和友好提示 |
| Playwright E2E 测试环境配置复杂 | 中 | 中 | 在 e2e/package.json 中明确依赖版本，提供安装说明 |
| 前端 JS 兼容性问题 | 低 | 低 | 使用标准 ES6+ 语法，主流浏览器均支持 |
| start.sh 在 Windows 环境不可用 | 低 | 低 | 项目定位 Linux/macOS 开发环境，Windows 用户可使用 WSL |
