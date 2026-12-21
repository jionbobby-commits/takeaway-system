# 外卖点餐系统 · 前端工程（takeaway-system/frontend）

> 团队统一目录：`takeaway-system/frontend`
> 本轮交付：**Vue 3 前端首页初版**（顶部导航、菜品分类、菜品展示、菜品卡片），并预留 Django 接口封装层。
> 当前首页数据为本地 Mock，**尚未与 Django 后端联调**。

## 一、技术栈与依赖（精简）

| 分类 | 技术 | 说明 |
| --- | --- | --- |
| 框架 | Vue 3（`<script setup>` 组合式 API） | ^3.5.13 |
| 构建工具 | Vite 6 | ^6.0.7 |
| 路由 | Vue Router 4（History 模式） | ^4.5.0 |
| HTTP | Axios（统一实例 / 拦截器 / JWT 预留） | ^1.7.9 |
| 样式 | 原生 CSS（CSS 变量 + Grid 布局） | **未安装 Element Plus 等 UI 库** |
| 状态管理 | 轻量 `reactive` 组合式函数（`src/composables/useCart.js`） | **未安装 pinia**，购物车模块复杂后再评估 |

## 二、环境要求

- **Node.js ≥ 18**（开发验证环境实测：Node v22.23.4 / npm 10.9.9）
- npm ≥ 9（或 pnpm / yarn，命令等价）
- 无需数据库、无需后端即可运行（默认开启 Mock 数据）

## 三、快速开始

```bash
# 1. 进入前端工程目录
cd takeaway-system/frontend

# 2. 安装依赖（如网络慢可加镜像参数）
npm install
# npm install --registry=https://registry.npmmirror.com

# 3. 启动开发服务器（默认 http://localhost:5173）
npm run dev

# 4. 生产构建（产物输出到 dist/）
npm run build

# 5. 本地预览构建产物（默认 http://localhost:4173）
npm run preview
```

> 说明：`npm install` 会在工程内生成 `node_modules/`（依赖目录，体积较大），
> 已在 `.gitignore` 中忽略，打包 zip 时也会排除；拿到压缩包后先执行一次 `npm install` 即可。

启动后浏览器打开 `http://localhost:5173/` 即可看到首页。

## 四、目录结构

```
takeaway-system/frontend/
├── .env.development        # 开发环境变量（VITE_USE_MOCK=true，baseURL 默认 8000）
├── .env.production         # 生产环境变量（VITE_USE_MOCK=false）
├── .env.example            # 环境变量模板
├── vite.config.js          # Vite 配置：@ 别名、dev 端口 5173（含 /api 代理注释预留）
├── index.html              # 入口 HTML（本地 SVG favicon）
├── package.json
├── README.md               # 本文件（运行说明）
├── 今日开发记录.md          # 2026-12-21 当日开发记录（环境版本/验证结果/待办）
├── docs/
│   └── 接口对接说明.md      # Django 接口契约与对接步骤（待与张文博确认）
├── screenshots/            # 首页运行截图（桌面端）
│   ├── home-desktop.png
│   └── home-interaction.png
├── public/
│   └── images/logo.svg     # 本地 SVG Logo（离线可用）
└── src/
    ├── main.js             # 应用入口（注册路由、全局样式）
    ├── App.vue             # 根组件（router-view）
    ├── styles/main.css     # 全局样式（桌面优先 + 窄屏适配）
    ├── router/index.js     # 路由表：首页 + 购物车/订单/用户/登录占位
    ├── api/
    │   ├── request.js      # Axios 实例、请求/响应拦截、401 处理（Django 预留）
    │   └── dish.js         # 菜品/分类接口封装（Mock 分支 + TODO 真实接口）
    ├── mock/data.js        # 本地演示数据：8 个分类、16 道真实菜名菜品
    ├── composables/
    │   └── useCart.js       # 轻量购物车状态（localStorage 持久化，无 pinia）
    ├── components/
    │   ├── TopNav.vue      # 顶部导航：Logo / 搜索 / 导航 / 购物车角标
    │   ├── CategoryBar.vue # 菜品分类区域
    │   └── DishCard.vue    # 菜品卡片：图片占位 / 名称 / 价格 / 加购
    └── views/
        ├── HomeView.vue        # ★ 首页初版
        └── PlaceholderView.vue # 后续页面统一占位
```

