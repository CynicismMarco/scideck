# SciDeck

科研数据与模型工作台。一个仓库包含后端 API、Vue 3 前端和模型服务三端。

SciDeck 把“数据集登记、模型目录、在线预测、历史记录”四件事收敛成一条可演示的完整链路：

- **backend**：FastAPI + SQLAlchemy，负责数据集、预测记录、仪表盘和模型目录代理。
- **ml-service**：FastAPI + FastMCP，从 JSON 定义加载模型，提供模型列表、单次/批量预测接口，并把能力暴露为 MCP 工具。
- **frontend**：Vue 3 + Vite + Element Plus，提供仪表盘、数据集、模型目录和在线预测四个页面。

默认使用 SQLite，无需额外数据库；首次启动会自动写入一条示例数据集，ML 服务自带一个线性示例模型。

## 架构

```text
┌──────────────┐      /api       ┌──────────────┐      /models /predict      ┌──────────────┐
│   frontend   │ ──────────────> │   backend    │ ─────────────────────────> │  ml-service  │
│ Vue 3 + Vite │                 │   FastAPI    │                            │   FastAPI    │
└──────────────┘                 │  SQLite      │                            │ models/*.json│
                                 └──────────────┘                            └──────────────┘
```

- 前端只访问 `/api`，开发环境由 Vite 代理，生产环境由 Nginx 代理到 backend。
- backend 是唯一写入 SQLite 的服务，保存数据集和每次预测的结果或错误。
- ml-service 保持无状态，模型定义放在 `ml-service/models/*.json`，重启即可加载。

## 目录结构

```text
scideck/
├── backend/
│   ├── src/scideck_backend/
│   │   ├── main.py               # 应用工厂
│   │   ├── api/                  # datasets / models / predictions / dashboard
│   │   ├── models.py             # SQLAlchemy 模型
│   │   ├── schemas.py            # Pydantic 契约
│   │   ├── seed.py               # 示例数据
│   │   └── services/ml_client.py # 调用 ML 服务
│   └── tests/
├── ml-service/
│   ├── src/scideck_ml/
│   │   ├── main.py               # 应用工厂
│   │   ├── registry.py           # 模型目录扫描
│   │   ├── predictors.py         # 线性预测器
│   │   └── schemas.py
│   ├── models/linear-demo.json
│   └── tests/
├── frontend/
│   ├── src/views/                # 四个页面
│   ├── src/api/                  # axios 封装
│   └── nginx.conf
├── docker-compose.yml
└── .github/workflows/ci.yml
```

## 快速开始

要求 Python 3.10+、Node.js 20+。

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -e "./backend[dev]" -e "./ml-service[dev]"
```

启动 ML 服务（在 `ml-service` 目录下运行，默认读取 `models/`）：

```bash
cd ml-service
uvicorn scideck_ml.main:create_app --factory --host 0.0.0.0 --port 8100
```

启动后端（项目根目录，默认 SQLite 文件为 `./scideck.db`）：

```bash
uvicorn scideck_backend.main:create_app --factory --host 0.0.0.0 --port 8000
```

启动前端：

```bash
cd frontend
npm install
npm run dev
```

打开 http://localhost:5173 。接口文档分别在 http://localhost:8000/docs 和 http://localhost:8100/docs。

## Docker Compose

```bash
docker compose up --build
```

| 服务 | 端口 | 说明 |
| --- | --- | --- |
| frontend | 8080 | Nginx 静态站点，`/api` 反向代理到 backend |
| backend | 8000 | 数据集与预测 API |
| ml-service | 8100 | 模型目录与预测 API |

后端数据保存在 `backend-data` 卷中的 `scideck.db`。

## API

### Backend

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/health` | 健康检查 |
| GET | `/api/datasets` | 数据集列表 |
| POST | `/api/datasets` | 新建数据集 |
| GET | `/api/datasets/{id}` | 数据集详情（含记录） |
| DELETE | `/api/datasets/{id}` | 删除数据集 |
| GET | `/api/models` | 代理 ML 服务的模型列表 |
| POST | `/api/predictions` | 调用模型并保存预测记录 |
| GET | `/api/predictions?limit=20` | 最近预测记录 |
| GET | `/api/dashboard/summary` | 仪表盘汇总 |

新建数据集示例：

```bash
curl -X POST http://localhost:8000/api/datasets \
  -H "Content-Type: application/json" \
  -d '{
    "name": "工艺实验批次",
    "description": "示例数据",
    "columns": [
      {"name": "temperature", "type": "number"},
      {"name": "time", "type": "number"}
    ],
    "records": [
      {"temperature": 100, "time": 10},
      {"temperature": 120, "time": 8}
    ]
  }'
```

发起预测：

