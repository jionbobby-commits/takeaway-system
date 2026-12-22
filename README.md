# 基于 Python + Django 的外卖点餐系统

> 高校课程设计 · 截至第二天（2026-12-22）的公开工程状态。

这是一个面向校园外卖场景的点餐系统课程设计。工程已经具备**可运行的 Django 后端、注册登录、会话与权限控制、菜品/分类查询和管理员维护接口**；前端首页仍是独立的 Vue Mock，订单等核心业务尚未开发。**这不是已经完成或上线的外卖系统。**

> 公开文档使用团队化名；实际文件名、目录名和链接目标保留原名。第一天资料和归档在 `team-deliverables/` 中保留，供追溯。

## 一、项目用途与背景

- 项目名称：基于 Python + Django 的外卖点餐系统。
- 用途：作为高校课程设计，按需求分析、数据与接口设计、前后端实现、测试验收、文档答辩完成课程项目。
- 当前阶段：第二天后端基础能力。主后端入口只有 `backend/`；成员第一天的独立工程仅作归档参考，不是运行入口。
- 本地优先：校园网此前不能稳定访问 GitHub；本地开发与测试不依赖部署。公开仓库：<https://github.com/jionbobby-commits/takeaway-system>。

## 二、团队成员与职责

| 公开化名 | 角色 | 负责范围 |
| --- | --- | --- |
| 岑远 | 项目负责人、后端架构与数据库 | 主工程、认证与权限、统一响应、整合评审、文档 |
| 祁宁 | 后端开发 | 菜品/分类模型、查询与业务接口、标签与菜品扩展 |
| 阮清 | 项目文档 | 需求与计划、测试文档、验收记录、版本说明 |
| 裴安 | 前端开发 | Vue 页面、请求适配、购物车、前后端联调 |

## 三、技术栈：计划与实际

| 范围 | 计划稿中的设想 | 当前仓库已核实的实际实现 |
| --- | --- | --- |
| Python / Django | Python 3.11、Django 4.2 LTS、DRF、SimpleJWT | Python 3.15.2、Django 6.1.4；原生 Django 视图、`JsonResponse`、内置认证与 Session，无 DRF/JWT |
| 数据库 | MySQL 8.0 | SQLite；实际迁移 `auth`、`sessions`、`dishes.0001_initial` 等；未引入 MySQL |
| 后端依赖 | 较多扩展 | 仅 `Django`、`asgiref`、`sqlparse`、`tzdata` 四项，见 [requirements.txt](backend/requirements.txt) |
| 前端 | Vue 3、Vite、Router、Pinia、Axios、Element Plus | 仓库已有 Vue 3、Vite 6、Vue Router、Axios、原生 CSS；没有 Pinia/Element Plus。首页继续使用本地 Mock，未接入后端 |
| 前端运行环境 | Node 20 | 作者曾在自己的 Node v22 环境自测；**本次 Windows 环境未找到 node/npm，前端未由本机复跑** |
| 其它 | — | 未使用 Redis、Docker、CORS 扩展、第三方认证扩展；没有生产部署 |

计划稿保存在 `team-deliverables/` 与 `docs/requirements/` 入口中，属于计划，不等于已实现。

## 四、截至第二天的真实进度

### 已完成并有实际证据

- **认证**：`POST /api/v1/auth/register/`、`POST /api/v1/auth/login/`、`POST /api/v1/auth/logout/`、`GET /api/v1/auth/me/` 与 `GET /api/v1/auth/csrf/`。使用 Django 内置 User 和 PBKDF2 密码哈希；注册不会自动登录，也不会接受客户端注入的管理员标志。
- **会话与 CSRF**：登录建立 Session；退出后旧 Session Cookie 重放失败；认证写请求受 CSRF 保护，缺失/错误返回统一 JSON 403/40301。
- **权限**：公开只读菜品与分类无需登录；未登录访问管理接口 401，普通用户 403，只有启用中的 `is_staff` 或 `is_superuser` 才是管理员；管理员写操作仍要 CSRF。
- **菜品与分类整合**：祁宁的 `Category`、`Dish` 模型和 `0001_initial` 已进入主工程 `backend/apps/dishes/`；未改领域字段。公开查询支持分页、分类/名称关键字/可售状态筛选、价格排序；管理员可查、增、改、删分类与菜品并做字段校验。
- **统一 API**：业务路径 `/api/v1/`、snake_case 字段、金额两位小数字符串、UTC `Z` 时间、统一成功/错误结构与 JSON 404/405/500；`/api/health/` 保留第一天的裸 JSON 例外。
- **安全配置**：`SECRET_KEY` 只从环境变量读取；`DEBUG` 默认关闭，只有显式设置 `DJANGO_DEBUG=true` 才开启；`db.sqlite3`、`.venv/`、缓存、日志、`.env` 不入库。
- **实际验证**：模型/视图自动测试 41 项全部通过；对真实启动的 `127.0.0.1:8000` 通过 TCP 做了 106 项 HTTP 断言（86 个请求）全部通过；另做了真实迁移、密码哈希/角色标志核对与清理。详见 [第二天测试记录](docs/testing/第二天测试记录.md)。

### 尚未完成或尚未验证

