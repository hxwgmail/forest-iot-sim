# 林区物联网生态监测仿真系统 — Forest IoT Sim

> Claude Code 核心上下文文件。每次对话开始时自动读取。

---

## 项目背景

本科毕业设计，构建林区物联网生态监测网络的数据汇聚仿真系统。
通过软件仿真模拟 WSN 网络从数据生成→MAC通信→多跳路由→数据汇聚→云端分析的全流程。
**学生**: 周弈成（大数据22-2班，学号221002406）
**指导教师**: 罗传文（副教授）
**项目根目录**: `/Users/hxw/Projects/zyc`
**Python环境**: `cd backend && source venv/bin/activate`

---

## 技术栈

| 层 | 技术 |
|----|------|
| 后端 | Python 3.10+, FastAPI, SQLAlchemy, NumPy/SciPy |
| 前端 | Vue 3, Vite, Tailwind CSS, ECharts, Three.js |
| 仿真引擎 | 自研 Python WSN 仿真器（离散事件驱动） |
| MAC 层 | CSMA/CA, TDMA（可插拔） |
| 路由协议 | LEACH, PEGASIS, 最小能耗路由（可插拔） |
| 优化算法 | IGA-BACA, 狮子优化算法 LO |
| 数据库 | MySQL（结构化数据）, Neo4j（网络拓扑关系） |
| 可视化 | Three.js（3D林区场景）, ECharts（图表） |
| 硬件 | Apple M 系列 Mac |

---

## 项目结构

```
zyc/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── routes.py              # 仿真任务 API
│   │   │   ├── data_routes.py         # 数据查询/导出 API
│   │   │   └── analysis_routes.py     # 分析结果 API
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py              # 环境变量 & 配置
│   │   │   └── database.py            # MySQL + Neo4j 连接
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── schemas.py             # Pydantic 请求/响应模型
│   │   │   └── db_models.py           # SQLAlchemy ORM 模型
│   │   ├── simulation/
│   │   │   ├── __init__.py
│   │   │   ├── engine.py              # 仿真引擎（离散事件调度）
│   │   │   ├── node.py                # 节点模型（传感器/无人机/无人车）
│   │   │   ├── channel.py             # 无线信道模型（衰减/遮挡）
│   │   │   ├── energy.py              # 能耗模型
│   │   │   ├── data_gen.py            # 多源传感数据生成
│   │   │   ├── mac/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── base.py            # MAC 抽象基类
│   │   │   │   ├── csma_ca.py         # CSMA/CA 实现
│   │   │   │   └── tdma.py            # TDMA 实现
│   │   │   └── routing/
│   │   │       ├── __init__.py
│   │   │       ├── base.py            # 路由抽象基类
│   │   │       ├── leach.py           # LEACH 协议
│   │   │       ├── pegasis.py         # PEGASIS 协议
│   │   │       └── min_energy.py      # 最小能耗路由
│   │   ├── aggregation/
│   │   │   ├── __init__.py
│   │   │   ├── base.py               # 汇聚策略基类
│   │   │   ├── simple_agg.py         # 简单汇聚（均值/最大值）
│   │   │   └── optimized_agg.py      # IGA-BACA / LO 优化汇聚
│   │   ├── analysis/
│   │   │   ├── __init__.py
│   │   │   ├── anomaly.py            # 异常检测
│   │   │   ├── trend.py              # 趋势分析
│   │   │   └── metrics.py            # 性能指标计算
│   │   └── main.py                   # FastAPI 入口
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_node.py
│   │   ├── test_energy.py
│   │   ├── test_channel.py
│   │   ├── test_mac.py
│   │   ├── test_routing.py
│   │   ├── test_engine.py
│   │   ├── test_api.py
│   │   └── test_schemas.py
│   ├── scripts/
│   │   └── run_experiment.py         # 批量实验脚本
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── views/
│   │   │   ├── HomePage.vue          # 首页/项目介绍
│   │   │   ├── SimConfigPage.vue     # 仿真参数配置
│   │   │   ├── SimRunPage.vue        # 仿真运行（实时可视化）
│   │   │   └── ResultPage.vue        # 结果分析/对比
│   │   ├── components/
│   │   │   ├── ForestScene.vue       # Three.js 3D 林区场景
│   │   │   ├── TopologyGraph.vue     # 网络拓扑图
│   │   │   ├── MetricsChart.vue      # ECharts 性能图表
│   │   │   └── NodeTable.vue         # 节点状态表格
│   │   ├── api/
│   │   │   └── simulation.js         # Axios API 封装
│   │   └── router/
│   │       └── index.js
│   └── package.json
├── CLAUDE.md                          # 本文件
├── PROGRESS.md                        # 进度追踪
├── Makefile                           # 一键命令
└── .env                               # 环境变量（不提交git）
```

---

## 核心数据结构

