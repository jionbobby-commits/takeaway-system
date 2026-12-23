# GitHub 部署与线上验收报告

验收日期：2026-12-22（Asia/Shanghai）　仓库：公开 `jionbobby-commits/takeaway-system`　默认分支：`main`

## 1. 结论先行

- **已完成真实 GitHub 更新和 GitHub Pages 部署**：公开地址 **https://jionbobby-commits.github.io/takeaway-system/** 通过 HTTPS 返回 200，实际 Chrome 正常渲染。
- 线上是 **只读静态展示模式**，不是在线 Django 后端：可看 20 道菜快照、3 个分类与 3 个标签，可筛选/排序/搜索、看详情、在本机预览购物车；**注册、登录、下单、订单管理与管理后台不可用且界面明确禁用**，没有伪造成功或上传真实用户数据库。
- 本次实际发布通过 GitHub API（远程 Git 数据接口 + Actions + Pages）完成；**没有打开/操作 GitHub Desktop 做这些工作**，也没有改本地旧 Git 工作区。发布指南是未来人工维护步骤。
- 已检查并修复线上手机宽度溢出：390×844 初测 `innerWidth=463 / scrollWidth=463`，修复 CSS 后硬刷新实测 `innerWidth=scrollWidth=390`、越界元素 0。

> 2026-12-23 更新：演示菜单已由 5 道扩充为 20 道，并同步更新静态快照与 Pages；本节及以下数字、Actions 记录为 2026-12-22 首次发布时的可追溯记录，最新状态以仓库 CHANGELOG、新提交和 Actions 运行记录为准。

## 2. 发布版本与工作流实际结果

