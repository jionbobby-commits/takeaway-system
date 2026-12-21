# 基于 Python + Django 的外卖点餐系统

> 高校课程设计团队项目 · 第一天（2026-12-21）成果公开整理版

这是一个面向校园外卖场景的点餐系统课程设计。第一天完成了项目骨架、需求与进度资料、独立的菜品后端和独立的 Vue 前端首页 Mock。**当前是可以继续开发的起点，不是已经完整可用的外卖系统。**

## 一、项目用途与课程背景

- 项目名称：基于 Python + Django 的外卖点餐系统。
- 用途：作为高校课程设计，按照“需求 → 数据库与接口 → 前后端开发 → 联调测试 → 文档与答辩”的阶段完成一个外卖点餐系统。
- 当前阶段：第一天基础搭建。公开仓库保留四位成员的有效交付，并把负责人主工程作为后续后端整合主工程。不同成员的独立工程仍可在 team-deliverables/ 中查看。
- 协作方式：校园网暂不能正常访问 GitHub，第一天先在本地开发；本仓库是对第一天成果的公开整理，**不表示已建立日常远程协作流程，也没有执行任何部署。**

## 二、团队成员与职责

| 成员 | 主要职责 | 第一天成果 |
| --- | --- | --- |
| 张文博 | 项目负责人，后端架构、数据库设计和核心开发 | Django 主工程骨架、健康检查 API、README、协作规范、工作总结、学习记录 |
| 邵国晖 | 后端开发 | 独立 Django 菜品模块：分类/菜品模型、3 个只读接口、6 项测试、接口文档、演示数据 |
| 吕典 | 项目文档 | 需求分析、功能模块、分工表、五天进度计划、第一日计划、记录模板、技术选型共 7 份 DOCX |
| 郭成祖 | 前端开发 | Vue 3 + Vite 项目、首页分类/搜索/排序/购物车 Mock、2 张页面截图、前端与接口说明、原始 ZIP |

## 三、技术栈：计划与实际分开看

| 范围 | 计划（来自吕典《07 技术选型》等计划稿，待评审） | 第一天实际文件与运行验证 |
| --- | --- | --- |
| 后端框架 | Django 4.2 LTS + Django REST Framework + SimpleJWT | 负责人主工程与邵模块均用 Django 6.1.4 原生视图和 JsonResponse；未安装 DRF/JWT；邵模块是独立工程 |
| Python | 计划 3.11 | 本机第一天建置和验证使用 Python 3.15.2 |
| 数据库 | 计划 MySQL 8.0 | 目前 SQLite；主工程仅 Django 内置表，邵模块演示库仅 2 个分类、3 个菜品，无用户数据 |
| 前端 | 计划 Vue 3 + Vite + Router + Pinia + Axios + Element Plus | 实际有 Vue、Vite、Vue Router、Axios、原生 CSS；锁文件无 Pinia/Element Plus/测试框架 |
| 运行环境 | 计划 Node 20 | 郭成祖在自己原环境自报 Node v22.23.4 / npm 10.9.9 下测试；**当前 Windows 本机未找到 node/npm，未复跑前端** |

> 计划文档里列出的技术不等于已实现。第二天需由团队确认是否冻结到已验证的最小实际栈；统一建议见 docs/第二天开发整合方案.md。

## 四、目前实际完成与未完成

### 已完成 / 有交付

- 负责人主工程能执行 Django 系统检查、内置迁移，并有 GET /api/health/；公开副本经隔离副本重跑服务，HTTP 200，JSON 内容正确。
- 邵国晖独立后端提供分类列表、菜品列表、菜品详情三个只读接口；源码与测试在团队原环境/隔离副本中运行过，6 项测试通过。它们目前仍使用旧格式，尚未并入负责人主工程。
- 郭成祖前端完成首页 Mock 展示与本地购物车交互，锁文件、源码、说明和截图齐全；前端仍使用 Mock，尚未接到任一 Django 后端。
- 吕典提交了 7 份计划/模板文档；属于计划稿，不是已完成系统说明书。
- 本地 Git 曾对负责人原项目做过第一次提交；公开仓库由整理后目录另行初始化，详见 day1-summary.md。

### 尚未完成 / 不应误认为完成

- 未登录、注册、用户管理、地址管理、下单、支付、订单、配送等完整业务；没有真实上线部署。
- 邵国晖菜品模块尚未合入负责人主工程；统一前缀、分页、排序、错误响应、JSON 405 等仍待实施。
- 前端未与后端联调；搜索、筛选、销量排序等目前是本地 Mock 行为，销量/评分/划线价/热销标签没有对应真实模型字段。
- 没有团队正式验收；郭成祖的截图是 Mock 阶段自测记录，不是前后端联调证明。
- 7 份计划文档中技术版本与第一天实际环境不一致，待负责人和教师确认后修订。

## 五、目录结构

