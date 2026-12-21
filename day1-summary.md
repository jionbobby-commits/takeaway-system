# 第一天团队成果索引与验证记录（公开化名版）

日期：2026-12-21 · 项目：基于 Python + Django 的外卖点餐系统

> 公开副本称呼说明：团队四位成员使用化名。按要求保留实际文件名和目录名，因此路径仍含原名；公开文档正文、代码说明、DOCX 署名/属性、归档 ZIP 内对应文字均已化名。仓库外原始交付未改。

## 一、第一天实际产出

| 成员 | 第一天实际交付 | 保存位置 |
| --- | --- | --- |
| 岑远 | Django 主工程骨架、SQLite 内置迁移、GET /api/health/、依赖配置、README、开发协作规范、今日工作总结、学习记录 | backend/、docs/team/、docs/daily-reports/ |
| 祁宁 | 独立 Django 后端、dishes 模型和迁移、分类/菜品只读接口、6 项测试、README/接口文档、演示数据导出 | team-deliverables/邵国晖/backend/、database/day1-demo-data.json |
| 裴安 | Vue 3 + Vite 工程、首页 Mock 分类/搜索/排序/加购、2 张截图、开发记录/接口对接说明、归档 ZIP（公开化名副本） | frontend/、team-deliverables/郭成祖/ |
| 阮清 | 7 份 DOCX：需求分析、功能模块、分工表、五天进度、第一日计划、记录模板、技术选型 | team-deliverables/吕典/ |
| 团队整理 | 公开归档结构、根 README、安全忽略、目录入口、架构整合方案、统一接口草案 | 根目录、docs/ |

## 二、文件归位但没有做的事

- 没有把祁的独立后端强行合入负责人主工程；主工程现在仍只有 health，没有菜品接口。
- 没有把裴的 Mock 前端接到后端；frontend/ 虽是完整工程目录，调用层真实分支还是占位，截图是 Mock 证据。
- 没有重写组员的业务源码、没有安装新依赖、没有引入 Docker/Redis/MySQL/DRF；没有运行完整外卖业务。
- 公开副本对安全项和人名做了必要脱敏（见第四节），仓库外原始成员目录未改、未删除。负责人原目录的第一天 .git 不复制为公共嵌套仓库；公开仓库另行建立根提交。这里“未改源码”指没有改业务逻辑，代码注释中的人名也在公开化名范围内替换。

## 三、验证记录：实际运行 / 静态检查 / 作者自报分开

### 实际运行过的

- 本机环境：第一天确认 Python 3.15.2、Django 6.1.4、pip 26.2.2；Git 2.56.0；当时未找到 Node/npm。依赖安装到第一天负责人原工程的 .venv（不随仓库上传）：Django==6.1.4、asgiref==3.14.0、sqlparse==0.6.1、tzdata==2026.6。虚拟环境检查 pip check 无破损依赖。
- 主工程：Django check 无问题；migrate 内置表成功；隔离验证副本 runserver 启动后 GET http://127.0.0.1:8000/api/health/ 实际返回 HTTP200、application/json、62字节 {"status": "ok", "message": "Takeaway System Backend Running"}，解析后 status=ok、message 正确。验证后停止服务，8000端口释放。这是 HTTP 实测，不是只读代码推断；未把它说成浏览器 UI 流程或生产部署。
- 祁独立 dishes：隔离副本的6项测试实际运行通过（0.024秒，含列表筛选、详情、404）；其演示 SQLite 只读清点：Category 2条、Dish 3条，无 auth_user/sessions/adminlog 等个人数据。已从其副本执行 dumpdata dishes 生成 database/day1-demo-data.json；**loaddata 尚未实跑**。
- 公开副本改动后的复核：在主 backend 隔离副本用环境变量 DJANGO_SECRET_KEY（随机验证值，不写入仓库）与已有 venv 再次 check、migrate、runserver+health HTTP200；祁 dishes 测试再次6项通过。原 health 响应保持旧格式。
- 浏览器访问属于网页交互，本次公开整理核验阶段没有另行运行前端浏览器联调；前端本地是作者第一天自报。