- **订单、订单项、订单状态流转、幂等下单、评论、支付、退款、配送、库存/销量等业务尚未实现**；[订单模型评审](docs/database/第二天订单模型评审.md) 只是下一步设计建议，没有生成 `apps.orders`、没有订单迁移。
- **标签（Tag）尚未实现**：当前只有分类 `Category`，没有标签模型、标签筛选或标签管理接口，也没有在此之前声称已有标签被升级。
- 前端仍是 Mock：使用旧路径/旧字段，不是已联调；Windows 当前无 Node/npm，无浏览器端 E2E 证据。
- 没有限流、登录失败锁定、找回密码、邮箱验证、第三方登录、审计日志、生产 HTTPS/密钥轮换和容量测试；当前只是本地课程设计后端。
- 第二天分支尚未合并进 `main`；`main` 保留第一天和化名修订的历史基线，合并/验收由用户决定。
- 没有团队正式验收，也不声称已部署上线。

## 五、目录结构（主要文件）

```text
takeaway-system/
├── README.md
├── .gitignore                  # 忽略虚拟环境、SQLite、缓存、日志、真实环境密钥等
├── backend/
│   ├── manage.py
│   ├── requirements.txt        # 4 个固定版本依赖；无 DRF/JWT
│   ├── .venv/                  # 本地虚拟环境（已创建，Git 忽略）
│   ├── db.sqlite3              # 本地已迁移数据库（Git 忽略；不含测试账号）
│   ├── takeaway_backend/       # settings、路由、统一响应/异常/CSRF/认证权限助手
│   └── apps/
│       ├── accounts/           # 注册、登录、退出、me、csrf；17 项测试
│       └── dishes/             # 第一日菜品模型和迁移 + 公开查询/管理 CRUD；24 项测试
├── frontend/                   # 裴安 Vue 3 + Vite 首页 Mock（未改造、未联调）
├── docs/
│   ├── api-design/第二天统一接口文档.md
│   ├── database/第二天订单模型评审.md
│   ├── testing/第二天测试记录.md
│   ├── 第二天交付总结与第三天建议.md
│   └── ...                     # 第一天协作规范、需求入口、历史报告
├── database/                   # 第一天演示 fixture 与数据说明
├── team-deliverables/          # 第一日成员归档（只读参考；不当作运行入口）
└── day1-summary.md             # 第一日成果索引
```

公开仓库不包含虚拟环境、数据库、缓存或密钥。上面的 `backend/.venv/` 和 `backend/db.sqlite3` 是本次在本机实际创建/迁移的本地开发文件，已被忽略，不会提交。

## 六、手动启动（已在本机验证的步骤）

### 1. 进入后端目录

```powershell
cd takeaway-system\backend
```

本机第二天已创建 `backend/.venv` 并安装四项依赖，通常可跳过首次安装。若换电脑或重新克隆，先在 `backend` 中执行：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

若默认软件源网络慢，可使用 `-i https://pypi.tuna.tsinghua.edu.cn/simple`；不要为此安装额外依赖。

### 2. 为新终端设置随机的开发密钥

```powershell
$env:DJANGO_SECRET_KEY = [guid]::NewGuid().ToString("N")
```

每个新开 PowerShell 都要设置。该随机值仅存在当前终端环境中，不要复制进 README、`.env` 公共副本或聊天记录。缺少它时 Django 会直接给出中文错误，避免悄悄使用公开密钥。

### 3. 应用数据库迁移并启动

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

浏览器或 HTTP 客户端打开：<http://127.0.0.1:8000/api/health/>。应得到 HTTP 200、`application/json` 和：

```json
{"status":"ok","message":"Takeaway System Backend Running"}
```

健康检查保持第一天格式（没有 `code/data` 包装）。业务只读接口可试：<http://127.0.0.1:8000/api/v1/dishes/>（空库返回 `data.items=[]`）和 <http://127.0.0.1:8000/api/v1/categories/>。停止服务按 `Ctrl+C`。

### 4. 管理员账号

仓库不包含任何默认账号、密码、Token 或真实用户。注册接口只能创建普通用户；需要管理员时由本机管理员初始化（例如内置命令 `createsuperuser`，按提示输入自己的用户名和密码）。管理员登录后使用 `/api/v1/admin/` 写接口。完整的接口、Session 与 CSRF 流程见 [第二天统一接口文档](docs/api-design/第二天统一接口文档.md)。

前端仍为 Mock，本机没有 Node/npm，不能把 `npm run dev` 写成今天已实测。此前的作者自测记录只说明归档页面当时可运行；接入后端前必须由裴安在可用的 Node 环境重新安装/构建并实际联调。

## 七、关键文档与证据

- [第二天统一接口文档](docs/api-design/第二天统一接口文档.md)：已实现端点、请求/响应字段、错误码、Cookie/CSRF、权限矩阵和前端待改项。
- [第二天测试记录](docs/testing/第二天测试记录.md)：区分静态检查、Django 自动测试、真实 TCP HTTP 验收和尚未覆盖的范围。
- [第二天订单模型评审](docs/database/第二天订单模型评审.md)：基于计划稿的领域模型/状态机/权限/快照/幂等建议，全部是提案，不改当前模型。
- [第二天交付总结与第三天建议](docs/第二天交付总结与第三天建议.md)：按角色安排、验收标准、未完成与下一步学习路线。
- [docs 索引](docs/README.md)、[第一天成果索引](day1-summary.md)：旧方案和归档均标明历史性质。

## 八、安全与协作提醒

- 不提交 `DATABASE` 文件、`.venv`、`node_modules`、`__pycache__`、日志、编辑器缓存、`.env` 或真实凭据；保留 `requirements.txt` 与前端锁文件。
- 公开文档正文和历史不写实名；真实文件名、目录按要求保留，不在正文重复原姓名。
- API 写操作必须经过 CSRF；管理员权限必须在服务端检查，不能靠隐藏按钮。前端仅把 `code=0` 当业务成功，不能只看 HTTP 200。
- 这是 SQLite + Django 开发服务器的课程项目基线，不是生产加固方案。