| 顺序 | 提交 / 操作 | 说明与结果 |
| --- | --- | --- |
| 基线 | `a134ce8a8432ccaf0ad3be2ddfefd4059df243bb` | 更新前远程 main；在其上正常新增，不改写历史、不 force push |
| 首次集成 | `55896ae3e63b233b1026e1bcd1040a69a133500d` | `feat: deliver integrated takeaway system with GitHub Pages showcase`；71 新增、32 修改、23 移除旧入口；写入静态模式、文档、配图、部署 workflow |
| 实际部署 1 | Actions run [51082577597](https://github.com/jionbobby-commits/takeaway-system/actions/runs/51082577597) | `build` 与 `deploy` 均 success；安装锁文件依赖、静态构建、上传/部署 Pages 全部成功 |
| 移动端修复 | `32258d6c2aa3e770d22859795a7be28934a5ca96` | `fix(frontend): prevent mobile header overflow on narrow screens`；仅修改 `frontend/src/styles/main.css` 的 ≤480px 规则 |
| 实际部署 2 | Actions run [51083604886](https://github.com/jionbobby-commits/takeaway-system/actions/runs/51083604886) | 再次 build + deploy success；公开 HTML 引用 `assets/index-Bgfr_CyL.js`、`assets/index-1SvLrch8.css`；下文线上检查均在此构建上 |

GitHub Pages API 的 `build_type=workflow` 已实际启用；此后的文档同步提交不改前端构建内容。远程最终 HEAD 可用 GitHub API/网页核对；行动历史与检查机器可读记录见 [online-browser-checks.json](deployment-evidence/online-browser-checks.json)。

## 3. 静态只读模式如何实现

- `frontend/src/config/runtime.js`：`STATIC_DEMO` 仅由**构建时** `VITE_STATIC_DEMO=true` 开启；默认本地/普通构建为 false。静态写操作在发请求前拒绝，错误 code 为 `STATIC_DEMO`、status 503，不会偷偷调用本地或线上 API。
- `frontend/src/data/staticDemoCatalog.json`：由本地种子演示数据库导出 20 菜/3 分类/3 标签快照（含描述、价格两位字符串、真实标签关系）；不包含任何用户、订单、会话、管理员、哈希、密码、SQLite 文件或密钥。
- `frontend/src/api/dish.js`：静态模式只用菜单快照做分类/标签/关键词筛选、排序、分页、详情；不存在返回 404 语义。默认本地模式继续调用真实 Django `/api/v1/`。
- `frontend/src/App.vue`、Home/Detail/Cart/TopNav/Auth 等：顶部黄色“只读静态展示”横幅；首页/详情/购物车说明静态性质；隐藏订单/我的入口；“只读展示”徽标；登录/注册/管理员按钮 disabled 并展示原因。
- 配置通过 Vite 环境变量：`VITE_STATIC_DEMO=true`、`VITE_BASE_PATH=/takeaway-system/`、`VITE_ROUTER_MODE=hash`。使用 hash 路由使 `#/dish/<id>` 等子路由可直接刷新，不请求服务器端路由；静态资源按仓库子路径加载。

### GitHub Actions workflow

新文件 `.github/workflows/deploy-pages.yml`：push `main` 或手动触发；最小权限 `contents: read`、`pages: write`、`id-token: write`；并发组 pages；官方 actions：`actions/checkout@v7`、`actions/setup-node@v7`（Node 20，npm 缓存）、`actions/configure-pages@v6`；在 `frontend` 用现有 `package.json`/`package-lock.json` 执行 `npm ci` 与 `npm run build`；`actions/upload-pages-artifact@v5` 上传 `frontend/dist`；`actions/deploy-pages@v5` 部署。两次 run 的 checkout、Node 设置、npm ci、构建、上传、部署步骤实际成功。

注意：本机原先 PATH 没有 npm，本次本地回归使用已有 Node 24.22.3 与现有锁定依赖运行 Vite；真实 GitHub Actions 使用 Node 20 + npm ci，是独立于本机的实际云端构建证据。

## 4. 真实 Chrome 线上验收

测试方式：Chrome 真实访问公网 `https://jionbobby-commits.github.io/takeaway-system/`，通过 DevTools Protocol 执行点击/输入/刷新并读取实际 DOM、localStorage、网络响应；桌面主视口 1440×1000，移动视口 390×844（移动模拟）。不是读取 HTML 源码猜测结果。

| 检查 | 实际结果 |
| --- | --- |
| 首页公网加载 | HTTP 200；标题“外卖点餐系统”；5 张菜品卡：南瓜小米粥、鲜榨橙汁、时蔬豆腐饭、香煎鸡腿饭、番茄牛腩饭；顶部静态横幅实际可见 |
| 子路径资源 | 同源 GitHub Pages 的 `/takeaway-system/`、`assets/index-Bgfr_CyL.js`、`assets/index-1SvLrch8.css`、`images/logo.svg` 均 200；无 JS 异常 |
| 分类筛选 | 实际点击“饮品小食”后菜品仅剩 `["鲜榨橙汁"]`，数量提示 1 |
| 价格降序 | 点击“价格↓”得到 `["番茄牛腩饭","香煎鸡腿饭","时蔬豆腐饭","鲜榨橙汁","南瓜小米粥"]`，与快照价格一致 |
| 关键词搜索 | 输入“牛腩”后仅 `["番茄牛腩饭"]` |
| 详情/hash 刷新 | 从首页卡片进入 `#/dish/1`，硬刷新后仍显示番茄牛腩饭、¥24.80、主食套餐/招牌，只读说明可见；无 404 或登录跳转 |
| 本机预览购物车 | 详情加南瓜小米粥 2 份→`#/cart` 显示商品件数 2、参考金额/合计 ¥12.00；localStorage 仅本机购物车数组；按钮 disabled 文“静态展示 · 不可下单”；再次点击不出现订单弹窗、hash 不变、无新请求 |
| 登录/管理员入口 | 直接打开 `#/login`、`#/admin/login`：两个输入均 disabled，仅一个 disabled 按钮“静态展示 · 登录不可用”/“静态展示 · 后台不可用”；提示不发送请求、不写入登录态、无线上账号或后台 |
| 受保护路由 | 打开 `#/orders` 重定向 `#/login?redirect=/orders&offline=1`；打开 `#/admin` 重定向 `#/admin/login?redirect=/admin&offline=1`；均显示静态不可用说明，无新网络请求 |
| 网络边界 | 首页及交互只请求 github.io 下静态文件；没有 `/api/` 或任何跨域/第三方 API 请求；清空 localStorage 不涉及账号（账号从未存过） |
| 移动端 | 修复前发现溢出（见第5节）；绕过缓存加载新构建后 390 宽 `innerWidth=outerWidth=clientWidth=scrollWidth=390`，5 张菜卡、0 个元素右边界越界，截图见 02 |
| 本机默认模式回归 | 重新构建默认（非静态）bundle：123 modules，exit 0；Vite 预览 4175 代理到干净 Django 8000，`/api/v1/categories/` 与 `/api/v1/dishes/?...` 200，页面 5 菜、无静态横幅、无 JS 异常；390 模拟 `scrollWidth=390`、0 越界，账号入口“登录/注册”可见 |

### 线上真实截图

以下 8 张为修复后的最终线上构建在 Chrome 中真实运行画面，保存在 `screenshots/在线部署验收/`，路径相对本报告目录：

1. ![线上首页](../screenshots/在线部署验收/01-线上首页.png)
2. ![线上手机首页390x844](../screenshots/在线部署验收/02-线上手机首页390x844.png)
3. ![线上分类筛选](../screenshots/在线部署验收/03-线上分类筛选.png)
4. ![线上关键词搜索](../screenshots/在线部署验收/04-线上关键词搜索.png)
5. ![线上菜品详情硬刷新](../screenshots/在线部署验收/05-线上菜品详情硬刷新.png)
6. ![线上只读预览购物车](../screenshots/在线部署验收/06-线上只读预览购物车.png)
7. ![线上登录不可用](../screenshots/在线部署验收/07-线上登录不可用.png)
8. ![线上后台不可用](../screenshots/在线部署验收/08-线上后台不可用.png)

线上截图在 README 的线上小节说明；它们与课程提交用报告截图分开存放。线上移动端截图证明页头/菜单布局无横向溢出，不代表已经实现手机 App、PWA 或全站无障碍认证。

## 5. 实测发现并修复的问题

- **手机导航溢出**：初始构建在 390 宽移动模拟时 `innerWidth=463`、`scrollWidth=463`，购物车按钮被推到 x=463。原因是窄屏仍保留文字品牌、只读徽标、账号链接等固定宽度，挤压搜索框。修复：在 `frontend/src/styles/main.css` 增加 `@media (max-width: 480px)`：隐藏 `.brand-name` 与 `.nav-static-badge`、缩小 logo/间距/购物车，仅影响小屏。本地静态重建后溢出消失；推送 `32258d6c` 并成功部署。刚部署后 Chrome 仍缓存旧 CSS，绕过缓存的硬刷新确认最终资源是 `index-1SvLrch8.css`/`index-Bgfr_CyL.js`，移动实测全部通过。
- **CDN 传播/首次冷加载**：第二次刚上线时 Chrome 普通刷新仍读旧哈希，强制无缓存刷新后新资产才生效；Node 立即取到新 HTML。一次冷加载实测 JS 资源耗时约 6.1 秒，属于当时网络观测，不应当宣传为秒开 SLA。GitHub Pages 响应 `cache-control: max-age=600`，更新后应硬刷新或稍候。
- 这些是部署阶段发现的问题；未发现需要修改 Django 后端的线上故障，后端本轮未改源代码。

## 6. GitHub 公开范围与安全检查

- 公开树采用整理后的 `backend`、默认/静态双模式 `frontend`、公开 docs、`screenshots/GitHub项目配图` 与部署 workflow；保留 `.gitattributes`、原组员归档目录和既有历史。未上传本地仓库目录或 `.git` 对象。
- 初始集成移除 23 个旧入口（旧 mock、占位页、旧文档草稿等），是在当前版本中替换，不删除 Git 历史、不改原交付。
- 本次发布不包含：`backend/db.sqlite3`、`.venv`、`node_modules`、`dist`、`__pycache__`、缓存、真实 `.env`、密钥/Token/密码、实验报告 DOCX/PDF、实验报告截图、最新组员原始 ZIP、内部真实姓名文档；`frontend/.env.example` 仅非敏感前端模板变量。更新前公开仓库已有的 `team-deliverables/` 早期化名归档与旧前端原型 zip 保留在历史公开树，不是本轮上传的材料。
- 部署凭据仅用于本次 API 授权，未写入任何仓库文件/截图/文档；临时本地验收账号不属于线上（线上模式无账号系统）。GitHub Pages 产物只有 HTML/CSS/JS 与 logo 等静态资源。
- 公开使用团队化名；此前 Git 历史提交元数据/旧快照不能撤回，本次不重写历史。

## 7. 免费 Django 后端评估（未实际部署第三方服务）

结论：**GitHub Pages 能稳定公开 Vue 静态展示，但不能运行 Python/Django、Session、ORM 或 SQLite 服务端。没有任何已核实的“零账号、零付费、长期稳定且可持久化免费 SQLite”的方案可直接替代；本次没有注册第三方、绑卡、付费或部署在线后端。**

| 候选 | 官方规则（评估时核对） | 对当前项目的适用性 |
| --- | --- | --- |
| GitHub Pages | 官方说明是静态站点托管，直接发布 HTML/CSS/JavaScript 文件；本项目已实际用其部署 Vue 静态展示。 | 不能运行 Django、会话或数据库；只适合只读展示。 |
| Render Free | 免费 Web Service 无入站流量 15 分钟后 spin down，下次请求约 1 分钟冷启动；本地文件系统临时，重启/重新部署/休眠会丢失本地 SQLite 等变化；免费无持久磁盘；免费 Postgres 创建 30 天后过期；每月 750 instance hours 等限额。 | 可用性需冷启动，当前 SQLite 方案无法持久保存用户/订单；若换 PostgreSQL 需账号、改配置/驱动与重新验收；不是本次可直接迁移完成。 |
| PythonAnywhere Free | 免费账户资源含 100 CPU 秒、512 MiB 磁盘、1 web app/1 worker，并标有 1 个月期限；官方 Python 版本表列到 3.13，本机实测使用 Python 3.15.2。 | 需账号；CPU/期限/版本限制，当前 Python 3.15.2 未被该表列出，需负责人确认能否调整运行版本或平台，未验证部署。 |
| Fly.io Free | 新账号无卡有一次性 $1 credit 7 天；无卡时 Machine 连续运行 5 分钟会被停；加卡后每月 $5 usage allowance；超过后会自动进 Developer 按标准价计费（并非永远免费）。 | 需账号；无卡会停，加卡有转付费风险；未绑定任何支付、未部署。 |

官方参考（2026-12-22 查阅）：[GitHub Pages 定义](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)、[Render Free](https://render.com/docs/free)、[PythonAnywhere Free Accounts](https://help.pythonanywhere.com/pages/FreeAccountsFeatures/)、[PythonAnywhere Python versions](https://help.pythonanywhere.com/pages/PythonVersions/)、[Fly.io Free Plan](https://docs.fly.io/about/free-plan)。免费政策可能变化，以平台当时页面为准。

### 若以后要上线真实后端，需要用户先决定/提供

1. 明确授权选用的第三方托管平台并接受注册/登录、可能绑定付款方式、休眠、额度、数据保留期限/隐私条款；不要用共享账号或把凭据发在聊天/文档里。
2. 选择生产型数据库（例如托管 PostgreSQL）并修改 Django `DATABASES`、驱动依赖、环境变量；重新执行迁移、种子、账号创建、备份恢复。本地 SQLite 不可直接作为 Render 免费服务的持久数据库。
3. 配置生产域名、HTTPS、`ALLOWED_HOSTS`、真实高熵 `SECRET_KEY`、`DEBUG=False`、安全 Cookie/CSRF 可信来源、静态文件与 WSGI 服务器（例如 gunicorn 等需新增依赖并重测）；前端要改为真实 API 模式并配置跨域/同源反向代理，不能把静态演示误连到假数据。
4. 真实上线后要补 CSRF 跨域策略、限流、订单幂等、库存与支付边界、监控/日志脱敏等；当前课程后端不是生产备案。**这些均未执行，需用户另行确认并安排后续迭代。**

## 8. 当前能力边界与后续建议

- **今天可用**：公开只读展示（已上线）；本地完整注册/登录/下单/管理流程（最终整合项目已实测）。
- **线上不可用**：真实后端 API、真实账号/Session、下单、订单查询、后台、支付；界面明确告知，不应当用于提交真实作业订单/个人信息。
- **未执行**：第三方 Django 部署、域名购买、HTTPS 后端配置、数据库迁移至托管 PostgreSQL、生产压测/渗透测试；本次没有收费。
- **建议**：向老师和同学展示时发 Pages URL 说明那是只读前端；课程功能演示在本机运行完整版。若需要“线上真实下单”，先由用户决定托管平台/账号方式，再启动“后端上云”小迭代并保持现有 Pages 只读展示明确标注，直到真实 API 上线并验收。
