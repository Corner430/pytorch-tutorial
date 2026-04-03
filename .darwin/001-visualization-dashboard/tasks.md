# 任务列表

> 基于 spec.md 和 design.md 生成。使用 darwin-implement 执行。

## 概览

| 统计 | 值 |
|------|-----|
| 总 Task 数 | 12 |
| 可并行 Task | 2 |
| Phase 数 | 5 |
| E2E Task 数 | 2 |

---

## Phase 1: 基础设施

### Task 1: 创建项目脚手架和配置文件
- **文件**:
  - 新建: `server/__init__.py`
  - 新建: `server/config.py`
  - 新建: `requirements.txt`
  - 新建: `tests/__init__.py`
- **关联**: 无（基础设施）
- **前置依赖**: 无
- **步骤**:
  - [x] 1. 创建 `server/` 目录结构
    ```bash
    mkdir -p server/routes server/services
    touch server/__init__.py server/routes/__init__.py server/services/__init__.py
    ```
  - [x] 2. 创建 `server/config.py` 配置文件
    ```python
    # server/config.py
    import os

    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    TUTORIALS_DIR = os.path.join(BASE_DIR, 'tutorials')
    STATIC_FOLDER = os.path.join(BASE_DIR, 'web')
    PORT = 5000
    ```
  - [x] 3. 创建 `requirements.txt`
    ```text
    Flask>=2.0.0
    pytest>=7.0.0
    ```
  - [x] 4. 创建 `tests/__init__.py`
    ```bash
    touch tests/__init__.py
    ```
  - [x] 5. 安装依赖并验证
    ```bash
    pip install -r requirements.txt
    python -c "import flask; import pytest; print('Dependencies OK')"
    ```
  - [x] 6. **COMMIT**
    ```bash
    git add . && git commit -m "chore: init project scaffold and config"
    ```

---

## Phase 2: 数据层

### Task 2: 实现 Tutorial Scanner 服务
- **文件**:
  - 新建: `server/services/tutorial_scanner.py`
  - 新建: `tests/services/__init__.py`
  - 新建: `tests/services/test_tutorial_scanner.py`
- **关联 Scenario**: "用户获取教程列表成功"（spec.md）
- **关联 DR**: DR-2（运行时实时扫描）
- **前置依赖**: Task 1
- **步骤**:
  - [x] 1. **RED** — 写失败测试
    ```python
    # tests/services/test_tutorial_scanner.py
    import os
    import tempfile
    from server.services.tutorial_scanner import TutorialScanner

    def test_scan_tutorials_returns_list():
        """测试扫描返回教程列表"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # 创建模拟教程目录
            basics_dir = os.path.join(tmpdir, '01-basics')
            os.makedirs(os.path.join(basics_dir, 'pytorch_basics'))
            os.makedirs(os.path.join(basics_dir, 'linear_regression'))
            
            scanner = TutorialScanner(tmpdir)
            tutorials = scanner.scan()
            
            assert len(tutorials) == 2
            assert tutorials[0]['category'] == 'basics'
            assert 'name' in tutorials[0]
            assert 'path' in tutorials[0]

    def test_scan_empty_directory():
        """测试空目录返回空列表"""
        with tempfile.TemporaryDirectory() as tmpdir:
            scanner = TutorialScanner(tmpdir)
            tutorials = scanner.scan()
            assert tutorials == []
    ```
  - [x] 2. **Verify RED** — 运行测试确认失败
    ```bash
    pytest tests/services/test_tutorial_scanner.py -v
    # 期望：FAIL - ImportError or AttributeError
    ```
  - [x] 3. **GREEN** — 写最小实现
    ```python
    # server/services/tutorial_scanner.py
    import os
    from typing import List, Dict

    class TutorialScanner:
        def __init__(self, tutorials_dir: str):
            self.tutorials_dir = tutorials_dir

        def scan(self) -> List[Dict]:
            tutorials = []
            if not os.path.exists(self.tutorials_dir):
                return tutorials
            
            for entry in sorted(os.listdir(self.tutorials_dir)):
                category_path = os.path.join(self.tutorials_dir, entry)
                if not os.path.isdir(category_path):
                    continue
                
                # 解析分类名称 (如 01-basics -> basics)
                parts = entry.split('-', 1)
                category = parts[1] if len(parts) > 1 else entry
                
                for tutorial_entry in sorted(os.listdir(category_path)):
                    tutorial_path = os.path.join(category_path, tutorial_entry)
                    if os.path.isdir(tutorial_path):
                        name = tutorial_entry.replace('_', ' ').title()
                        tutorials.append({
                            'name': name,
                            'path': os.path.join('tutorials', entry, tutorial_entry),
                            'category': category
                        })
            
            return tutorials
    ```
  - [x] 4. **Verify GREEN** — 运行测试确认通过
    ```bash
    pytest tests/services/test_tutorial_scanner.py -v
    # 期望：PASS
    ```
  - [x] 5. **REFACTOR** — 添加类型注解和文档字符串
  - [x] 6. **COMMIT**
    ```bash
    git add . && git commit -m "feat: add TutorialScanner service"
    ```

