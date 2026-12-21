# 四位成员第一天成果归档（公开化名副本）

本目录是公开仓库中的团队成果归档副本。为保留每个人的真实工作，仓库外的原始交付不覆盖、不删除；公开副本为保护隐私，统一将人名替换为化名。按要求保留真实文件名、目录名和链接目标，因此路径中仍有原名。不同后端没有在这里强行合成一个可运行工程；负责人主工程在 [backend](../backend/)，裴安前端副本在 [frontend](../frontend/)，仍是 Mock。

## 目录：邵国晖/

- `backend/` 是独立 Django 工程，入口 [manage.py](邵国晖/backend/manage.py)，设置 `config.settings`，业务 app 为 `apps.dishes`/`apps.users`/`apps.orders`（后两者仅占位）。
- 保留源码、迁移、6 项测试、README 与 docs。未带 `.venv`、`__pycache__`、`db.sqlite3`。演示数据只读导出到 [database/day1-demo-data.json](../database/day1-demo-data.json)。
- 公开副本 `config/settings.py` 中原开发 SECRET_KEY 已替换为环境变量读取。这是安全脱敏，不改接口逻辑；其余源码只替换姓名或隐私文字，不改变程序行为。

## 目录：郭成祖/

- `takeaway-system-frontend.zip` 是作者前端交付 ZIP 的公开化名副本（27 个文件）；`README.md`、`今日开发记录.md`、`接口对接说明.md` 是相应的公开说明副本。
- [frontend/](../frontend/) 是整理后的实际工程目录，含 package.json/package-lock.json/src/screenshots/docs 等。公开 ZIP 与 `frontend/` 中相同路径的 27 个文件逐一一致，已去除人名并替换原环境工作路径；归档 README 指向 docs/接口对接说明.md 的相对链接已改为同级的 接口对接说明.md。仓库外的原 ZIP 不改。
- 未安装 node_modules、无 dist；这两类不是源码。截图内容已目视核对仅为 Mock 页面，无浏览器地址栏/账号信息。

## 目录：吕典/

- 公开副本含 7 份 DOCX（01 需求分析、02 功能模块、03 分工表、04 五天进度、05 第一日计划、06 记录模板、07 技术选型）。正文、表格、署名以及文档属性中的作者/最后修改者已改用化名，包结构和可打开性已复核；仓库外原件不改。
- 均为 2026-12-21 的第一天计划/模板稿，不能表述为实际验收或完成证明。

## 负责人岑远

- 主工程在 [backend](../backend/)，其第一天基础交付见根 [README](../README.md)；个人总结/学习记录的公开副本在 [docs/daily-reports](../docs/daily-reports/)，协作规范在 [docs/team](../docs/team/)。
- 原负责人目录的历史 `.git` 属于第一天的本地骨架提交，没有作为远程凭据上传；公开仓库使用新的根目录提交历史。原始 `.git` 不复制进公开目录，避免嵌套仓库。

公开副本的安全处理、化名范围与仓库外原件未动的说明详见根 [README](../README.md) 第七节；所有原始成员目录仍在仓库外保留。