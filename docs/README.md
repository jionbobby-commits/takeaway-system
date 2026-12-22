# 项目文档索引

本仓库的入口见 [README](../README.md)。GitHub Pages 是**只读静态展示**，未连接线上 Django；本地完整模式能力与部署边界以 README 为准。

## 架构与契约

- [统一 API 契约](API_CONTRACT.md)：认证、菜品/分类/标签、订单与管理员接口字段、校验、错误码
- [技术决策](TECHNICAL_DECISIONS.md)：原生 Django 6.1.4、SQLite、Session/CSRF、服务端计价等取舍
- [最终架构](FINAL_ARCHITECTURE.md)：模块边界、数据关系、订单状态机与请求流向

## 课程材料

- [课程材料索引](course/README.md)
- [需求说明](course/01-需求说明.md)
- [模块设计](course/02-模块设计.md)
- [数据库设计](course/03-数据库设计.md)
- [安装与运行](course/04-安装与运行.md)

## 联调与数据库

- [前后端联调指南](integration/联调指南.md)
- [联调验收清单](integration/验收清单.md)
- [数据库说明](database/README.md)

## 部署与维护

- [GitHub Pages 部署与验收报告](GITHUB_DEPLOYMENT_REPORT.md)：真实线上 URL、Actions、浏览器验收、免费后端评估
- [GitHub 更新说明](GITHUB_UPDATE_NOTES.md)：相对此前 GitHub 基线的改动范围
- [GitHub Desktop 维护与上传指南](GITHUB_DESKTOP_UPLOAD_GUIDE.md)：后续人工图形界面流程
- [变更记录](../CHANGELOG.md) · [已知问题](../KNOWN_ISSUES.md)

## 证据口径

- 自动测试与真实 HTTP 验收详见根 README 的“验证结果”及部署报告；课程提交用的实验报告、逐页截图和组员原始交付保留在本地最终交付包，不进入公开仓库。
- 线上静态展示与本地全栈能力的区别始终明确标注，不把 Mock、计划功能或静态快照当作真实后端能力。