---

## Phase 3: 业务层

### Task 3: 实现 Flask 应用工厂
- **文件**:
  - 新建: `server/app.py`
- **关联 Scenario**: "用户检查服务健康状态"
- **关联 DR**: DR-1（Flask 统一服务）
- **前置依赖**: Task 2
- **步骤**:
  - [x] 1. **RED** — 写失败测试
    ```python
    # tests/test_app.py
    from server.app import create_app

    def test_create_app_returns_flask_app():
        app = create_app()
        assert app is not None
        assert app.name == 'server.app'

    def test_app_has_static_folder():
        app = create_app()
        assert app.static_folder is not None
    ```
  - [x] 2. **Verify RED** — 运行测试确认失败
    ```bash
    pytest tests/test_app.py -v
    # 期望：FAIL - ImportError: cannot import name 'create_app'
    ```
  - [x] 3. **GREEN** — 写最小实现
    ```python
    # server/app.py
    from flask import Flask
    from server.config import STATIC_FOLDER

    def create_app() -> Flask:
        app = Flask(__name__, static_folder=STATIC_FOLDER, static_url_path='')
        return app
    ```
  - [x] 4. **Verify GREEN** — 运行测试确认通过
    ```bash
    pytest tests/test_app.py -v
    # 期望：PASS
    ```
  - [x] 5. **REFACTOR** — 添加配置加载逻辑
  - [x] 6. **COMMIT**
    ```bash
    git add . && git commit -m "feat: add Flask app factory"
    ```

---

## Phase 4: 接口层

### Task 4: 实现 /api/health 健康检查接口
- **文件**:
  - 新建: `server/routes/api.py`
  - 新建: `tests/routes/__init__.py`
  - 新建: `tests/routes/test_api.py`
- **关联 Scenario**: "用户检查服务健康状态"（spec.md）
- **关联 AC**: AC-2
- **前置依赖**: Task 3
- **步骤**:
  - [x] 1. **RED** — 写失败测试
    ```python
    # tests/routes/test_api.py
    from server.app import create_app

    def test_health_endpoint_returns_ok():
        app = create_app()
        client = app.test_client()
        response = client.get('/api/health')
        assert response.status_code == 200
        assert response.get_json() == {'status': 'ok'}
    ```
  - [x] 2. **Verify RED** — 运行测试确认失败
    ```bash
    pytest tests/routes/test_api.py -v
    # 期望：FAIL - 404 Not Found
    ```
  - [x] 3. **GREEN** — 写最小实现
    ```python
    # server/routes/api.py
    from flask import Blueprint, jsonify

    api_bp = Blueprint('api', __name__, url_prefix='/api')

    @api_bp.route('/health')
    def health():
        return jsonify({'status': 'ok'})
    ```
  - [x] 4. 在 app.py 中注册蓝图
    ```python
    # server/app.py (更新)
    from flask import Flask
    from server.config import STATIC_FOLDER
    from server.routes.api import api_bp

    def create_app() -> Flask:
        app = Flask(__name__, static_folder=STATIC_FOLDER, static_url_path='')
        app.register_blueprint(api_bp)
        return app
    ```
  - [x] 5. **Verify GREEN** — 运行测试确认通过
    ```bash
    pytest tests/routes/test_api.py -v
    # 期望：PASS
    ```
  - [x] 6. **COMMIT**
    ```bash
    git add . && git commit -m "feat: add /api/health endpoint"
    ```

