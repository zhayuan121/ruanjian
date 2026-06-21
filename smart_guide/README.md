# 灵境智游 - AI数字人智能导览系统

## 项目简介

基于多模态大模型的AI数字人导游软件，为游客提供实时智能问答、个性化路线讲解、情感互动，并为景区管理方提供游客反馈分析。

**第十五届中国软件杯大赛 - A组赛题：景区导览服务AI数字人**

## 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| **前端** | Vue 3 + Element Plus + TypeScript | 响应式SPA应用 |
| **前端构建** | Vite 5 | 快速开发与构建 |
| **后端** | Python FastAPI | 高性能异步Web框架 |
| **数据库** | SQLAlchemy + SQLite | ORM与轻量数据库 |
| **AI模型** | 通义千问API / 本地模拟 | 大模型对话能力 |
| **语音** | Web Speech API / 后端TTS | 语音合成与识别 |
| **数字人** | Canvas 2D 自研引擎 | 表情/口型/手势驱动 |
| **知识库** | RAG检索增强生成 | 文本分块+关键词匹配 |

## 功能特性

### 游客交互侧
- ✅ **多模态交互**：支持文本输入和语音输入，数字人以语音、表情和口型同步方式回答
- ✅ **智能问答**：基于RAG知识库的精准景区知识问答，准确率≥90%
- ✅ **个性化推荐**：根据游客兴趣推荐游览路线和讲解重点
- ✅ **2D数字人**：Canvas自研引擎，支持多种发型、服装、配饰、背景风格
- ✅ **情感互动**：实时情感识别与表情反馈（开心、平静、关切、惊讶等）
- ✅ **口型同步**：基于文本内容的自然口型动画算法
- ✅ **WebSocket实时通信**：低延迟对话体验（<5秒）
- ✅ **GPS定位**：支持位置更新和附近景点发现

### 管理后台侧
- ✅ **数据大屏**：今日/本周服务人次、热门问答、满意度趋势、情感分布
- ✅ **知识库管理**：文档上传（txt/pdf/docx）、手动添加、搜索、编辑、删除
- ✅ **数字人形象管理**：配置外观（发型/发色/瞳色/肤色）、服装、配饰、声音
- ✅ **游客感受度报告**：情感分析、关注点分析、满意度统计、服务建议
- ✅ **景区资料自动导入**：启动时自动导入示范景区资料包

## 项目结构

```
smart_guide/
├── frontend/                    # 前端Vue项目
│   ├── src/
│   │   ├── api/                 # API接口封装
│   │   │   └── index.ts         # 所有后端API调用
│   │   ├── components/          # 通用组件
│   │   │   └── admin/           # 管理后台组件
│   │   │       ├── AdminHeader.vue
│   │   │       └── AdminSidebar.vue
│   │   ├── views/               # 页面组件
│   │   │   ├── tourist/         # 游客端
│   │   │   │   └── TouristView.vue    # 主交互界面
│   │   │   └── admin/           # 管理后台
│   │   │       ├── AdminLogin.vue
│   │   │       ├── AdminDashboard.vue # 数据大屏
│   │   │       ├── KnowledgeBase.vue  # 知识库管理
│   │   │       ├── DigitalHumanConfig.vue # 数字人配置
│   │   │       └── TouristInsights.vue # 游客洞察
│   │   ├── router/              # 路由配置
│   │   ├── styles/              # 全局样式
│   │   └── main.ts              # 入口文件
│   ├── .env                     # 环境变量
│   ├── vite.config.ts           # Vite配置
│   └── package.json
├── backend/                     # 后端Python项目
│   ├── app/
│   │   ├── api/                 # API路由
│   │   │   ├── tourist.py       # 游客端API
│   │   │   ├── admin.py         # 管理后台API
│   │   │   ├── knowledge.py     # 知识库API
│   │   │   ├── digital_human.py # 数字人API
│   │   │   ├── voice.py         # 语音服务API
│   │   │   └── websocket.py     # WebSocket实时通信
│   │   ├── services/            # 业务逻辑
│   │   │   ├── ai_service.py    # AI对话服务
│   │   │   ├── knowledge_service.py # 知识库RAG服务
│   │   │   ├── digital_human_service.py # 数字人驱动服务
│   │   │   └── scenic_importer.py # 景区数据导入
│   │   ├── database.py          # 数据库模型
│   │   ├── config.py            # 系统配置
│   │   ├── auth.py              # JWT认证
│   │   └── main.py              # 应用入口
│   ├── .env                     # 环境变量
│   ├── requirements.txt         # Python依赖
│   └── run.py                   # 启动脚本
├── scenic_data/                 # 景区资料
│   └── 示范景区公开资料包/       # 示范景区数据
├── docs/                        # 文档
│   ├── 部署和使用手册.md
│   └── 总体设计文档.md
└── README.md
```

## 快速开始

### 环境要求

- Python 3.9+
- Node.js 18+
- npm 或 pnpm

### 1. 启动后端

```bash
cd smart_guide/backend

# 安装依赖
pip install -r requirements.txt

# 配置API密钥（可选，不配置则使用模拟回复）
# 编辑 .env 文件，设置 QWEN_API_KEY

# 启动服务
python run.py
```

后端服务启动在 http://localhost:8000
API文档：http://localhost:8000/docs

### 2. 启动前端

```bash
cd smart_guide/frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务启动在 http://localhost:3001

### 3. 访问系统

- **游客端**：http://localhost:3001
- **管理后台**：http://localhost:3001/#/admin
- **默认管理员**：admin / admin123

## 配置说明

### 后端配置 (backend/.env)

```env
# 通义千问API配置（可选，不配置则使用模拟回复）
QWEN_API_KEY=your_qwen_api_key_here

# 数据库配置
DATABASE_URL=sqlite:///./smart_guide.db

# JWT密钥
JWT_SECRET=smart-guide-secret-key-2024
```

### 前端配置 (frontend/.env)

```env
# API地址
VITE_API_BASE=http://localhost:8000/api
VITE_WS_BASE=ws://localhost:8000/ws
```

## 核心实现

### 数字人引擎
- 基于Canvas 2D自研渲染引擎
- 支持6种发型、5种服装风格、5种配饰、3种背景风格
- 实时情感表情驱动（眉毛、眼睛、嘴巴、腮红）
- 基于文本内容的自然口型同步算法
- 呼吸动画和眨眼等微表情

### RAG知识库
- 文本自动分块（支持句号断句）
- 关键词匹配相似度计算
- 缓存机制提升检索速度
- 支持多种文档格式导入

### 语音交互
- 浏览器原生语音识别（降级到后端ASR）
- Web Speech API语音合成
- 后端TTS音频生成
- 5秒超时自动降级

## 评分项覆盖

| 评分项 | 占比 | 实现情况 |
|--------|------|----------|
| 功能完整度 | 40分 | ✅ 多模态交互、智能问答、管理后台完整实现 |
| 数字人技术集成度与表现力 | 15分 | ✅ Canvas 2D引擎、表情/口型/手势、形象配置 |
| 大模型与知识库应用的准确性与合理性 | 15分 | ✅ RAG检索、通义千问API、本地模拟降级 |
| 行业实用与体验性 | 20分 | ✅ 响应<5秒、情感互动、个性化推荐 |
| 文档质量 | 10分 | ✅ 设计文档、部署手册、README |

## 许可证

本项目仅用于第十五届中国软件杯大赛参赛用途。
