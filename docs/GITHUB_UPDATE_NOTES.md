# GitHub 更新说明

本次更新把一个“已整合的完整全栈课程项目 + 可公开访问的只读前端展示”发布到公开仓库 `jionbobby-commits/takeaway-system` 的 `main`。线上静态演示地址：**https://jionbobby-commits.github.io/takeaway-system/**。

> 2026-12-23 状态更新：演示菜单已从 5 道扩充为 20 道，并重新生成只读静态快照；下文保留上一轮发布时记录，最新变化见 CHANGELOG 与最新提交。

> 更新前 `main` 基线：`a134ce8a8432ccaf0ad3be2ddfefd4059df243bb`。Git 历史未重写，本次为在其上的正常新提交。公开内容使用团队化名；课程实验报告、原始组员归档和任何数据库/密钥不在公开树中。

## 1. 功能变化（相对更新前）

| 范围 | 当前已提交、已可运行的能力 |
| --- | --- |
| 账户与会话 | 注册、登录、退出、`me`、CSRF Cookie；密码 PBKDF2 哈希；Session Cookie 登录态，不把密码/Token 放 localStorage |
| 角色权限 | 活跃普通用户与管理员区分；管理员必须为活跃 staff 或 superuser；后台 API 服务端校验，普通用户访问返回 403 |
| 菜品目录 | 公开列表、详情、分类与标签；搜索、筛选、排序、分页；管理员菜品/分类/标签真实 CRUD |
| 标签 | `Tag` 模型、`Dish.tags` 多对多、标签 0002 迁移、公开/管理 API、关联计数与删除后的关系清理 |
| 订单 | 创建、本人列表/详情、取消待接单、配送中确认收货；管理员接单/配送/完成/取消；服务端 Decimal 计价、价格/名称快照、所有者隔离 |
| 管理后台 | 数据总览、菜品、分类、标签、订单、用户管理与启停；真实 Axios 请求，不是静态空按钮 |
| 前端展示 | Vue 3 用户端与管理端；GitHub Pages 只读模式：静态种子菜单、筛选/排序/搜索、详情、本机预览购物车，禁用并说明需要 Django 的操作 |

## 2. 后端改动

- 保留 `accounts`、`dishes` 并新增 `orders`；`settings.py` 注册三应用与统一 API 中间件。
- 新增 `takeaway_backend/api.py`、`middleware.py`、统一错误视图/路由兜底：业务成功/失败信封、401/403/404/405/409/500 的 JSON 化、异常脱敏。
- 新增认证、管理用户、目录与订单视图/路由/服务端校验；写操作保持 CSRF。
- 数据模型新增 `Tag`、`Dish.tags`（迁移 `dishes/0002_tag_dish_tags.py`）与 `Order` / `OrderItem`（迁移 `orders/0001_initial.py`）。
- `Order` 保存订单号、用户、五种状态、总额、收货信息、各状态时间；`OrderItem` 保存名称、单价、数量、小计快照并约束同一订单同一菜品一次。
- 价格来自服务端当前菜品，按数量用 Decimal 计算并量化分位；修改菜品不改变历史订单快照。
- 删除被引用菜品返回 409；分类被删除时菜品分类置空但保留；标签被删除时只解除多对多关系并保留菜品。
- 增加演示数据命令 `python manage.py seed_demo`：幂等建立 5 道菜、3 个分类、3 个标签；不创建用户。

## 3. API 变化

| 组 | 路径（均以 `/api/v1/` 开头） |
| --- | --- |
| 认证 | `auth/csrf/`、`auth/register/`、`auth/login/`、`auth/logout/`、`auth/me/` |
| 公开只读 | `dishes/`、`dishes/<id>/`、`categories/`、`tags/` |
| 用户订单 | `orders/`（GET/POST）、`orders/<id>/`、`orders/<id>/cancel/`、`orders/<id>/confirm/` |
| 管理目录 | `admin/dishes/`、`admin/categories/`、`admin/tags/` 及各自 `<id>/` |
| 管理订单/用户/统计 | `admin/orders/` 及动作、`admin/users/`、`admin/stats/` |

`GET /api/health/` 保持第一天约定的裸 JSON，不套统一信封。完整字段、错误码与前后版本兼容注意见 [API_CONTRACT.md](API_CONTRACT.md)。

## 4. 前端改动与重要修复