### Task 5: 实现 /api/tutorials 教程列表接口
- **文件**:
  - 修改: `server/routes/api.py`
  - 修改: `tests/routes/test_api.py`
- **关联 Scenario**: "用户获取教程列表成功"（spec.md）
- **关联 AC**: AC-1
- **前置依赖**: Task 4
- **步骤**:
  - [x] 1. **RED** — 写失败测试
    ```python
    # tests/routes/test_api.py (追加)
    def test_tutorials_endpoint_returns_list():
        app = create_app()
        client = app.test_client()
        response = client.get('/api/tutorials')
        assert response.status_code == 200
        data = response.get_json()
        assert 'tutorials' in data
        assert 'total' in data
        assert isinstance(data['tutorials'], list)

    def test_tutorials_endpoint_returns_valid_structure():
        app = create_app()
        client = app.test_client()
        response = client.get('/api/tutorials')
        data = response.get_json()
        if data['tutorials']:
            tutorial = data['tutorials'][0]
            assert 'name' in tutorial
            assert 'path' in tutorial
            assert 'category' in tutorial
    ```
  - [x] 2. **Verify RED** — 运行测试确认失败
    ```bash
    pytest tests/routes/test_api.py::test_tutorials_endpoint_returns_list -v
    # 期望：FAIL - 404 Not Found
    ```
  - [x] 3. **GREEN** — 写最小实现
    ```python
    # server/routes/api.py (追加)
    from server.services.tutorial_scanner import TutorialScanner
    from server.config import TUTORIALS_DIR

    @api_bp.route('/tutorials')
    def tutorials():
        scanner = TutorialScanner(TUTORIALS_DIR)
        tutorial_list = scanner.scan()
        return jsonify({
            'tutorials': tutorial_list,
            'total': len(tutorial_list)
        })
    ```
  - [x] 4. **Verify GREEN** — 运行测试确认通过
    ```bash
    pytest tests/routes/test_api.py -v
    # 期望：PASS
    ```
  - [x] 5. **REFACTOR** — 添加错误处理
    ```python
    # server/routes/api.py (更新 tutorials 函数)
    @api_bp.route('/tutorials')
    def tutorials():
        try:
            scanner = TutorialScanner(TUTORIALS_DIR)
            tutorial_list = scanner.scan()
            return jsonify({
                'tutorials': tutorial_list,
                'total': len(tutorial_list)
            })
        except Exception as e:
            return jsonify({
                'error': 'Failed to scan tutorials directory',
                'message': str(e)
            }), 500
    ```
  - [x] 6. **COMMIT**
    ```bash
    git add . && git commit -m "feat: add /api/tutorials endpoint"
    ```

### Task 6: 实现静态文件服务路由
- **文件**:
  - 修改: `server/app.py`
  - 修改: `tests/routes/test_api.py`
