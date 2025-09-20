# Customer FAQ System — README

> 本 README 基于作业说明整理与扩展，便于直接落地实现与评审演示。作业原始要求摘录与要点见末尾“来源与要求”一节。

---

## 目录

* [项目简介](#项目简介)
* [功能清单](#功能清单)
* [系统架构](#系统架构)
* [技术栈与版本](#技术栈与版本)
* [快速开始](#快速开始)
* [配置说明](#配置说明)
* [运行与开发](#运行与开发)
* [测试](#测试)
* [目录结构建议](#目录结构建议)
* [数据模型](#数据模型)
* [API 约定](#api-约定)
* [知识库准备](#知识库准备)
* [演示与评审清单](#演示与评审清单)
* [加分项想法](#加分项想法)
* [来源与要求](#来源与要求)
* [License](#license)

---

## 项目简介

构建一个带**知识库**与**工单管理**能力的客服 FAQ 系统。用户通过**对话式界面**向 AI 提问；若 AI 无法给出满意答案，系统自动**生成工单**并存入数据库，提供工单列表页用于查看。

> 该 README 提供一份“参考实现”流程（React + FastAPI + Postgres）。你也可以替换为自己更熟悉的技术栈。

---

## 功能清单

* **知识库集成**：加载小型文本知识库（≤ \~500KB），供 LLM 检索/引用
* **AI 聊天界面**：会话内保持上下文，基于知识库回答
* **兜底工单**：回答置信度/相关性不足时，自动创建工单，记录问题、时间、联系方式
* **工单页面**：简单列表页（无需华丽 UI）
* **端到端测试**：覆盖“提问 → AI 应答 →（必要时）生成工单”的主路径

（以上为作业核心要求的落地拆解。）

---

## 系统架构

```
[Web UI (React)]
      |
      v
[FastAPI Backend] ---- [Knowledge Base Store (files)]
      |                          |
      |---- LLM Provider --------|
      |
      v
[Database (PostgreSQL)]
   ├─ tickets (工单)
   └─ chats   (会话/消息)
```

* **LLM 提供方**：可选 OpenAI、Ollama/本地 LLM、或其他 API（以便专注“集成能力”，而非模型质量本身）。

---

## 技术栈与版本

* Frontend：React 18 + Vite
* Backend：Python 3.11 + FastAPI + Uvicorn
* DB：PostgreSQL 14+（或用 SQLite/Redis 也可）
* ORM：SQLAlchemy
* Test：pytest（后端），Playwright 或 Cypress（端到端）

> 注：作业允许自选技术栈，这里仅为示例。

---

## 快速开始

### 1) 克隆与安装

```bash
git clone <your-repo-url> faq-system
cd faq-system
```

**后端：**

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # 配置 LLM Key / DB 连接
alembic upgrade head   # 初始化数据库（如使用 Alembic）
```

**前端：**

```bash
cd ../frontend
pnpm i    # 或 npm i / yarn
cp .env.example .env
```

### 2) 启动

```bash
# 后端
cd backend
uvicorn app.main:app --reload --port 8000

# 前端
cd ../frontend
pnpm dev   # 默认 http://localhost:5173
```

---

## 配置说明

**后端 `.env` 示例：**

```
OPENAI_API_KEY=sk-...
LLM_PROVIDER=openai           # openai / ollama / other
LLM_MODEL=gpt-4o-mini
DATABASE_URL=postgresql+psycopg://user:pass@localhost:5432/faq
KB_PATH=./data/knowledge_base.txt
ANSWER_CONFIDENCE_THRESHOLD=0.55
```

**前端 `.env` 示例：**

```
VITE_API_BASE=http://localhost:8000
```

---

## 运行与开发

* **知识库热更新**：修改 `data/knowledge_base.txt` 后端可定时或手动重载
* **日志**：后端输出每次问答的检索片段、匹配分数与工单创建动作
* **跨域**：FastAPI 启用 CORS 允许 `http://localhost:5173`

---

## 测试

### 单元测试（后端）

```bash
cd backend
pytest -q
```

建议覆盖：

* 知识库加载/检索函数
* LLM 应答包装器（打桩/Mock）
* 工单创建逻辑（阈值判定）

### 端到端测试

**目标**：从前端发起问题 → 观察后端应答 → 当低置信度/未命中时自动生成工单 → 工单列表可见。

可用 Playwright 脚本模拟：

1. 进入聊天页，输入一个“超出知识库”的问题
2. 断言消息区出现“转人工/已创建工单 #ID”
3. 跳转工单页，断言能看到新工单条目

> 作业要求“端到端测试覆盖核心业务路径；单元测试核心函数即可”。

---

## 目录结构建议

```
faq-system/
├─ backend/
│  ├─ app/
│  │  ├─ main.py              # FastAPI 入口
│  │  ├─ deps.py              # 依赖与配置
│  │  ├─ routers/
│  │  │  ├─ chat.py           # /chat 对话接口
│  │  │  └─ tickets.py        # /tickets 工单接口
│  │  ├─ services/
│  │  │  ├─ kb.py             # 知识库加载/检索
│  │  │  ├─ llm.py            # LLM 调用封装
│  │  │  └─ fallback.py       # 置信度判断与工单触发
│  │  ├─ models.py            # SQLAlchemy 模型
│  │  ├─ schemas.py           # Pydantic 模型
│  │  └─ db.py                # 会话与引擎
│  ├─ tests/
│  │  ├─ test_kb.py
│  │  ├─ test_chat.py
│  │  └─ test_tickets.py
│  └─ data/
│     └─ knowledge_base.txt   # 你的 10 个 URL 抽取后的知识文本
└─ frontend/
   ├─ src/
   │  ├─ pages/
   │  │  ├─ Chat.tsx
   │  │  └─ Tickets.tsx
   │  ├─ components/
   │  │  ├─ MessageList.tsx
   │  │  └─ Composer.tsx
   │  └─ lib/api.ts
   └─ e2e/
      └─ chat.spec.ts
```

---

## 数据模型

**tickets**

| 字段            | 类型            | 说明                      |
| ------------- | ------------- | ----------------------- |
| id            | UUID / SERIAL | 主键                      |
| question      | TEXT          | 用户原始问题                  |
| user\_contact | TEXT          | 邮箱/电话/用户ID              |
| created\_at   | TIMESTAMP     | 创建时间                    |
| status        | TEXT          | open / pending / closed |
| meta          | JSONB         | 置信度、匹配证据等               |

**chats**

| 字段          | 类型            | 说明               |
| ----------- | ------------- | ---------------- |
| id          | UUID / SERIAL | 主键               |
| session\_id | TEXT          | 会话标识（前端存储）       |
| role        | TEXT          | user / assistant |
| content     | TEXT          | 消息内容             |
| created\_at | TIMESTAMP     | 发送时间             |

---

## API 约定

* `POST /chat/ask`

  * 请求：`{ sessionId, message, userContact? }`
  * 响应：`{ answer, usedKbSnippets: [...], confidence, ticketId? }`
* `GET /tickets`

  * 响应：`[{ id, question, status, createdAt, userContact }]`

> 若 `confidence < ANSWER_CONFIDENCE_THRESHOLD` 或未命中知识库，则创建工单并返回 `ticketId`。

---

## 知识库准备

1. 从 **约 10 个 URL** 抽取 FAQ/产品文档，清洗为纯文本
2. 合并到 `data/knowledge_base.txt`（< 500KB）
3. 后端加载为嵌入索引 / 关键词索引（任选）

> 作业提示“知识库可用若干网页保存为文本文件，体量较小，可不使用专门数据库”。

---

## 演示与评审清单

在评审会前准备（建议在 README 顶部放置**短要点**）：

* 技术与架构取舍：为何选该栈与简化点
* 端到端 Demo：回答命中、回答未命中触发工单
* 测试结论：单测与 E2E 的核心断言
* 待改进清单：下一步会做什么

> 作业要求“准备要点而非完整版文档；能解释实现选择与测试结果”。

---

## 加分项想法

* **检索增强生成 (RAG)**：BM25 + 向量混检，片段高亮与可追溯引用
* **人工接管入口**：工单创建后可@客服、邮件/Slack 通知
* **反馈闭环**：客服关闭工单时将答案回灌知识库
* **会话存档**：每条回答保留引用证据与评分，便于离线评估
* **模拟测试**：大批量问题回放，对“命中率/转工单率/平均答复时间”做报表

---

## 来源与要求

* 作业目标：实现**知识库驱动的 AI FAQ**，**无法回答则生成工单**，提供**简易工单页**，并有**端到端测试**与**README 本地运行说明**；代码提交到 GitHub 并共享评审账号。
* 技术栈：建议（非强制）使用 Vue/React、FastAPI/Go、任意关系型或 KV 数据库；LLM 任意，重点在**集成能力**。
* 评估维度：功能是否达标、关键功能测试是否充分、能否清晰解释技术决策。

---

## License

本项目默认使用 MIT License（可按需替换）。
