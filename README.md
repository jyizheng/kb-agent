# Customer FAQ System — README (Django 版本)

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

> 当前仓库已实现：Django + Django REST Framework + 简单 TF‑IDF 知识库检索 + 置信度兜底创建工单。前端（可选）尚未提供，本 README 着重后端能力，可用任意 HTTP Client（curl / Postman）演示。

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
[Client (curl / future React UI)]
      |
      v
[Django REST API]
   ├─ /api/chat/ask  (检索 + 回答 + 低置信度建工单)
   ├─ /api/tickets   (工单列表)
   |
   ├─ 知识检索: TF-IDF (scikit-learn)
   └─ LLM 可选: OpenAI (存在 API Key 时调用)
      |
      v
[SQLite/PostgreSQL]
   ├─ api_ticket
   └─ api_chatmessage
```

* **检索实现**：加载 `data/knowledge_base.txt`，以段落（空行分隔）切分，使用 TF‑IDF( char ngram ) + 余弦相似度。
* **置信度**：取第一命中片段相似度作为 confidence；若 `< ANSWER_CONFIDENCE_THRESHOLD` 则触发建工单。
* **LLM 可插拔**：设置 `OPENAI_API_KEY` 且有命中片段时，用片段拼接提示词调用 OpenAI（默认关闭）。

---

## 技术栈与版本

* Backend：Python 3.12 + Django 5 + Django REST Framework
* Retrieval：scikit-learn TF‑IDF
* DB：默认 SQLite（可切换 PostgreSQL）
* Test：pytest + pytest-django（已包含 3 个核心测试）
* Optional LLM：OpenAI Chat Completions (仅在配置 Key 时)

---

## 快速开始

### 1) 克隆与安装

```bash
git clone <your-repo-url> faq-system
cd faq-system
```

```bash
git clone <your-repo-url> kb-agent
cd kb-agent

# 后端依赖安装
python -m venv backend/.venv && source backend/.venv/bin/activate
pip install -r backend/requirements.txt
cp backend/.env.example backend/.env   # 根据需要填入 OPENAI_API_KEY / DATABASE_URL

# 迁移数据库
python backend/faqsite/manage.py migrate

# (可选) 创建管理员
python backend/faqsite/manage.py createsuperuser
```

### 2) 启动开发服务器

```bash
source backend/.venv/bin/activate
python backend/faqsite/manage.py runserver 8000
```

访问接口示例：

```bash
# 命中知识库（不创建工单）
curl -X POST http://127.0.0.1:8000/api/chat/ask \
      -H 'Content-Type: application/json' \
      -d '{"sessionId":"s1","message":"请问退款流程是什么"}' | jq

# 未命中 / 低置信度（创建工单）
curl -X POST http://127.0.0.1:8000/api/chat/ask \
      -H 'Content-Type: application/json' \
      -d '{"sessionId":"s2","message":"火星移民政策是什么","userContact":"user@example.com"}' | jq

# 获取工单列表
curl http://127.0.0.1:8000/api/tickets | jq
```

---

## 配置说明

**后端 `.env` 示例：**

```
DJANGO_DEBUG=1
SECRET_KEY=dev-secret-key-change-me
ALLOWED_HOSTS=*
KB_PATH=backend/faqsite/data/knowledge_base.txt
ANSWER_CONFIDENCE_THRESHOLD=0.2
# 可选
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
# PostgreSQL 示例 (留空则使用 SQLite)
# DATABASE_URL=postgres://user:pass@localhost:5432/faq
```

（当前仓库未包含前端；如将来添加 React/Vite，可设置 `VITE_API_BASE=http://localhost:8000`）

---

## 运行与开发

* **知识库更新**：替换或编辑 `backend/faqsite/data/knowledge_base.txt`（段落间空行分隔）。
* **检索策略**：字符 n-gram (1,2) TF‑IDF，简单、快速、适合中文且无需分词。
* **置信度阈值**：`settings.ANSWER_CONFIDENCE_THRESHOLD`（默认 0.2）。
* **可选 LLM**：设置 OPENAI_API_KEY 后，对命中片段再调用模型润色回答。
* **国际化/时区**：语言 `zh-hans`，时区 `Asia/Shanghai`。

---

## 测试

### 单元测试（后端）

```bash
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
backend/
      requirements.txt
      .env.example
      faqsite/
            manage.py
            faqsite/ (项目 settings / urls)
            api/
                  models.py        # Ticket / ChatMessage
                  kb.py            # TF-IDF 段落检索
                  llm.py           # 检索+可选 LLM
                  serializers.py
                  views.py         # ChatAskView / TicketListView
                  urls.py
                  migrations/
            data/knowledge_base.txt
            tests/
                  test_chat.py     # 覆盖：命中不建单 + 未命中建单 + 列表
pytest.ini
README.md
```

---

## 数据模型

**tickets**

| 字段 | 类型 | 说明 |
| ---- | ---- | ---- |
| id | Auto / SERIAL | 主键 |
| question | TEXT | 用户原始问题 |
| user_contact | VARCHAR | 联系方式 (可空) |
| created_at | DATETIME | 创建时间 (auto_add) |
| status | VARCHAR | open/pending/closed (默认 open) |
| meta | JSON | 置信度、检索证据 |

**chats**

| 字段 | 类型 | 说明 |
| ---- | ---- | ---- |
| id | Auto / SERIAL | 主键 |
| session_id | VARCHAR | 会话标识（前端生成） |
| role | VARCHAR | user / assistant |
| content | TEXT | 消息内容 |
| created_at | DATETIME | 创建时间 |

---

## API 约定

* `POST /api/chat/ask`

  * 请求：`{ sessionId, message, userContact? }`
  * 响应：`{ answer, usedKbSnippets: [...], confidence, ticketId? }`
* `GET /api/tickets`

  * 响应：`[{ id, question, status, createdAt, userContact }]`

> 若 `confidence < ANSWER_CONFIDENCE_THRESHOLD` 或未命中知识库，则创建工单并返回 `ticketId`。

---

## 知识库准备

1. 收集约 10 个 FAQ / 产品文档页面内容清洗为文本。
2. 段落之间保留一个空行，放入 `backend/faqsite/data/knowledge_base.txt`。
3. 重启或首次调用接口自动加载；若修改文件，可重启服务快速刷新（当前未实现自动热 reload）。

> 作业提示“知识库可用若干网页保存为文本文件，体量较小，可不使用专门数据库”。

---

## 演示与评审清单

在评审会前准备（建议在 README 顶部放置**短要点**）：

* 技术取舍：简化为 TF‑IDF + 阈值，便于展示逻辑链路；LLM 非强制。
* Demo 路径：命中问题 → 返回片段；陌生问题 → 建工单并返回 ticketId。
* 测试覆盖：`test_chat.py` 内 3 条测试确保主路径正确。
* 待改进：向量检索/混合检索、分页/过滤工单、会话上下文拼接、前端界面。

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