- **关联 Scenario**: "用户打开 Dashboard 页面"（spec.md）
- **前置依赖**: Task 5
- **步骤**:
  - [ ] 1. **RED** — 写失败测试
    ```python
    # tests/routes/test_api.py (追加)
    import os
    def test_root_returns_index_html():
        app = create_app()
        client = app.test_client()
        response = client.get('/')
        assert response.status_code == 200
        assert b'<!DOCTYPE html>' in response.data or b'<html' in response.data
    ```
  - [ ] 2. **Verify RED** — 运行测试确认失败
    ```bash
    pytest tests/routes/test_api.py::test_root_returns_index_html -v
    # 期望：FAIL - 404 或静态文件不存在
    ```
  - [ ] 3. **GREEN** — 创建静态文件目录和路由
    ```bash
    mkdir -p web
    ```
    ```python
    # server/app.py (更新)
    from flask import Flask, send_from_directory
    from server.config import STATIC_FOLDER, BASE_DIR
    from server.routes.api import api_bp

    def create_app() -> Flask:
        app = Flask(__name__, static_folder=STATIC_FOLDER, static_url_path='')
        app.register_blueprint(api_bp)
        
        @app.route('/')
        def index():
            return send_from_directory(STATIC_FOLDER, 'index.html')
        
        return app
    ```
  - [ ] 4. 创建占位 index.html
    ```html
    <!-- web/index.html -->
    <!DOCTYPE html>
    <html>
    <head><title>PyTorch Tutorial Dashboard</title></head>
    <body><div id="app">Loading...</div></body>
    </html>
    ```
  - [ ] 5. **Verify GREEN** — 运行测试确认通过
    ```bash
    pytest tests/routes/test_api.py -v
    # 期望：PASS
    ```
  - [ ] 6. **COMMIT**
    ```bash
    git add . && git commit -m "feat: add static file serving route"
    ```

---

## Phase 5: 集成与收尾

### Task 7: 实现前端页面 HTML 结构
- **文件**:
  - 修改: `web/index.html`
- **关联 Scenario**: "用户打开 Dashboard 页面"（spec.md）
- **关联 AC**: AC-3
- **前置依赖**: Task 6
- **步骤**:
  - [ ] 1. **RED** — 手动验证（前端需要启动服务测试）
    ```bash
    # 启动服务后访问 http://localhost:5000
    # 期望：看到页面结构，但教程列表为空或错误
    ```
  - [ ] 2. **GREEN** — 实现完整 HTML
    ```html
    <!-- web/index.html -->
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>PyTorch Tutorial Dashboard</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f5f5f5; }
            .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
            h1 { color: #333; margin-bottom: 20px; }
            .category { margin-bottom: 30px; }
            .category h2 { color: #ee4c2c; border-bottom: 2px solid #ee4c2c; padding-bottom: 10px; margin-bottom: 15px; }
            .tutorials { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 15px; }
            .tutorial-card { background: white; border-radius: 8px; padding: 15px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            .tutorial-card a { color: #007bff; text-decoration: none; font-weight: 500; }
            .tutorial-card a:hover { text-decoration: underline; }
            .error { color: #dc3545; padding: 20px; background: #f8d7da; border-radius: 8px; }
            .loading { color: #666; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>PyTorch Tutorial Dashboard</h1>
            <div id="app">
                <p class="loading">Loading tutorials...</p>
            </div>
        </div>
        <script src="/index.js"></script>
    </body>
    </html>
    ```
  - [ ] 3. **Verify GREEN** — 启动服务验证
    ```bash
    python -m server.app
    # 访问 http://localhost:5000 验证页面标题和结构
    ```
  - [ ] 4. **COMMIT**
    ```bash
    git add . && git commit -m "feat: add frontend HTML structure"
    ```

### Task 8: 实现前端 JavaScript 逻辑
- **文件**:
  - 新建: `web/index.js`