- 用户页面：首页、菜品列表、详情、购物车、注册、登录、个人中心、确认订单、订单详情、我的订单。
- 管理页面：管理员登录、AdminLayout、数据总览、菜品（含新增/编辑/下拉/标签多选）、分类、标签、订单与用户管理。
- 统一请求层：Cookie 凭证、`X-CSRFToken`、解析统一信封、401 清理缓存、可读错误提示；线上静态模式在发请求前拒绝伪 API 调用。
- 已修复实际运行发现的问题：未知 API 的 HTML 404、后台布局缺少 imports 导致空白、订单按钮被样式覆盖为白字白底、操作成功提示被刷新清掉、橙汁图标映射、取消后仍显示下单成功横幅、窄屏手机导航横向溢出。

## 5. 新增/修改/删除的文件（首轮集成提交 `55896ae3` 的准确范围）

首轮从基线新写入 **71 个、修改 32 个、删除 23 个路径**，保留 `.gitattributes` 与既有 `team-deliverables/`。汇总范围如下：

| 类型 | 路径范围 |
| --- | --- |
| 新增 | `.github/workflows/deploy-pages.yml`；`backend/apps/orders/**`；`backend/apps/dishes/management/commands/seed_demo.py` 与 0002 迁移；账户/菜品新增的 admin/testing 文件；`frontend/src/views/**` 中的认证/订单/后台页面、管理布局、前端订单 API、`config/runtime.js`、`data/staticDemoCatalog.json`、样式文件；`docs/course/**`、API/架构文档、`screenshots/GitHub项目配图/**` |
| 修改 | 根 README/CHANGELOG/KNOWN_ISSUES/requirements；后端配置、路由、统一 API、菜品视图/模型相关整合；前端入口/路由/组件/请求层/菜品 API、`package.json`、Vite 配置；原 docs 索引替换为公开索引 |
| 不再作为当前版本引用 | 旧原型占位页、旧 mock 数据、旧前端说明/截图/缓存式日志、旧第二天计划和评审草稿等 23 个路径（仍保留在 Git 历史，不等于删除原始交付） |

移动端修复为独立提交 `32258d6c`：只改 `frontend/src/styles/main.css`，增加 480px 以下的导航响应规则，使 390px 宽视口 `scrollWidth=390`、所有控件在屏内；桌面布局不受该媒体查询影响。

## 6. 测试、构建与部署证据

- Django 检查、迁移漂移检查、依赖检查均退出码 0；85 项自动测试通过（22.598s）；真实 HTTP 139 项断言通过（0 失败）；Vite 根目录构建与静态模式构建通过。
- 实际 GitHub Actions：run `51082577597`（首轮完整提交）成功完成构建+部署；run `51083604886`（移动修复 `32258d6c`）同样成功。最终线上 HTML 引用 `assets/index-Bgfr_CyL.js` 与 `assets/index-1SvLrch8.css`。
- Chrome 真实打开线上 URL：5 道快照菜显示；分类筛选→鲜榨橙汁；价格降序序列正确；搜索牛腩→番茄牛腩饭；详情 hash 路由硬刷新仍显示；本机预览购物车显示 ¥12.00 且结算按钮禁用；登录/后台表单禁用，受保护路由重定向并标 `offline=1`；除 GitHub Pages 静态资源外无 API/跨域请求。
- 390×844 移动模拟首次发现导航溢出，修复并重新部署、绕过浏览器缓存复测：`innerWidth=scrollWidth=390`、5 道菜、0 个越界元素。
- 默认本地模式重新构建并与干净本地 Django 回归：真实 `/api/v1/categories/`、`/api/v1/dishes/` 返回 200，5 道菜、无静态横幅、移动宽度无溢出。

详细报告与线上截图见 [GITHUB_DEPLOYMENT_REPORT.md](GITHUB_DEPLOYMENT_REPORT.md) 和 [screenshots/在线部署验收](../screenshots/在线部署验收/)。

## 7. 公开范围与边界

- 本次公开树不含 `backend/db.sqlite3`、虚拟环境、node_modules、构建产物、缓存、密钥、测试账号，也不上传 `实验报告/`、`screenshots/实验报告截图/`、最新组员原始 ZIP 或内部复盘。更新前公开仓库已有的 `team-deliverables/` 早期化名归档保持原样，不是本次新增。
- GitHub Pages 不能运行 Django。线上不提供真实注册、登录、订单、支付或管理后台；本地完整版仍有 SQLite 开发服务器、无真实支付/幂等键等限制，详见 [KNOWN_ISSUES.md](../KNOWN_ISSUES.md)。
- 此次发布使用 GitHub API 完成，不依赖本机 GitHub Desktop；没有把本地工作区 push 到远程。后续人工维护见 [GITHUB_DESKTOP_UPLOAD_GUIDE.md](GITHUB_DESKTOP_UPLOAD_GUIDE.md)，其中明确标为未来操作指南，未声称本次由 Desktop 执行。