```python
from dataclasses import dataclass, field
from typing import Optional, List, Tuple
from enum import Enum

class NodeType(Enum):
    SENSOR = "sensor"           # 地面传感器
    GATEWAY = "gateway"         # 网关节点
    UAV = "uav"                 # 无人机
    UGV = "ugv"                 # 无人车
    SINK = "sink"               # 汇聚节点

class NodeState(Enum):
    ACTIVE = "active"
    IDLE = "idle"
    SLEEP = "sleep"
    DEAD = "dead"

@dataclass
class Position:
    x: float
    y: float
    z: float = 0.0

@dataclass
class SensorNode:
    node_id: int
    node_type: NodeType
    position: Position
    energy: float                       # 剩余能量 (J)
    initial_energy: float               # 初始能量 (J)
    state: NodeState = NodeState.ACTIVE
    cluster_head: bool = False
    parent_id: Optional[int] = None     # 路由父节点
    data_buffer: List = field(default_factory=list)

@dataclass
class Packet:
    packet_id: int
    source_id: int
    dest_id: int
    data: dict                          # 传感数据
    size: int                           # 字节数
    timestamp: float                    # 仿真时间
    hops: int = 0
    dropped: bool = False

@dataclass
class SimulationConfig:
    area_width: float = 200.0           # 区域宽度 (m)
    area_height: float = 200.0          # 区域高度 (m)
    num_sensors: int = 100              # 传感器数量
    num_uav: int = 0                    # 无人机数量
    num_ugv: int = 0                    # 无人车数量
    sink_position: Position = field(default_factory=lambda: Position(100, 100))
    initial_energy: float = 0.5         # 初始能量 (J)
    mac_protocol: str = "csma_ca"       # csma_ca | tdma
    routing_protocol: str = "leach"     # leach | pegasis | min_energy
    max_rounds: int = 2000              # 最大轮次
    packet_size: int = 4000             # 数据包大小 (bits)

@dataclass
class SimulationResult:
    rounds_completed: int
    alive_nodes_per_round: List[int]
    energy_per_round: List[float]
    packets_delivered: int
    packets_dropped: int
    avg_delay: float
    fnd_round: int                      # First Node Dead
    lnd_round: int                      # Last Node Dead
    throughput: float
```

## 核心接口约定

```python
from abc import ABC, abstractmethod

class BaseMACProtocol(ABC):
    """MAC 层协议抽象基类"""
    @abstractmethod
    def try_transmit(self, node: SensorNode, packet: Packet, channel) -> bool:
        """尝试发送数据包，返回是否成功"""
        ...

    @abstractmethod
    def reset_round(self) -> None:
        """每轮重置 MAC 状态"""
        ...

class BaseRoutingProtocol(ABC):
    """路由协议抽象基类"""
    @abstractmethod
    def setup_phase(self, nodes: List[SensorNode], sink: SensorNode) -> None:
        """路由建立阶段（如 LEACH 的簇头选举）"""
        ...

    @abstractmethod
    def get_next_hop(self, node: SensorNode) -> Optional[int]:
        """获取下一跳节点 ID"""
        ...

    @abstractmethod
    def reset_round(self) -> None:
        """每轮重置路由状态"""
        ...

class BaseAggregationStrategy(ABC):
    """数据汇聚策略基类"""
    @abstractmethod
    def aggregate(self, packets: List[Packet]) -> Packet:
        """将多个数据包汇聚为一个"""
        ...
```

---

## API 端点

| 方法 | 端点 | 描述 |
|------|------|------|
| POST | /api/simulation/create | 创建仿真任务（传入配置） |
| POST | /api/simulation/{id}/start | 启动仿真 |
| GET  | /api/simulation/{id}/status | 仿真状态（进度/当前轮次） |
| GET  | /api/simulation/{id}/result | 获取仿真结果 |
| GET  | /api/simulation/{id}/topology | 获取网络拓扑 |
| GET  | /api/simulation/{id}/nodes | 获取节点列表及状态 |
| GET  | /api/data/timeseries/{id} | 时序数据查询 |
| GET  | /api/data/export/{id} | 导出 CSV/JSON |
| POST | /api/analysis/compare | 多策略对比分析 |
| GET  | /api/analysis/anomaly/{id} | 异常检测结果 |
| WS   | /ws/simulation/{id} | 实时仿真推送 |

FastAPI Swagger: http://localhost:8000/docs

---

## 常用命令

```bash
# 启动开发环境
cd /Users/hxw/Projects/zyc && make dev

# 后端单独启动
cd backend && source venv/bin/activate
uvicorn app.main:app --reload --port 8000

# 前端单独启动
cd frontend && npm run dev

# 测试
cd backend && pytest tests/ -q

# 代码检查
cd backend && ruff check app/

# 前端构建
cd frontend && npm run build
```

---

## 开发规范