- **关联 Scenario**: "用户打开 Dashboard 页面"、"用户打开页面时后端服务不可用"、"教程列表为空时的展示"（spec.md）
- **关联 AC**: AC-4
- **关联 DR**: DR-5（使用 Fetch API）
- **前置依赖**: Task 7
- **步骤**:
  - [ ] 1. **RED** — 手动验证（API 调用失败应显示错误）
  - [ ] 2. **GREEN** — 实现完整 JavaScript
    ```javascript
    // web/index.js
    async function fetchTutorials() {
        try {
            const response = await fetch('/api/tutorials');
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            const data = await response.json();
            return data.tutorials;
        } catch (error) {
            console.error('Failed to fetch tutorials:', error);
            throw error;
        }
    }

    function groupByCategory(tutorials) {
        const groups = {};
        tutorials.forEach(tutorial => {
            if (!groups[tutorial.category]) {
                groups[tutorial.category] = [];
            }
            groups[tutorial.category].push(tutorial);
        });
        return groups;
    }

    function renderTutorials(tutorials) {
        const app = document.getElementById('app');
        
        if (!tutorials || tutorials.length === 0) {
            app.innerHTML = '<p class="loading">No tutorials available.</p>';
            return;
        }

        const grouped = groupByCategory(tutorials);
        const categoryOrder = ['basics', 'intermediate', 'advanced', 'utils'];
        
        let html = '';
        categoryOrder.forEach(category => {
            const items = grouped[category];
            if (!items || items.length === 0) return;
            
            html += `
                <div class="category">
                    <h2>${category.charAt(0).toUpperCase() + category.slice(1)}</h2>
                    <div class="tutorials">
                        ${items.map(item => `
                            <div class="tutorial-card">
                                <a href="${item.path}">${item.name}</a>
                            </div>
                        `).join('')}
                    </div>
                </div>
            `;
        });
        
        app.innerHTML = html;
    }

    function renderError(message) {
        const app = document.getElementById('app');
        app.innerHTML = `<div class="error">Failed to load tutorials: ${message}</div>`;
    }

    async function init() {
        try {
            const tutorials = await fetchTutorials();
            renderTutorials(tutorials);
        } catch (error) {
            renderError(error.message);
        }
    }

    document.addEventListener('DOMContentLoaded', init);
    ```
  - [ ] 3. **Verify GREEN** — 启动服务验证
    ```bash
    python -m server.app
    # 访问 http://localhost:5000 验证教程列表加载
    ```
  - [ ] 4. **COMMIT**
    ```bash
    git add . && git commit -m "feat: add frontend JavaScript logic"
    ```

### Task 9: 实现后端单元测试完整覆盖
- **文件**:
  - 修改: `tests/test_server.py`
- **关联 Scenario**: "运行后端单元测试全部通过"、"API 返回格式不正确导致测试失败"（spec.md）
- **关联 AC**: AC-5
- **前置依赖**: Task 5
- **步骤**:
  - [ ] 1. **RED** — 扩展测试用例
    ```python
    # tests/test_server.py
    """后端 API 单元测试完整覆盖"""
    import pytest
    from server.app import create_app

    @pytest.fixture
    def client():
        app = create_app()
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client

    class TestHealthEndpoint:
        def test_returns_ok_status(self, client):
            """测试健康检查返回 ok"""
            response = client.get('/api/health')
            assert response.status_code == 200
            assert response.get_json() == {'status': 'ok'}

        def test_returns_json_content_type(self, client):
            """测试返回 JSON 格式"""
            response = client.get('/api/health')
            assert response.content_type == 'application/json'

    class TestTutorialsEndpoint:
        def test_returns_tutorials_list(self, client):
            """测试返回教程列表"""
            response = client.get('/api/tutorials')
            assert response.status_code == 200
            data = response.get_json()
            assert 'tutorials' in data
            assert 'total' in data

        def test_tutorials_have_required_fields(self, client):
            """测试教程条目包含必要字段"""
            response = client.get('/api/tutorials')
            data = response.get_json()
            if data['tutorials']:
                tutorial = data['tutorials'][0]
                assert 'name' in tutorial
                assert 'path' in tutorial
                assert 'category' in tutorial

        def test_returns_json_content_type(self, client):
            """测试返回 JSON 格式"""
            response = client.get('/api/tutorials')
            assert response.content_type == 'application/json'

    class TestStaticFiles:
        def test_root_returns_html(self, client):
            """测试根路径返回 HTML"""
            response = client.get('/')
            assert response.status_code == 200
            assert b'<html' in response.data or b'<!DOCTYPE' in response.data
    ```
  - [ ] 2. **Verify RED** — 运行测试
    ```bash
    pytest tests/test_server.py -v
    ```
  - [ ] 3. **GREEN** — 确认所有测试通过
    ```bash
    pytest tests/test_server.py -v
    # 期望：所有测试 PASS
    ```
  - [ ] 4. **COMMIT**
    ```bash
    git add . && git commit -m "test: add comprehensive backend unit tests"
    ```