## 五、环境变量与 Mock 开关

| 变量 | 说明 | 开发默认 | 生产默认 |
| --- | --- | --- | --- |
| `VITE_APP_TITLE` | 应用标题 | 外卖点餐系统 | 同左 |
| `VITE_API_BASE_URL` | Axios 基础地址（**待与张文博确认端口/前缀**） | `http://127.0.0.1:8000` | `http://127.0.0.1:8000` |
| `VITE_USE_MOCK` | 是否使用本地 Mock（`true`/`false`） | `true` | `false` |

> 修改 `.env.*` 后需重启 `npm run dev` 才会生效（Vite 环境变量在启动时注入）。

## 六、首页已实现功能（初版）

1. **顶部导航栏**：本地 SVG Logo + 系统名、菜品搜索框（输入即筛选，回车/清空可用）、
   首页/订单/我的导航、购物车入口与实时数量角标。
2. **菜品分类区域**：全部 + 8 个分类（汉堡炸鸡、中式快餐、面食粥点、披萨意面、
   寿司日料、奶茶饮品、甜品小吃、素食轻食），点击联动筛选菜品。
3. **菜品展示区域**：桌面端三列卡片网格（窄屏自适应），支持综合/销量/价格排序。
4. **菜品卡片**：本地 CSS 渐变 + emoji 图片占位（**无网络图片、不会裂图**）、
   菜品名称、描述、月售、评分、现价/划线价、“加入购物车”按钮。
5. **加购交互**：购物车数量保存在 `localStorage`（键 `takeaway_cart`），
   顶部角标实时更新；购物车页面为后续迭代占位。
6. **预留路由**：`/cart`、`/orders`、`/user`、`/login` 均有可渲染占位页，避免 404。

## 七、对接 Django 后端（后续步骤，当前未联调）

详细契约见 **[`接口对接说明.md`](接口对接说明.md)**（归档为扁平目录，原 README 的 docs/ 相对链接已修正），简要步骤：

1. 启动 Django 后端（约定 `127.0.0.1:8000`，**端口与接口前缀待与张文博确认**）。
2. 将 `.env.development` 中 `VITE_USE_MOCK` 改为 `false`。
3. 后端统一返回 `{ "code": 0, "message": "success", "data": {...} }`；
   `src/api/request.js` 响应拦截器会自动解包 `data`，`code !== 0` 走错误处理。
4. 登录接口返回 `{ token, user }` 后写入 `localStorage.waimai_token`，
   请求头自动携带 `Authorization: Bearer <token>`；401 自动清除登录态并跳转 `/login`。
5. 若 Django 与前端不同源，需在 Django 侧配置 CORS，或在 `vite.config.js`
   中启用 `/api` 代理（文件内已留注释模板）。
6. 菜品图片当前为 emoji + 渐变色块占位；后端返回真实图片 URL 后，
   在 `DishCard.vue` 中将占位 `div` 替换为 `<img>` 即可。

## 八、本地验证结果（2026-12-21）

- `npm install`：成功，added 61 packages（exit 0）。
- `npm run build`：成功，95 个模块，1.39s，产物 `dist/`（JS gzip 约 62.79 kB）。
- `npm run dev`：Vite 6.4.6 启动成功，`GET /` 返回 HTTP 200，`/src/main.js` 可正常编译。
- 浏览器实际渲染：首页 16 道菜品全部显示；分类“奶茶饮品”筛选出 2 张卡片；
  点击“加入购物车”后 `localStorage.takeaway_cart` 正确写入，顶部角标变为 1；
  切回“全部”恢复 16 张卡片。截图见 `screenshots/`。

## 九、后续迭代建议（不阻塞本轮交付）

- 前台：菜品详情页、购物车结算与下单、订单中心与状态流转、收货地址、用户中心、登录注册。
- 后台管理（团队原始需求）：总览、订单/菜品/分类/标签/评论/用户/运营/日志/系统信息管理。
- 工程化：ESLint + Prettier、pinia（购物车/订单状态复杂化时）、单元测试、Docker/Nginx 部署。

> （注：部分内容由豆包 AI 生成）