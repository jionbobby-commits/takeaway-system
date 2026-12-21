# 四位成员第一天原始交付（归档入口）

为保留每个人的真实工作，原始交付不覆盖、不删除。不同后端没有在这里强行合成一个可运行工程；主负责人工程在 [backend](../backend/)，郭成祖前端可运行副本已归位到 [frontend](../frontend/)，仍是 Mock。

## 邵国晖/

- `backend/` 是独立 Django 工程，入口 [manage.py](邵国晖/backend/manage.py)，设置 `config.settings`，业务 app 为 `apps.dishes`/`apps.users`/`apps.orders`（后两者仅占位）。
- 保留源码、迁移、6 项测试、README 与 docs。未带 `.venv`、`__pycache__`、`db.sqlite3`。原演示数据只读导出到 [database/day1-demo-data.json](../database/day1-demo-data.json)。
- 公开副本 `config/settings.py` 中原开发 SECRET_KEY 已替换为环境变量读取。属安全脱敏，不改接口逻辑；其余源码原样。

## 郭成祖/

- `takeaway-system-frontend.zip` 是原作者交付归档；`README.md`、`今日开发记录.md`、`接口对接说明.md` 是说明文档。
- [frontend/](../frontend/) 是解压整理后的实际工程目录，含 package.json/package-lock.json/src/screenshots/docs 等；`frontend/docs/` 保留了记录/接口说明。ZIP 中记录的原始工作目录路径在公开的 Markdown 副本中替换为占位描述；归档 README 中指向 docs/接口对接说明.md 的相对链接已改为同级的 接口对接说明.md（原 ZIP 字节未改）。
- 未安装 node_modules、无 dist；这两类不是源码。截图内容已目视核对仅为 Mock 页面，无浏览器地址栏/账号信息。

## 吕典/

- 保留 7 份原始 DOCX（01 需求分析、02 功能模块、03 分工表、04 五天进度、05 第一日计划、06 记录模板、07 技术选型）。
- 均为 2026-12-21 的第一天计划/模板稿，不能表述为实际验收或完成证明。

## 负责人张文博

- 主工程在 [backend](../backend/)，其第一天基础交付见根 [README](../README.md)；个人总结/学习记录脱敏副本在 [docs/daily-reports](../docs/daily-reports/)，协作规范在 [docs/team](../docs/team/)。
- 原负责人目录的历史 `.git` 属于第一天的本地骨架提交，没有上传为远程凭据；公开仓库需使用新的根目录提交历史。原始 `.git` 不复制进公开目录，避免嵌套仓库。

公开副本的安全处理与原件未动说明详见根 README；所有原始成员目录仍保留。