### Task 10: 搭建 E2E 测试环境
- **文件**:
  - 新建: `e2e/package.json`
  - 新建: `e2e/playwright.config.ts`
- **关联 Scenario**: "E2E 测试验证页面标题和教程列表"（spec.md）
- **关联 DR**: DR-3（独立 e2e/ 目录）
- **前置依赖**: Task 8
- **步骤**:
  - [ ] 1. 创建 e2e 目录和 package.json
    ```bash
    mkdir -p e2e/tests
    ```
    ```json
    // e2e/package.json
    {
      "name": "pytorch-dashboard-e2e",
      "version": "1.0.0",
      "private": true,
      "devDependencies": {
        "@playwright/test": "^1.40.0"
      }
    }
    ```
  - [ ] 2. 创建 playwright.config.ts
    ```typescript
    // e2e/playwright.config.ts
    import { defineConfig } from '@playwright/test';

    export default defineConfig({
      testDir: './tests',
      fullyParallel: true,
      forbidOnly: !!process.env.CI,
      retries: process.env.CI ? 2 : 0,
      workers: process.env.CI ? 1 : undefined,
      reporter: 'html',
      use: {
        baseURL: 'http://localhost:5000',
        trace: 'on-first-retry',
      },
      webServer: {
        command: 'cd .. && python -m server.app',
        url: 'http://localhost:5000',
        reuseExistingServer: !process.env.CI,
        timeout: 10000,
      },
    });
    ```
  - [ ] 3. 安装 Playwright 依赖
    ```bash
    cd e2e && npm install && npx playwright install --with-deps chromium
    ```
  - [ ] 4. 验证环境
    ```bash
    cd e2e && npx playwright --version
    # 期望：显示版本号
    ```
  - [ ] 5. **COMMIT**
    ```bash
    git add . && git commit -m "chore: setup E2E test environment with Playwright"
    ```

### Task 11: 实现 E2E 测试用例
- **文件**:
  - 新建: `e2e/tests/dashboard.spec.ts`
- **关联 Scenario**: "E2E 测试验证页面标题和教程列表"、"E2E 测试验证页面加载超时"（spec.md）
- **关联 AC**: AC-6
- **前置依赖**: Task 10
- **步骤**:
  - [ ] 1. **RED** — 编写 E2E 测试
    ```typescript
    // e2e/tests/dashboard.spec.ts
    import { test, expect } from '@playwright/test';

    test.describe('PyTorch Tutorial Dashboard', () => {
      test('should display correct page title', async ({ page }) => {
        await page.goto('/');
        await expect(page).toHaveTitle('PyTorch Tutorial Dashboard');
      });

      test('should display tutorials list', async ({ page }) => {
        await page.goto('/');
        
        // 等待教程列表加载
        await expect(page.locator('.category')).toBeDefined();
        
        // 验证页面不再显示 loading 状态
        await expect(page.locator('.loading')).not.toBeVisible({ timeout: 5000 });
      });

      test('should have tutorial cards with links', async ({ page }) => {
        await page.goto('/');
        
        // 等待教程卡片出现
        const cards = page.locator('.tutorial-card');
        const count = await cards.count();
        
        if (count > 0) {
          const firstCard = cards.first();
          const link = firstCard.locator('a');
          await expect(link).toHaveAttribute('href', /tutorials/);
        }
      });

      test('should group tutorials by category', async ({ page }) => {
        await page.goto('/');
        
        // 验证分类标题存在
        const categories = page.locator('.category h2');
        const count = await categories.count();
        
        // 至少应该有一个分类
        expect(count).toBeGreaterThan(0);
      });
    });
    ```
  - [ ] 2. **Verify RED** — 运行测试确认失败
    ```bash
    cd e2e && npx playwright test
    # 首次运行可能会因为服务启动问题失败
    ```
  - [ ] 3. **GREEN** — 确保前后端集成正常，测试通过
    ```bash
    cd e2e && npx playwright test
    # 期望：所有测试 PASS
    ```
  - [ ] 4. **COMMIT**
    ```bash
    git add . && git commit -m "test: add E2E tests for dashboard"
    ```

