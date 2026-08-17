# Psychological Counseling System / 心理辅导系统（鹅企AI · GuinPen chaT）

A personal psychological counseling assistant with a FastAPI backend and a Vue 3 frontend. The assistant is branded as **鹅企AI (GuinPen chaT)** — a penguin companion for emotional support, not a clinical therapist.

个人心理辅导助手：FastAPI 后端 + Vue 3 前端。产品名为 **鹅企AI（GuinPen chaT）**，定位为情绪陪伴，而非临床诊疗。

Repository layout / 仓库结构：

```
PsychologicalCounselingSystem/
├── backend/     # FastAPI API
├── frontend/    # Vue 3 + Vite app
└── README.md
```

GitHub: https://github.com/NaOH-afk/PsychologicalCounselingSystem

---

## Features / 功能

### Backend / 后端
- User auth: email/password registration, email verification-code login, password login, JWT + Redis, logout
- 用户：邮箱/密码注册、验证码登录、密码登录、JWT（Redis）、登出
- History: session list/detail, keyword search, pin/unpin, soft delete, save turns, auto topic for new chats, rename topic
- 历史：会话列表/详情、关键词搜索、置顶、软删除、保存对话、新会话自动标题、重命名
- Chat (SSE): RAG over Chroma (vector + BM25 + RRF + rerank) with a Qwen-compatible LLM; short-term & long-term memory
- 对话（SSE）：Chroma RAG（向量检索 + BM25 + RRF + 重排）+ 通义兼容模型；短/长期记忆

### Frontend / 前端
- Vue 3 + Vite + Element Plus + Vue Router
- Login / chat UI, streaming replies, history sidebar integration with the backend APIs
- 登录与聊天界面，流式回复，历史会话与后端接口对接

---

## Quick Start / 快速开始

### Backend
1. Enter `backend/`, create a Python virtualenv, install dependencies (`fastapi`, `uvicorn`, `langchain*`, `chromadb`, etc.).
2. Copy `.env.example` to `.env` and fill MySQL, Redis, model paths, API keys, Chroma path, etc.
3. Prepare the vector store locally (e.g. run scripts under `create_data/`; keep `psychology_chroma/` / datasets out of git).
4. Run: `uvicorn main:app --host 127.0.0.1 --port 8000`

进入 `backend/`，配置虚拟环境与依赖，复制并填写 `.env`，本地构建向量库后启动上述命令。

### Frontend
1. Enter `frontend/`, run `npm install`.
2. Ensure API base URL / proxy points to `http://127.0.0.1:8000`.
3. Run: `npm run dev` (default Vite port, often `8080` or `5173`).

进入 `frontend/`，`npm install` 后 `npm run dev`，并保证请求地址指向后端。

---

## Notes / 说明
- Do **not** commit `.env`, `node_modules`, vector DB dumps, or large datasets.
- 请勿提交密钥、依赖目录、向量库落盘文件与大型数据集。
- Ollama may be used for topic / long-memory helpers; start it when those features are needed.
- 主题与长期记忆辅助可能依赖 Ollama，使用前请先启动。