~~~~text
takeaway-system/
├── README.md                         # 本文件：入口、团队、实际状态
├── .gitignore                        # 忽略虚拟环境、缓存、数据库、密钥与构建产物
├── backend/                          # 负责人主工程（后续后端整合主线）
│   ├── manage.py
│   ├── requirements.txt              # Django 6.1.4 等 4 项
│   └── takeaway_backend/             # 设置、路由、WSGI/ASGI、health 视图
├── frontend/                         # 郭成祖 Vue 项目（文件已归位，仍是 Mock）
│   ├── package.json / package-lock.json
│   ├── src/                          # api、mock、components、views、router 等
│   ├── docs/、screenshots/、README.md
├── docs/
│   ├── requirements/                 # 第一天原始需求等 DOCX 的收件入口（文件在 team-deliverables/吕典）
│   ├── api-design/                   # 建议的统一 API 契约（草案，未实施）
│   ├── database/                     # 数据库与演示数据说明
│   ├── team/开发协作规范.md           # 负责人第一天协作规范
│   └── daily-reports/                # 四位成员今日总结/记录（公开副本已脱敏）
├── database/
│   ├── README.md
│   └── day1-demo-data.json           # 邵演示库只读导出的 Django fixture，未自动载入
├── team-deliverables/
│   ├── 邵国晖/backend/               # 独立后端全量源文件（已做密钥脱敏）
│   ├── 郭成祖/                       # 原始前端说明与 ZIP
│   └── 吕典/                         # 7 份原始 DOCX
└── day1-summary.md                   # 第一天成果索引与验证证据边界
~~~~

## 六、启动方法（只列已确认范围）

### 1. 后端：首次准备（公开仓库不包含 .venv）

从仓库根目录打开 PowerShell：

~~~powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
~~~

本机第一天原项目已建好虚拟环境并安装依赖；上面的重建步骤可用于新克隆目录。README 不包含本机个人路径。依赖镜像等环境细节见邵/负责人的原始记录。

### 2. 后端：启动主工程并访问健康接口

公开副本的两个 settings.py 均已去掉写死的开发 SECRET_KEY，必须由本机环境提供随机值。每次新开 PowerShell 都要先设置；不要把真实值提交或写入 README。

~~~powershell
cd backend
$env:DJANGO_SECRET_KEY = [guid]::NewGuid().ToString("N")
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
~~~

浏览器访问：http://127.0.0.1:8000/api/health/

预期 HTTP 200、Content-Type: application/json，JSON 语义为：

~~~json
{"status":"ok","message":"Takeaway System Backend Running"}
~~~

实际 HTTP 响应冒号后带空格，JSON 解析后的字段和值完全一致即可。停止服务在终端按 Ctrl+C。当前主工程还没有菜品路由；重启后开发服务器自动重载，本记录以 --noreload 隔离验证。

说明：以上命令的有效性依据——第一天原工程已实测建环境、Django check/migrate、runserver；公开副本在隔离副本用已建虚拟环境实测 check、migrate、runserver 与健康接口。设置随机环境变量后运行也已实测。

### 3. 前端：目前只能按作者自测记录参考

~~~powershell
cd frontend
npm install
npm run dev
~~~

- 这几条是 package.json 脚本及郭成祖原环境已执行过的命令；**本 Windows 本机没有 Node/npm，尚未本地复跑，不是第二天已联调成功。**
- 作者自报原环境 Node v22.23.4 / npm 10.9.9：安装成功、build 成功、dev 页面用 Mock 展示。默认 .env.development 的 VITE_USE_MOCK=true。
- 第二天需经允许安装/配置 Node 后复测 npm ci 与 npm run build/dev，再改 Vite 代理接入后端。不要误把 package-lock 中版本静态满足 engines 当作实际运行验证。

### 4. 邵国晖独立工程（归档参考）

入口在 team-deliverables/邵国晖/backend/。它使用自己的 config 设置和独立 SQLite；不应当作主工程入口，也不是第二天整合后的目标入口。公开副本同样需要先设置 DJANGO_SECRET_KEY；原演示库没有上传，公开种子仅 database/day1-demo-data.json。

归档没有自带 .venv、db 或测试结果文件。第一天原作者/审核者在已有 Django 6.1.4 环境的隔离副本上实际运行过它的 6 项测试；这不等于读者直接双击即可运行。需要重跑时，请由负责人按主工程相同的 Python 3.15.2/Django 6.1.4 依赖为其准备独立环境，确认测试命令与路径后再记录；不要把主工程 .venv 提交进归档。

## 七、第一天交付情况与公开保存说明

- 原始组员交付在项目总目录的原始成员目录及“21-21 第一天任务”保留；本仓库是从中整理出的新目录，不覆盖原交付，未把组员不同 Django 工程混成一个可运行工程。详见 [第一天成果索引](day1-summary.md)。
- 本仓库不包含 .venv、node_modules、__pycache__、.pytest_cache、编辑器缓存、日志、构建产物或 SQLite 数据库。requirements.txt、package.json、package-lock.json 保留。
- 安全处理：负责人与邵国晖 settings.py 的公开副本已把原开发 SECRET_KEY 改为仅从环境变量读取；原值没有写入本仓库。负责人总结里的本机绝对路径/Git 个人信息、郭成祖记录里的原环境工作路径已脱敏；原始文件/原始 ZIP 未改。公开副本也因此与归档原件有少量内容差异。
- 邵国晖原 db.sqlite3 经只读核对只有 2 个分类、3 个菜品，无认证用户/会话数据；原库不上传，仅保留无个人数据的导出种子 database/day1-demo-data.json。负责人原 db 只有内置表，同样不上传。
- GitHub 远端、提交哈希、最终同步与远程文件计数等，须以发布后的 GitHub Desktop 与浏览器实际结果为准；本文件不预写成功结论。

## 八、第二天从哪里继续

先由负责人确认 docs/第二天开发整合方案.md 的待确认项，再冻结精简契约，依次合并邵的菜品 app → 让郭用 Vite 代理接真实接口 → 联合测试与更新文档。第二天不建议同时启动完整用户/订单/支付系统。
