# TODO / 待办改进清单

> 已实现的基础功能：Django REST API (`/api/chat/ask`, `/api/tickets`)、TF‑IDF 知识库检索、置信度阈值自动建工单、基础测试（命中/未命中/工单列表）。

## ✅ 已完成 (Done)
- [x] Django 项目与 API 应用初始化
- [x] Ticket / ChatMessage 模型与迁移
- [x] TF‑IDF (char 1-2 ngram) 段落检索
- [x] 置信度阈值触发建工单逻辑
- [x] OpenAI 可选集成占位（有 Key 时调用）
- [x] 核心测试 3 条：命中不建单 / 未命中建单 / 工单列表
- [x] README（Django 版）

## 🧭 进行中 / 近期计划 (Planned / Backlog)

| 优先级 | 任务 | 描述 / 验收标准 |
| ------ | ---- | --------------- |
| High | 向量检索与混合检索 | 引入 sentence-transformers 生成向量；结合 TF‑IDF（加权融合得分）；命中准确率提升（主观评估 or 回放集 > Baseline）。|
| High | 会话多轮上下文 | `/api/chat/ask` 拼接最近 N 条对话（限制总 token/字数）；测试：连续追问仍保持引用相关片段。 |
| High | 工单状态生命周期 API | 新增 `PATCH /api/tickets/{id}` 支持修改 `status` (open→pending→closed)；验证权限（简化可直接允许）。 |
| High | 前端基础界面 | React/Vite：Chat 页面+Tickets 页面；可发送消息、查看回答/工单号、浏览工单列表。 |
| Medium | 分页与过滤 | `/api/tickets` 支持分页、状态过滤；默认按 `created_at desc`。 |
| Medium | 知识库热加载 | 文件变更监听（watchdog）或定时 hash 检测；无需重启即可刷新内存索引。 |
| Medium | 评分与调试输出 | 返回每个 usedKbSnippets 的相似度；可选 debug 模式附带。 |
| Medium | 阈值自适应 | 采集最近 M 次命中/建单记录，动态调整阈值使建单率落在目标区间（例如 15%±5%）。 |
| Medium | 工单搜索 | 简易全文检索（SQLite FTS5 / PostgreSQL tsvector）按 `question` 关键词过滤。 |
| Low | Docker 化 | 提供 `Dockerfile` + `docker-compose.yml` (web + pg)；一键启动。 |
| Low | OpenAI 流式响应 | 若启用 LLM，支持流式返回（SSE / chunk）。 |
| Low | 健康与指标 | `/healthz` + Prometheus 指标（请求计数 / 建单率 / 平均响应时间）。 |
| Low | 国际化扩展 | 英文界面/回答，支持语言检测选择知识库。 |

## 🧪 测试与质量提升
- [ ] 增加：检索函数独立单测（命中顺序 / 空查询返回）
- [ ] 增加：Ticket 状态流转测试（open→pending→closed）
- [ ] 增加：会话上下文测试（第二次提问引用上一轮）
- [ ] 增加：高并发（并发 20 次 ask）不重复建相同 ticket（必要时去重策略）
- [ ] 基准集评估脚本（输入问题列表 → 输出命中率 / 平均 confidence / 建单率）

## 🔐 安全与运维
- [ ] SECRET_KEY / DEBUG 生产模式校验（启动时警告）
- [ ] 简单速率限制（根据 IP / session）防止滥用
- [ ] 跨域策略：上线后只允许受信任前端域名
- [ ] 日志结构化 JSON（搜索/分析）

## ♻️ 反馈与学习闭环
- [ ] 关闭工单时将最终答案（客服填写）写回知识库候选队列
- [ ] 定期人工审核并合并到主 `knowledge_base.txt`

## 📈 可观测性与分析
- [ ] 统计面板：命中率 / 建单率 / 平均响应时间 / Top 未覆盖问题
- [ ] 导出近 7 天新建工单 CSV

## 🚀 未来可能扩展
- [ ] 多知识库分组（产品 / 售后 / 物流）+ 自动路由
- [ ] 向量数据库（Chroma / pgvector / Milvus）替代内存向量
- [ ] RLHF / 反馈打分收集（thumbs up/down）
- [ ] 权限：区分客服与访客（JWT / Session）

## 维护说明
更新本文件时保持：
1. 新任务加到“Planned”并标注优先级。
2. 任务完成移至“已完成”或打勾。
3. 避免过度模糊描述，提供最小可验证条件。

---
最后更新：自动生成于首次 Django 基线实现完成后。