# 灵境智游 - 项目完善任务清单

## 后端修复
- [ ] 1. requirements.txt - 添加缺失依赖 (httpx, PyJWT, jieba, python-dotenv)
- [ ] 2. config.py - 添加 .env 自动加载
- [ ] 3. admin.py - 修复 `analyze_sentiment` 同步调用问题
- [ ] 4. voice.py - 修复 `speech_to_text` 支持文件上传
- [ ] 5. main.py - 修复静态文件目录挂载问题
- [ ] 6. scenic_importer.py - 修复路径查找逻辑
- [ ] 7. knowledge_service.py - 修复 `get_context` 同步方法被await调用问题

## 前端修复
- [ ] 8. TouristView.vue - 补全剩余代码（1000行后）
- [ ] 9. api/index.ts - 修复 lip-sync API body格式
- [ ] 10. 创建 favicon.svg
- [ ] 11. 检查所有admin页面缺少 `page-container` 样式问题
- [ ] 12. 修复 AdminDashboard.vue 中 `component :is` 动态组件问题
- [ ] 13. 检查 tsconfig.node.json

## 功能完整性检查（对照赛题要求）
- [ ] 14. 多模态交互（语音输入/文本输入/语音输出）
- [ ] 15. 智能问答与讲解（知识库RAG）
- [ ] 16. 个性化推荐（路线推荐）
- [ ] 17. 知识库管理（增删改查+上传）
- [ ] 18. 数字人形象管理（配置+预览）
- [ ] 19. 游客感受度报告（情感分析+关注点）
- [ ] 20. 数据大屏概览（统计+图表）
- [ ] 21. 响应延迟控制（<5秒）

## 运行测试
- [ ] 22. 后端启动测试
- [ ] 23. 前端构建测试
