<div align="center">

# 数据灵犀 · SQL Copilot

**用中文探索数据库，从一个问题到一张图表。**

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

[核心功能](#核心功能) · [效果展示](#效果展示) · [系统架构](#系统架构) · [多智能体工作流](#多智能体工作流) · [快速部署](#快速部署) · [项目结构](#项目结构)

</div>

**数据灵犀** 是一款基于 LangGraph 的多智能体 Text-to-SQL 应用。你可以用自然语言查询多个业务数据库，在同一个会话里查看数据、核对 SQL、切换图表，再沿着刚才的分析继续追问。

![数据灵犀工作台，按区域对比销售额，左侧可切换历史会话](docs/analysis.png)

*本页截图来自本地运行的项目界面，使用模拟的零售数据和查询响应。*

## 核心功能

| 能力 | 使用场景 |
| --- | --- |
| **自然语言查询** | 用中文描述日期、指标和分组方式。系统选择数据源，生成、校验并执行 SQL。 |
| **多轮分析** | 先问「各区域销售额是多少」，再问「只看华东，按周拆分」。模型会参考前面的对话。 |
| **多数据源管理** | 接入 MySQL、PostgreSQL、Oracle 或 SQL Server，按需同步表，补充表名和字段的业务含义。 |
| **表结构检索** | 结合字段注释和向量检索，为模型筛选与问题相关的表结构。 |
| **可视化与导出** | 切换表格、柱状图、折线图和饼图，选择坐标轴，导出 Excel 明细或 PNG、JPG 图表。 |
| **查询复核** | 查看执行进度、复制 SQL、回看历史会话，使用自定义提示词生成结果摘要。 |

## 效果展示

> 按区域统计 2026 年 5 月已支付订单的实付金额和订单数，按金额从高到低排列。

上图中，华东与华南合计贡献了 **51.7%** 的实付金额。准备把这个数字写进月报时，可以切换到 SQL 视图，确认统计用的是支付时间，订单数也按订单编号去重。

![同一次查询的 SQL 视图，展示支付时间范围、订单状态和去重方式](docs/sql.png)

下一步可以追问「华东的销售额更高，是因为订单更多，还是客单价更高？」在同一个会话里补充计算口径，继续比较两个区域。

## 系统架构

![Vue 客户端通过 FastAPI 连接 LangGraph 工作流，分别访问应用库、模型服务、向量索引与业务库](docs/architecture.svg)

**应用数据和业务数据分开管理。** 应用侧 MySQL 保存数据源配置、表结构和会话记录。执行查询时，系统连接所选业务库。FastAPI 通过 `POST /multi-agent/query/stream` 以 SSE 推送执行进度和结果摘要。

**表结构按需检索。** 选中不超过 5 张表时，模型直接使用全部已选表结构。超过 5 张时，系统使用阿里云百炼生成查询向量，从 ChromaDB 检索相关表。检索失败或命中不足 5 张时，系统回退到全部已选表。

## 多智能体工作流

LangGraph 将一次查询拆成五个节点。表结构和对话历史参与 SQL 生成，校验结果决定是否继续执行。

```mermaid
flowchart LR
    A["01 选择数据源"] --> B["02 生成 SQL"]
    B --> C{"03 校验 SQL"}
    C -->|通过| D["04 优化 SQL"]
    D --> E["05 执行查询"]
    C -->|失败| F["结束并返回校验信息"]
    classDef agent fill:#eef4ff,stroke:#5484db,color:#153a78
    classDef check fill:#fff7db,stroke:#c49328,color:#785010
    classDef success fill:#dcfce7,stroke:#27936b,color:#115438
    classDef stop fill:#fff1f2,stroke:#dc7981,color:#942c40
    class A,B,D agent
    class C check
    class E success
    class F stop
```

工作流的[节点和分支](backend/app/multi_agent/analysis/graph.py)集中定义在一处。查询完成后，[流式接口](backend/app/api/multi_agent.py)再根据结果生成摘要，前端将摘要、数据和 SQL 放在同一条回答中。

## 快速部署

准备 Python、Node.js、MySQL 和 DeepSeek API Key。使用表结构向量检索时，还需配置阿里云百炼 API Key。完整配置见 [环境变量模板](backend/.env.example)。

> [!IMPORTANT]
> 当前版本适合本地演示。登录密码以明文保存，请使用独立的测试密码。生成的 SQL 会在业务库执行，请仅使用只读账号。问题和表结构可能发送给外部模型服务，请使用脱敏数据。

<details>
<summary><strong>展开安装与启动步骤（PowerShell）</strong></summary>

本地使用 Python 3.13。Node.js 请选择 20.19 及以上的 20.x 版本，或 22.12 及以上版本。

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

</details>

## 项目结构

| 要调整的功能 | 从这里开始 |
| --- | --- |
| 工作流节点和校验分支 | [graph.py](backend/app/multi_agent/analysis/graph.py) |
| 数据源选择、SQL 生成与执行 | [agents](backend/app/multi_agent/agents/) |
| 表结构检索和向量存储 | [RAG](backend/app/multi_agent/RAG/) |
| 模型与向量服务 | [llm_util.py](backend/app/utils/llm_util.py) · [embedding_util.py](backend/app/utils/embedding_util.py) |
| API 路由与数据库模型 | [api](backend/app/api/) · [models](backend/app/models/) |
| 查询页面与结果展示 | [MultiAgentView.vue](frontend/src/views/MultiAgentView.vue) · [DataDisplay.vue](frontend/src/components/DataDisplay.vue) |
