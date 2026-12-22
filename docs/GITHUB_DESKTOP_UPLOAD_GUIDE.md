# GitHub Desktop 维护与上传指南

> **状态说明**：本次发布（2026-12-22）由本地整理与 GitHub API 完成；实际前端代码提交为 `55896ae3`（完整整合）和 `32258d6c`（移动端导航修复），其后另有文档同步提交。**没有声称本次在 GitHub Desktop 里点击过 Commit/Push，也没有改动你电脑上的旧本地 Git 工作区。** 本文是以后需要从桌面端继续更新时，可按步骤照做的图形界面指南。

目标仓库是公开的 [jionbobby-commits/takeaway-system](https://github.com/jionbobby-commits/takeaway-system)，长期分支是 `main`。线上只读前端：https://jionbobby-commits.github.io/takeaway-system/ 。

## 一、先准备一份安全的工作副本

1. 打开 **GitHub Desktop**。若本机已有仓库，点击上方 **Current repository** 选择 `takeaway-system`；若旧副本还在旧分支/旧提交，不要重置或强推。可先在浏览器确认远程 `main` 最新提交，再选择用 GitHub Desktop 的 **File → Clone repository** 把远程仓库拉到一份新目录（推荐，能避免旧本地改动干扰）。
2. 在 GitHub Desktop 确认 **Current branch** 为 `main`。若在别的分支，用分支下拉列表切回 `main`；有未提交改动时先看清提示，**不要勾选丢弃更改**，不确定就取消并使用新克隆目录。
3. 点击 **Fetch origin**；若上方出现 **Pull origin** 且本地落后，可点击拉取。不要在落后或有未确认改动时强推。

## 二、只复制适合公开的文件

从你的最终整合项目复制需要更新的内容，按类型逐项选择，不要无脑拖整个目录：

- 后端：`backend/` 下源代码、迁移、测试、`requirements.txt`；不复制数据库文件。
- 前端：`frontend/src/`、`public/`、`index.html`、`package.json`、`package-lock.json`、`vite.config.js`、`frontend/.env.example`；不复制 `node_modules/`、`dist/`。
- 部署：`.github/workflows/deploy-pages.yml`（修改前端或 workflow 后需要推送触发 Pages 重新构建）。
- 文档和配图：`README.md`、`CHANGELOG.md`、`KNOWN_ISSUES.md`、`docs/` 中适合公开的 API/架构/部署说明、`screenshots/GitHub项目配图/`。

**不要复制进公开仓库**：`backend/db.sqlite3` 或任何 `.sqlite3`、`.venv/`、`venv/`、`node_modules/`、`frontend/dist/`、`__pycache__/`、`.pytest_cache/`、真实 `.env`/密钥/Token/账号密码、日志、个人隐私文件。课程提交的 `实验报告/`、`screenshots/实验报告截图/`、本机最新组员原始交付以及内部 `FINAL_REPORT`/验收记录不要上传；它们可能含真实姓名、校徽或原始交付信息。仓库历史中此前已公开的 `team-deliverables/` 目录保持原样，不应继续覆盖或新增内部材料。若不确定，先不要复制，问负责人。

## 三、在 GitHub Desktop 核对修改

4. 回到 GitHub Desktop，打开左侧 **Changes** 标签，逐行查看。每一行左侧的勾选框决定是否包含本次提交；不确定或敏感的文件先点掉。
5. 点击文件看右侧 diff，核对没有密码、Token、数据库文件、构建缓存、断链图片或无关文件。确认 `.gitignore` 仍忽略环境、数据库、缓存；**不要为了上传而关闭安全扫描、绕过密钥检测或编辑忽略规则**。
6. 如出现机密泄露提示，立即停止，不提交；从工作副本删除真实凭据并重新生成。当前仓库的公开静态模式不包含真实账号或数据库。

## 四、提交并推送到 main

7. 在左下角 **Summary (required)** 填写简短提交说明，例如：`docs: refresh deployment guide and screenshots` 或 `fix(frontend): adjust dish form validation`。说明可写“改了什么、为什么、如何验证”；不要写账号密码/Token。
8. 点击 **Commit to main**（只提交已勾选文件）。成功后底部会显示刚才的提交，工作区应回到干净状态。
9. 点击上方 **Push origin**，等待按钮状态回到 **Fetch origin / Last fetched just now**，并确认没有红色错误。常用确认词是 `push complete`。若网络失败，先读错误，检查网络后由你决定是否重试；不要用强推、不要重写历史来绕过。
10. 在 GitHub Desktop 的 **History** 查看新提交；用 **View on GitHub** 打开仓库，在浏览器检查：仓库 `main` 最新提交与提交信息、README 正常显示、内嵌图片加载、没有多余报告或敏感文件。

## 五、确认线上更新成功

11. 打开仓库的 **Actions** 标签，点击最新 **Deploy Vue frontend to GitHub Pages** 工作流；确认 `build` 与 `deploy` 都显示绿色成功。可直接访问：https://github.com/jionbobby-commits/takeaway-system/actions 。
12. 打开线上地址 https://jionbobby-commits.github.io/takeaway-system/ ，用无痕窗口或按 `Ctrl+F5` 强刷（GitHub Pages CDN 有缓存，刚部署后可能短暂是旧资源）。检查顶部“只读静态展示”横幅、菜品卡片、详情 hash 链接、手机窄屏无横向溢出；登录/注册/后台仍应禁用并说明需要本地完整版，不应当出现真实下单成功。
13. 若 Workflow 失败，打开失败步骤读日志，在本地复现构建并修复后再用 Desktop 新建提交；不要点强制推送。仅改 README/文档不改前端时，前端页面不一定变化属正常。

## 六、如果只想更新文档

按同样的 `Fetch origin → 改文档 → Changes 核对 → Summary → Commit to main → Push origin → 浏览器核对 README`。本次实际已上线的更新说明见 [GITHUB_UPDATE_NOTES.md](GITHUB_UPDATE_NOTES.md)，部署证据见 [GITHUB_DEPLOYMENT_REPORT.md](GITHUB_DEPLOYMENT_REPORT.md)。