```bash
curl -X POST http://localhost:8000/api/predictions \
  -H "Content-Type: application/json" \
  -d '{
    "model_name": "process-yield",
    "input": {"temperature": 100, "time": 10}
  }'
```

返回的 `output.prediction` 为模型输出；`status` 为 `success` 或 `failed`，失败原因保存在 `error` 中，预测历史仍会落库。

### ML 服务

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/health` | 健康检查 |
| GET | `/models` | 已注册模型 |
| POST | `/predict` | 执行一次预测 |
| POST | `/predict/batch` | 批量预测，逐行返回成功或失败 |

批量预测示例：

```bash
curl -X POST http://localhost:8100/predict/batch \
  -H "Content-Type: application/json" \
  -d '{
    "model_name": "process-yield",
    "inputs": [
      {"temperature": 100, "time": 10},
      {"temperature": 120, "time": 8}
    ]
  }'
```

### MCP 端点

ML 服务同时把能力暴露为 MCP 工具，端点为 `http://localhost:8100/mcp`（streamable-http 传输），可被任何 MCP 客户端或支持 MCP 的 LLM 直接调用：

| 工具 | 参数 | 说明 |
| --- | --- | --- |
| `list_models` | 无 | 返回已注册的模型列表 |
| `predict` | `model_name`、`input`、`version`（可选） | 对指定模型执行一次预测 |

```python
import asyncio
from fastmcp import Client

async def main():
    async with Client("http://localhost:8100/mcp") as client:
        result = await client.call_tool(
            "predict",
            {"model_name": "process-yield", "input": {"temperature": 100, "time": 10}},
        )
        print(result.data)

asyncio.run(main())
```

## 模型定义

`ml-service/models/linear-demo.json`：

```json
{
  "name": "process-yield",
  "version": "1.0.0",
  "description": "工艺参数到性能指标的线性示例模型",
  "type": "linear",
  "features": ["temperature", "time"],
  "coefficients": {
    "temperature": 0.6,
    "time": 1.5
  },
  "intercept": 30.0
}
```

预测公式为 `intercept + Σ(coefficient × feature)`。新增模型只需要在 `models/` 下放入同结构 JSON 并重启 ML 服务；缺少特征或传入非数值会返回 400，模型不存在返回 404。REST 的 `/predict`、`/predict/batch` 与 MCP 的 `predict` 工具复用同一个预测器。

当前实现刻意保持轻量：不包含模型训练、评估、动态注册/卸载接口和大型二进制模型，模型目录以 JSON 文件为唯一事实来源。需要接入真实模型时，在 `predictors.py` 中增加新的预测器，并在模型定义中扩展 `type` 即可。

## 配置

### Backend

| 环境变量 | 默认值 | 说明 |
| --- | --- | --- |
| `SCIDECK_DATABASE_URL` | `sqlite:///./scideck.db` | SQLAlchemy 连接串 |
| `SCIDECK_ML_SERVICE_URL` | `http://localhost:8100` | ML 服务地址 |
| `SCIDECK_ML_TIMEOUT` | `30` | 调用超时秒数 |
| `SCIDECK_CORS_ORIGINS` | `http://localhost:5173,http://localhost:8080` | 允许的前端来源 |
| `SCIDECK_SEED_DEMO_DATA` | `true` | 空库时写入示例数据集 |

### ML 服务

| 环境变量 | 默认值 | 说明 |
| --- | --- | --- |
| `SCIDECK_ML_MODEL_DIR` | `models` | 模型 JSON 目录 |

### 前端

| 环境变量 | 默认值 | 说明 |
| --- | --- | --- |
| `VITE_API_BASE_URL` | `/api` | 后端 API 前缀 |

## 开发与测试

```bash
pytest backend/tests ml-service/tests
ruff check backend/src backend/tests ml-service/src ml-service/tests
cd frontend && npm run build
```

测试覆盖数据集增删查、重复名称、预测成功/失败落库、仪表盘统计、示例数据、模型注册表和预测参数校验。前端以生产构建作为验证。

## 边界说明

SciDeck 是一个可运行的演示型平台，默认没有登录和权限体系，适合本地演示、原型验证和二次开发。生产部署时应至少补上：统一认证、接口限流、审计日志、数据库备份和 HTTPS 终止。项目不包含任何行业业务模块、企业内部系统对接或历史模型文件。

## English Summary

SciDeck is a three-part research data and model workbench: a FastAPI backend for dataset registration and prediction history, a Vue 3 + Element Plus frontend, and a FastAPI model service that loads model definitions from JSON, serves single and batch predictions over REST, and exposes the same capabilities as MCP tools at `/mcp`. It uses SQLite by default, seeds a demo dataset on first start, and ships with Docker Compose, tests, and GitHub Actions CI. The project is intentionally generic and licensed under Apache-2.0.

## License

Copyright 2026 Marco. Licensed under the [Apache License 2.0](LICENSE).