### 静态读取/比对过但未在本机运行

- package-lock.json（lockfileVersion 3，112个包，解析成功）：vue 3.5.48、vite 6.4.6、@vitejs/plugin-vue 5.2.4、vue-router 4.6.5、axios 1.22.0、esbuild 0.25.12、rollup 4.71.1 等；存在 Windows x64 可选包记录。requirements 保留，node_modules/dist 不入库。
- 7 份阮清 DOCX 公开副本经只读解析：均可打开，正文与表格中的人名已替换，文档属性的作者/最后修改者均为公开化名阮清；段落和表格结构、文件可打开性复核通过，无批注/真实凭据模式命中。它们只是计划/模板稿，不能作为已完成测试。
- 图片已目视：两张均为 Mock 首页、无可识别人脸/浏览器地址栏/账号；无敏感信息。
- 审计时没有装 Node、没有 npm ci、没有 Vite build/dev，也没有部署。因此「Vue/Vite 在本 Windows 可构建」是待确认，作者原环境自报成功不升级为团队实测。

### 作者自己做过/自报的（未由本次公开整理重新执行）

- 裴安原开发记录：Node v22.23.4 / npm 10.9.9 下 npm install 成功（61包）、npm run build 成功（95模块）、Vite 开发服务返回200，浏览器验证16菜展示、分类筛选、加购与购物车角标。该记录只能说明原环境 Mock 阶段，不是已接 Django，也不是 Windows 新副本验收。

## 四、上传安全与脱敏

- 排除：.venv/venv、node_modules、__pycache__、.pytest_cache、编辑器缓存、日志、构建产物、数据库文件、真实密钥、不必要个人路径。保留依赖声明 requirements.txt、package.json、package-lock.json、源码、文档、截图和测试。
- 负责人/祁原 settings.py 含自动生成的开发用 SECRET_KEY。公开副本去掉该值，改为从 DJANGO_SECRET_KEY 环境变量读取；缺失则明确报错，避免带真实开发密钥公开。此改动不改变接口/模型逻辑；需在运行前按 README 设置本机随机值，不提交该值。
- 负责人文档的本机绝对路径、Git 配置中的姓名/邮箱个人信息，以及裴两份记录的原环境工作路径，先前已在公开副本用占位描述替换。此轮按用户要求把公开文档、源码注释、DOCX 正文/表格/署名/文档属性以及归档 ZIP 内的对应人名统一换成化名；实际文件名/目录名不改，所以路径与链接目标仍含原名。仓库外的原始成员文件与原始 ZIP 未改。
- 两份 db.sqlite3 均未上传；负责人db仅内置表，祁数据库仅2分类3菜品演示值。演示导出 fixture 无账号/口令/会话，不含个人数据。
- 根 .gitignore 与前端已有忽略规则共同覆盖虚拟环境、依赖目录、缓存、日志、SQLite、.env 本地值、构建产物、编辑器/系统临时文件等。安全检查不是关闭后上传，而是先从副本移除风险项再提交。

## 五、GitHub 发布与公开化名修订

- 初始发布通过 GitHub Desktop 图形界面完成，公开地址为 https://github.com/jionbobby-commits/takeaway-system 。发布时已用 GitHub Desktop 和只读远程数据核对：仓库为公开、README 可读、远程 98 个文件与本地副本规范化后一致、本地 main 与 origin/main 同步。
- 初始发布后，按用户要求完成公开化名修订：保留实际文件名/目录名与链接目标，统一替换公开说明正文、源码注释/说明、DOCX 正文/表格/署名/属性、归档 ZIP 内对应文字中的人名。仓外原始交付未改。Git 的既有提交历史及提交作者元数据不会因这次文件修订被重写；化名修订的最终提交与同步状态以 GitHub Desktop 和远程实际记录为准。