### ⚠️ 必须遵守

1. **最小改动原则** — 只修改完成任务所需的最少代码
2. **改动后必须跑测试** — `cd backend && pytest tests/ -q`
3. **前端改动必须构建** — `cd frontend && npm run build`
4. **完成后必须 commit**
5. **不要破坏现有 API 契约** — 字段改名/删除需确认前端同步更新
6. **接口稳定性** — 保持 BaseMACProtocol / BaseRoutingProtocol / BaseAggregationStrategy 接口不变

### Python 规范

- 遵循 PEP 8，所有函数必须有 Google 风格 docstring 和完整 type hints
- 每个模块需有对应测试
- 不要用裸 `except`，异常处理要明确
- 仿真引擎中的随机数必须使用可控种子（`np.random.default_rng(seed)`）

### 前端规范

- Vue 组件使用 Composition API（`<script setup>`）
- API 调用统一使用 axios
- **外部链接用 `<a>` 标签，不用 `<router-link>`**

### Git Commit 规范

```
<type>(<scope>): <描述>

type:  feat | fix | refactor | test | docs | chore
scope: backend | frontend | simulation | api | viz | test
```

### 配置管理

环境变量放 `.env`（不提交 git）：

```
# 数据库
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=
MYSQL_DB=forest_iot_sim

NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=

# 仿真默认参数
DEFAULT_NUM_SENSORS=100
DEFAULT_AREA_SIZE=200
DEFAULT_INITIAL_ENERGY=0.5
DEFAULT_MAX_ROUNDS=2000
```

---

## 重要设计原则

1. **协议可插拔** — MAC 和路由协议设计为可替换接口，便于对比实验
2. **先跑通再优化** — 先实现 LEACH + CSMA/CA 基线，再加 PEGASIS/TDMA/优化算法
3. **仿真可复现** — 所有随机过程使用固定种子，结果可复现
4. **接口稳定** — 基类接口不变，内部实现可迭代
5. **测试驱动** — 每个仿真模块都要有单元测试

---

## 开题报告技术承诺清单

| 编号 | 承诺技术 | 实现文件 | 状态 |
|------|---------|---------|------|
| T1 | 多源数据仿真生成（传感器/无人机/无人车） | `simulation/data_gen.py` + `simulation/node.py` | ⏳ |
| T2 | MAC 层通信竞争机制（CSMA/CA, TDMA） | `simulation/mac/` | ⏳ |
| T3 | 多跳路由协议（LEACH, PEGASIS, 最小能耗） | `simulation/routing/` | ⏳ |
| T4 | 数据汇聚策略 + 优化算法（IGA-BACA, LO） | `aggregation/` | ⏳ |
| T5 | 节点能耗模型（发送/接收/空闲/休眠） | `simulation/energy.py` | ⏳ |
| T6 | 云端数据存储（MySQL + Neo4j） | `core/database.py` | ⏳ |
| T7 | 性能指标评估（FND/LND/延迟/丢包率/吞吐量） | `analysis/metrics.py` | ⏳ |
| T8 | 3D 林区可视化 + 网络拓扑展示 | `frontend/ForestScene.vue` | ⏳ |
| T9 | 自定义数据分析（异常检测/趋势分析） | `analysis/anomaly.py` + `analysis/trend.py` | ⏳ |

---

## Claude Code 工作规范

### 开发模式

使用 **Claude Code，3 窗口并行**。Token 宝贵，每个 prompt 要完整、自包含、聚焦单一任务。

### Prompt 模板

```
你是 zyc（林区物联网仿真系统）项目的开发工程师。先阅读项目根目录的 CLAUDE.md。

【背景】
[1-2句说明任务背景，写明关键路径/文件名]

【任务】（按顺序执行）
1. [具体步骤，动词开头，写明文件路径]
2. [具体步骤]
3. cd backend && pytest tests/ -q
4. cd frontend && npm run build  ← 仅有前端改动时加这步
5. git add -A && git commit -m "[type(scope): 描述]"

【约束】
- 最小改动原则
- [任务特有约束]

【完成后输出】
修改文件列表 + pytest 结果 + commit hash
```

### 窗口分工

| 窗口 | 定位 | 适合的任务类型 |
|------|------|---------------|
| W1 | 后端 + 仿真引擎 | 核心算法、仿真模块、协议实现 |
| W2 | 前端 + 可视化 | Vue组件、Three.js场景、ECharts图表 |
| W3 | API + 数据库 + 测试 | 路由、数据库、集成测试、文档 |

### 工作摘要模板（CC 完成后输出）

```
## 工作摘要
**完成**: [一句话]
**修改文件**:
- `path/file.py`: [改动说明]
**测试**: pytest XX passed ✅
**构建**: npm run build ✅
**Commit**: abc1234 "feat(simulation): ..."
**备注**: [需注意的事项]
```
