# 基于 Python + Django 的外卖点餐系统

**Python 课程设计 · Django REST API + Vue 3 前后端分离 · 本地全栈可运行**

[![Deploy Vue frontend to GitHub Pages](https://github.com/jionbobby-commits/takeaway-system/actions/workflows/deploy-pages.yml/badge.svg)](https://github.com/jionbobby-commits/takeaway-system/actions/workflows/deploy-pages.yml)
[![在线演示](https://img.shields.io/badge/在线演示-GitHub%20Pages-ff5b29)](https://jionbobby-commits.github.io/takeaway-system/)

> 面向校园场景的点餐课程项目。它把菜单浏览、注册登录、购物车、服务端计价下单、订单状态流转和后台管理串成了一套可实际运行的系统；**它是课程设计，不是可直接商用的外卖平台**。

## 🌐 在线演示

**在线地址：https://jionbobby-commits.github.io/takeaway-system/**

GitHub Pages 托管的是本仓库前端的 **只读静态展示模式**：构建时读取从本地演示库导出的 20 道菜、3 个分类、3 个标签；浏览器中可体验首页、分类/搜索/排序、菜品详情和本机预览购物车。页面顶部始终显示“只读静态展示”，不会伪装成在线后端。

| 能力 | GitHub Pages 在线演示 | 本地完整模式 |
| --- | --- | --- |
| 首页、菜单、分类、标签、搜索与排序 | ✅ 静态快照 | ✅ Django + SQLite 实时数据 |
| 菜品详情、本机预览购物车 | ✅ 仅浏览器本地 | ✅ 浏览器本地购物车 |
| 注册、登录、退出、`/me` | ❌ 无线上 Django，表单禁用 | ✅ Session + CSRF + PBKDF2 |
| 提交订单、查看/取消订单、确认收货 | ❌ 不可下单 | ✅ 后端 Decimal 重算 + 快照 + 订单归属 |
| 管理后台、菜品/分类/标签/订单/用户管理 | ❌ 不开放线上后台 | ✅ 管理员登录与真实 CRUD |

**线上没有公开 Django 后端，因此不收集线上账号、订单或个人数据。** 免费后端评估见 [docs/GITHUB_DEPLOYMENT_REPORT.md](docs/GITHUB_DEPLOYMENT_REPORT.md)。本地完整模式仍用 SQLite、Django 开发服务器和 Vite，仅适合学习、演示与验收。

## 📷 界面预览（本地完整模式真实运行截图）

所有图片均来自实际启动的 Django + Vite 项目。页面顶部的数据与测试记录对应当前最终整合版本；公开文档使用团队化名。

<table>
  <tr>
    <td align="center"><img src="screenshots/GitHub项目配图/01-home.png" width="420" alt="系统首页"><br><sub>首页 · 实时菜单</sub></td>
    <td align="center"><img src="screenshots/GitHub项目配图/02-menu.png" width="420" alt="菜品列表"><br><sub>菜品列表 · 筛选与排序</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="screenshots/GitHub项目配图/03-dish-detail.png" width="420" alt="菜品详情"><br><sub>菜品详情 · 分类/标签/价格</sub></td>
    <td align="center"><img src="screenshots/GitHub项目配图/04-cart.png" width="420" alt="购物车"><br><sub>购物车 · 数量与参考合计</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="screenshots/GitHub项目配图/05-register.png" width="420" alt="用户注册"><br><sub>普通用户注册</sub></td>
    <td align="center"><img src="screenshots/GitHub项目配图/06-user-center.png" width="420" alt="个人中心"><br><sub>个人中心 · 真实 Session</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="screenshots/GitHub项目配图/07-order-created.png" width="420" alt="下单成功订单详情"><br><sub>下单成功 · 后端计价与快照</sub></td>
    <td align="center"><img src="screenshots/GitHub项目配图/08-admin-dashboard.png" width="420" alt="管理后台总览"><br><sub>管理后台 · 实时统计</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="screenshots/GitHub项目配图/09-admin-dishes.png" width="420" alt="菜品管理"><br><sub>菜品管理 · CRUD</sub></td>
    <td align="center"><img src="screenshots/GitHub项目配图/10-admin-categories.png" width="420" alt="分类管理"><br><sub>分类管理 · 编辑成功</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="screenshots/GitHub项目配图/11-admin-tags.png" width="420" alt="标签管理"><br><sub>标签管理 · 真实多对多</sub></td>
    <td align="center"><img src="screenshots/GitHub项目配图/12-admin-orders.png" width="420" alt="订单管理"><br><sub>订单管理 · 状态动作</sub></td>
  </tr>
</table>

## ✨ 项目做什么

- **游客**：浏览首页、菜单、菜品详情；按分类/标签/关键词筛选，按默认规则或价格排序；把菜品加入浏览器本地购物车。
- **普通用户**：注册、登录、保持会话、查看个人中心；登录后把购物车提交为订单；只查看本人的订单；取消待接单订单，或在配送中确认收货。
- **管理员**：独立登录入口；数据总览；菜品新增/编辑/上下架/删除及多标签；分类、标签、订单、用户管理；后台按钮对应真实 API。
- **关键业务约束**：价格与金额用 Decimal；下单只接受菜品 ID、数量和收货信息，服务端按当前价格重算并保存名称/单价/小计快照；订单归属与管理员权限由后端判断；CSRF、事务和订单状态机均由后端控制。

## 🧱 技术栈（已实际使用）

| 层 | 技术与版本 |
| --- | --- |
| 后端 | Python 3.15.2、Django 6.1.4；原生 HttpRequest/JsonResponse、URL 路由、ORM、迁移、测试 |
| 认证与安全 | Django 内置 User、PBKDF2 密码哈希、HttpOnly Session Cookie、CSRF；环境变量注入 SECRET_KEY，DEBUG 默认关闭 |
| 数据库 | SQLite；应用 accounts、dishes、orders；迁移由 Django 管理 |
| 前端 | Vue 3.5.48、Vue Router 4.6.5、Axios 1.22.0、Vite 6.4.6、@vitejs/plugin-vue 5.2.4、原生 CSS |
| 部署演示 | GitHub Pages 只读静态前端；GitHub Actions Node 20 执行 npm ci 与 Vite build 后上传 Pages 产物 |
| 依赖 | 后端仅 Django 及传递依赖（asgiref、sqlparse、tzdata）；前端依赖与锁文件见 package.json / package-lock.json |

计划稿中的 MySQL、DRF、SimpleJWT、Redis、Docker、真实支付等**没有**采用或实现。

## 🗂 目录结构

```text
takeaway-system/
├── backend/                    # Django 工程（唯一后端入口）
│   ├── apps/accounts/         # 注册/登录/退出/me/CSRF、用户管理、统计
│   ├── apps/dishes/           # 分类、标签、菜品、管理 CRUD、seed_demo
│   ├── apps/orders/           # 订单/明细、服务端计价、状态机
│   ├── takeaway_backend/      # settings、urls、统一响应/异常处理
│   └── requirements.txt
├── frontend/                   # Vue 3 用户端 + 管理后台
│   ├── src/api、composables、layouts、views、styles、config
│   ├── package.json / package-lock.json
│   └── vite.config.js          # 本地 /api 代理；生产静态展示构建判定
├── docs/                       # 架构、API 契约、课程材料、部署报告
├── screenshots/GitHub项目配图/ # README 实际运行配图
├── scripts/http_smoke_test.py  # 标准库 HTTP 验收脚本
├── database/                   # 第一天演示 fixture / 数据说明（不是数据库副本）
├── .github/workflows/deploy-pages.yml
├── README.md / CHANGELOG.md / KNOWN_ISSUES.md
└── requirements.txt            # 根依赖入口
```

被忽略且不提交：`.venv/`、`node_modules/`、`dist/`、`__pycache__/`、`db.sqlite3`、日志、真实环境变量、密钥/Tokens。仓库不包含真实用户数据或可用管理员密码。

## 🚀 本地完整运行

### 1. 后端（终端 A）

需要 Python。本机实测版本为 3.15.2；建议在 `backend` 中使用独立虚拟环境。

```powershell
cd backend
python -m venv .venv
..venvScriptspython.exe -m pip install -r requirements.txt
$env:DJANGO_SECRET_KEY = [guid]::NewGuid().ToString("N")   # 仅当前终端，临时本地值；勿写入仓库
..venvScriptspython.exe manage.py migrate
..venvScriptspython.exe manage.py seed_demo
..venvScriptspython.exe manage.py createsuperuser      # 可选，按提示创建自己的本地管理员
..venvScriptspython.exe manage.py runserver 127.0.0.1:8000
```

- `seed_demo` 是幂等命令：将演示菜单补齐到 20 菜/3 分类/3 标签（保留已有同名菜品且不覆盖），不创建或修改用户。
- 每个新终端都需重新设置临时 `DJANGO_SECRET_KEY`；缺失时应用会明确报错而不会使用仓库内密钥。
- 健康检查：<http://127.0.0.1:8000/api/health/> → HTTP 200，`{"status":"ok","message":"Takeaway System Backend Running"}`。

### 2. 前端（终端 B）

需要 Node.js 与 npm。本机实际以 Node v24.22.3 使用相同 Vite 源码构建；CI 线上使用 Node 20 执行 `npm ci`。

```powershell
cd frontend
npm ci
npm run dev
```

访问 <http://127.0.0.1:5173>。开发/预览服务器把同源 `/api` 代理到 `http://127.0.0.1:8000`。管理入口：<http://127.0.0.1:5173/admin/login>。请使用通过 `createsuperuser` 在本机创建的管理员，文档与脚本不提供真实可用密码。

### 3. 构建与静态展示模式

```powershell
cd frontend
npm run build                         # 默认走真实 /api，与本地后端联调
npm run preview                       # 预览本地生产构建
```

GitHub Actions 使用以下环境构建只读展示：`VITE_STATIC_DEMO=true`、`VITE_BASE_PATH=/takeaway-system/`、`VITE_ROUTER_MODE=hash`。此模式不发送 API 请求，输入与登录/后台入口被禁用，购物车只写入/读取浏览器 `localStorage` 并明确“不可下单”；它不会改变本地默认模式。

## 🔐 API 与数据规则

- 统一业务前缀 `/api/v1/`；成功 `{"code":0,"message":"ok","data":...}`，失败 `{"code":...,"message":...,"errors":...}`；`/api/health/` 保留第一天裸 JSON 格式。
- 认证：`/api/v1/auth/csrf/`、`register/`、`login/`、`logout/`、`me/`。写请求需 `X-CSRFToken` 并由 Vite/Axios 自动处理；密码哈希保存，浏览器不保存密码或 Token。
- 目录：公开 GET `/api/v1/dishes/`、`/dishes/<id>/`、`/categories/`、`/tags/`；管理写接口在 `/api/v1/admin/`，服务端验活跃 staff/superuser。
- 订单：`/api/v1/orders/`（当前用户）、`/<id>/cancel/`、`/<id>/confirm/`；管理员订单动作 `/api/v1/admin/orders/<id>/accept|deliver|complete|cancel/`。
- 实际订单状态只有 `pending → accepted → delivering → completed`，`pending` 或管理员可按规定取消为 `cancelled`。不存在“待支付/已支付”或真实支付/退款。

完整字段、参数、返回与错误码见 [docs/API_CONTRACT.md](docs/API_CONTRACT.md)；架构决策见 [docs/TECHNICAL_DECISIONS.md](docs/TECHNICAL_DECISIONS.md) 与 [docs/FINAL_ARCHITECTURE.md](docs/FINAL_ARCHITECTURE.md)。

## ✅ 验证结果（2026-12-22 实际执行）

| 检查 | 实际结果 |
| --- | --- |
| `manage.py check` / `makemigrations --check --dry-run` / `pip check` | 退出码 0；无问题、无迁移漂移、无破损依赖 |
| Django 自动测试 `accounts + dishes + orders` | **85 项，OK，22.598s**（accounts 27、dishes 37、orders 21） |
| 真实 HTTP 验收 `scripts/http_smoke_test.py` | **139 PASS / 0 FAIL**，退出码 0；认证/CSRF/权限/目录/服务端计价/快照/归属/订单状态机 |
| Vite 生产构建 | 123 modules transformed，exit 0；本地真实 API 模式与静态只读模式分别验证 |
| 真实 Chrome 流程 | 首页→列表→详情→购物车→注册→登录→下单→管理员接单/配送/完成→用户看到已完成；普通用户被后台拒绝；分类/标签/菜品实际新增编辑成功 |
| GitHub Pages 线上验收 | 见 [docs/GITHUB_DEPLOYMENT_REPORT.md](docs/GITHUB_DEPLOYMENT_REPORT.md)（部署地址、Actions 结果、线上浏览器实测与能力边界） |

自动化测试与本地浏览器验收不能替代生产环境安全、并发、压测或真实支付认证；本项目未对这些作出通过声明。

## ⚠️ 已知限制

- 不含真实支付/退款/发票/库存/销量/优惠券/评论评分/地址簿/图片上传/邮件或短信验证/审计日志/限流。
- 没有服务端幂等键；重复点击或网络重试可能生成两笔合法订单，前端禁点不是幂等保证。
- SQLite + Django 开发服务器 + Vite 仅适合本地课程演示，不是生产部署方案；线上 GitHub Pages 不连接 Django，不能注册、下单或管理。
- 免费第三方后端未实际部署：账号/付款方式与持久化限制见部署报告。线上演示只含种子快照，不是实时数据库。

## 📚 项目文档

- [课程材料与文档索引](docs/README.md)
- [GitHub 更新说明](docs/GITHUB_UPDATE_NOTES.md)：相对此前 GitHub 项目的功能、模型、接口与文件变化
- [GitHub Desktop 上传指南](docs/GITHUB_DESKTOP_UPLOAD_GUIDE.md)：面向后续维护者的图形界面流程（本次自动部署不依赖手工操作）
- [GitHub 部署与验收报告](docs/GITHUB_DEPLOYMENT_REPORT.md)：Pages 实际地址、运行结果、免费 Django 后端评估与限制
- [CHANGELOG.md](CHANGELOG.md) · [KNOWN_ISSUES.md](KNOWN_ISSUES.md)

## 👥 团队与分工（公开化名）

| 成员（公开化名） | 职责 |
| --- | --- |
| 岑远 | 项目负责人：架构、数据库与订单模型、认证权限、统一 API、整合与验收 |
| 祁宁 | 后端开发：菜品、分类、标签模型与接口 |
| 裴安 | 前端开发：Vue 3 用户端与后台管理页面、交互与样式原型 |
| 阮清 | 项目文档：需求、测试用例、会议与进度、课程材料整理 |

本仓库用于课程学习。原始组员交付与历史已保留在 Git 历史/归档中；公开正文采用化名。