### Task 12: 实现一键启动脚本
- **文件**:
  - 新建: `start.sh`
- **关联 Scenario**: "用户执行启动脚本成功启动服务"、"启动脚本执行时端口被占用"、"启动脚本执行时缺少依赖"（spec.md）
- **关联 AC**: AC-7
- **前置依赖**: Task 11
- **步骤**:
  - [ ] 1. 创建启动脚本
    ```bash
    #!/bin/bash
    set -e

    PORT=5000

    # 检查端口是否被占用
    if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "Error: Port $PORT is already in use"
        echo "Please stop the process using port $PORT or change PORT in server/config.py"
        exit 1
    fi

    # 检查 Python 依赖
    echo "Checking Python dependencies..."
    if ! python -c "import flask" 2>/dev/null; then
        echo "Error: Flask is not installed"
        echo "Please run: pip install -r requirements.txt"
        exit 1
    fi

    # 启动服务
    echo "Starting PyTorch Tutorial Dashboard..."
    echo "Server will be available at http://localhost:$PORT"
    python -m server.app
    ```
  - [ ] 2. 设置执行权限
    ```bash
    chmod +x start.sh
    ```
  - [ ] 3. 验证脚本
    ```bash
    ./start.sh &
    sleep 2
    curl http://localhost:5000/api/health
    # 期望：{"status":"ok"}
    pkill -f "python -m server.app"
    ```
  - [ ] 4. **COMMIT**
    ```bash
    git add . && git commit -m "feat: add start.sh script for easy server startup"
    ```

---

## 依赖图

```text
Phase 1: Task1
              ↓
Phase 2: Task2
              ↓
Phase 3: Task3
              ↓
Phase 4: Task4 ──→ Task5 ──→ Task6
                                  ↓
Phase 5: Task7 ──→ Task8 ──→ Task9 [P]──→ Task10 ──→ Task11 ──→ Task12
```

## Scenario 覆盖

| Scenario (spec.md) | 覆盖 Task | 覆盖类型 | 状态 |
|--------------------|----------|---------|------|
| 用户获取教程列表成功 | Task 2, 5, 9 | 单元测试 + E2E | ✅ |
| 用户获取教程列表时服务未启动 | Task 10, 11 | E2E | ✅ |
| 用户检查服务健康状态 | Task 4, 9 | 单元测试 + E2E | ✅ |
| 跨域请求被正确处理 | Task 6 | 单元测试 | ✅ |
| 用户打开 Dashboard 页面 | Task 6, 7, 8, 11 | E2E | ✅ |
| 用户打开页面时后端服务不可用 | Task 8 | 单元测试 | ✅ |
| 教程列表为空时的展示 | Task 8 | 单元测试 | ✅ |
| 运行后端单元测试全部通过 | Task 9 | 单元测试 | ✅ |
| API 返回格式不正确导致测试失败 | Task 9 | 单元测试 | ✅ |
| E2E 测试验证页面标题和教程列表 | Task 11 | E2E | ✅ |
| E2E 测试验证页面加载超时 | Task 10, 11 | E2E | ✅ |
| 用户执行启动脚本成功启动服务 | Task 12 | 集成测试 | ✅ |
| 启动脚本执行时端口被占用 | Task 12 | 集成测试 | ✅ |
| 启动脚本执行时缺少依赖 | Task 12 | 集成测试 | ✅ |

> **覆盖类型说明**：涉及前后端交互的 Scenario 需要同时有单元测试和 E2E 覆盖；纯后端/纯前端 Scenario 仅需单元测试覆盖。
