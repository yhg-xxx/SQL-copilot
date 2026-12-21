# 数据灵犀 · SQL Copilot

用中文提问，追踪 SQL 的生成与执行过程，再用表格或图表查看结果。

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-1C3C3C?logo=langgraph&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?logo=langchain&logoColor=white)
![DeepSeek](https://img.shields.io/badge/DeepSeek-4D6BFE)
![ChromaDB](https://img.shields.io/badge/ChromaDB-F9BC2E)
![MySQL](https://img.shields.io/badge/MySQL-4479A1?logo=mysql&logoColor=white)
![Vue](https://img.shields.io/badge/Vue-3-42B883?logo=vuedotjs&logoColor=white)
![Element Plus](https://img.shields.io/badge/Element_Plus-409EFF)
![ECharts](https://img.shields.io/badge/Apache_ECharts-AA344D?logo=apacheecharts&logoColor=white)

[本地启动](#本地启动) · [第一次查询](#第一次查询) · [工作原理](#工作原理) · [开发入口](#开发入口)

> **适用范围**　当前版本适合本地开发和演示。登录密码以明文保存，请使用独立的测试密码。生成的 SQL 会在业务库执行，请仅连接只读测试账号。问题和表结构可能发送给外部模型服务，请使用脱敏数据。

## 本地启动

需要 Python（本地使用 3.13）、Node.js 20.19+（20.x）或 22.12+、MySQL，以及用于生成 SQL 的 DeepSeek API Key。表结构向量检索使用阿里云百炼。

### 1. 创建应用数据库

在 MySQL 中执行以下语句，并给应用账号授予该库的建表和读写权限。

```sql
CREATE DATABASE IF NOT EXISTS sql_copilot CHARACTER SET utf8mb4;
```

应用库保存用户、数据源配置和会话记录，FastAPI 启动时通过 SQLAlchemy 创建缺失的表。要使用预设总结模板，可在新库中执行 [初始化脚本](backend/init_summary_prompts.sql)。业务数据在登录后单独接入。

### 2. 配置后端

以下命令使用 PowerShell，从仓库根目录执行。

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

首次配置时将最后一条命令的输出填入本地 `.env` 的 `JWT_SECRET_KEY`。已有配置时跳过复制步骤。完整字段见 [配置模板](backend/.env.example)。

| 变量 | 用途 |
| --- | --- |
| `DB_HOST`、`DB_PORT`、`DB_NAME` | 应用库地址、端口和库名 |
| `DB_USER`、`DB_PASSWORD` | 应用库账号和密码 |
| `JWT_SECRET_KEY` | 登录令牌签名密钥，更换后需要重新登录 |
| `DEEPSEEK_API_KEY`、`DEEPSEEK_MODEL` | 模型密钥和账号可用的模型名 |
| `ALIYUN_EMBEDDING_API_KEY` | 将表结构和问题转换成向量，用于搜索相关表 |

请将真实密钥保留在本地环境中。配置变更后重启后端。

```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

打开 [接口文档](http://localhost:8000/docs) 检查服务是否就绪。

### 3. 启动前端

在仓库根目录打开另一个终端。

```powershell
cd frontend
npm ci
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

访问 [http://localhost:5173](http://localhost:5173)。前端默认请求 `http://localhost:8000`，开发时请保留这两个端口和主机名。

也可以在 `frontend` 目录运行 `npm run build`，构建结果会写入 `backend/static`。重启后端即可通过 [http://localhost:8000](http://localhost:8000) 打开页面。

## 第一次查询

假设测试库里有一张订单表，包含订单编号、支付时间、实付金额和订单状态。

1. 注册测试账号并登录，在数据源管理中填写只读连接信息，测试连接。
2. 勾选订单表并同步表结构。若字段名是缩写，可先补充业务含义。
3. 新建会话，输入下面的问题。

> 按支付日期统计上个月每天的已支付订单数和实付总额，按日期升序排列。

检查生成的 SQL 是否使用了支付时间、正确的状态值和日期范围。可以用折线图观察趋势，或将结果导出为 Excel 进行核对。

## 工作原理

```mermaid
flowchart LR
    Q[用户提问] --> D[选择数据源]
    D --> G[生成 SQL]
    S[相关表结构] --> G
    G --> V{校验通过?}
    V -->|否| F[返回校验信息]
    V -->|是| O[优化 SQL]
    O --> E[执行查询]
    E --> R[展示结果]
```

- **表结构检索**　选中表不超过 5 张时直接使用全部表结构。超过 5 张时尝试通过 ChromaDB 检索相关表。检索失败或命中不足 5 张时，回退到全部已选表。缩小勾选范围可以减少发给模型的无关字段。
- **执行进度**　LangGraph 编排查询步骤，前端通过 `POST /multi-agent/query/stream` 接收进度。需要一次性获取结果时可使用 `POST /multi-agent/query`。
- **会话管理**　保存提问和查询记录，支持通过提示词模板生成会话总结。

## 开发入口

| 要调整的功能 | 从这里开始 |
| --- | --- |
| 工作流节点和校验分支 | [graph.py](backend/app/multi_agent/analysis/graph.py) |
| 数据源选择、SQL 生成与执行 | [agents](backend/app/multi_agent/agents/) |
| 表结构检索和向量存储 | [RAG](backend/app/multi_agent/RAG/) |
| 模型与向量服务 | [llm_util.py](backend/app/utils/llm_util.py) · [embedding_util.py](backend/app/utils/embedding_util.py) |
| API 路由与数据库模型 | [api](backend/app/api/) · [models](backend/app/models/) |
| 查询页面与结果展示 | [MultiAgentView.vue](frontend/src/views/MultiAgentView.vue) · [DataDisplay.vue](frontend/src/components/DataDisplay.vue) |
