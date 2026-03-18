# Forest IoT Sim 项目进度报告

> 更新时间: 2026-03-19

## 项目目标

- 构建林区物联网生态监测网络的数据汇聚仿真系统
- 实现 MAC 层通信 + 多跳路由 + 数据汇聚的全流程仿真
- 支持多策略对比（LEACH vs PEGASIS vs 最小能耗路由）
- 3D 可视化 + 性能指标图表

---

## 当前状态: Round 3 完成 ✅

### Round 1 — 项目搭建 ✅

| 窗口 | 任务 | 状态 |
|------|------|------|
| W1 | 后端脚手架 + 仿真引擎骨架 + 核心数据结构 | ✅ |
| W2 | 前端脚手架 + 4 个页面 + 路由 | ✅ |
| W3 | API 路由 + Makefile + 测试框架 | ✅ |

### Round 2 — 仿真核心 ✅

| 模块 | 任务 | 状态 |
|------|------|------|
| MAC 层 | CSMA/CA 协议实现 | ✅ |
| 路由层 | LEACH 协议实现 | ✅ |
| 汇聚层 | 简单数据汇聚（平均值） | ✅ |
| 引擎 | 完整仿真循环（6 阶段） | ✅ |
| 验证 | 100 节点 × 2000 轮基准实验 | ✅ |

### Round 3 — 协议扩展 + 对比实验 ✅

| 模块 | 任务 | 状态 |
|------|------|------|
| MAC 层 | TDMA 协议实现 | ✅ |
| 路由层 | PEGASIS 协议实现 | ✅ |
| 路由层 | 最小能耗路由实现 | ✅ |
| 引擎 | 协议切换支持 (6种组合) | ✅ |
| 对比 | 6 协议组合对比实验脚本 | ✅ |
| API | 对比分析接口 POST /api/analysis/compare | ✅ |
| 前端 | ECharts 能耗曲线图 | ✅ |
| 前端 | 协议对比页面 ComparePage | ✅ |

---

## 协议对比实验结果

```
配置: 100 节点, 200×200m, 0.5J 初始能量, 2000 轮, seed=42
总耗时: 10.74 秒
```

| MAC | 路由 | FND | LND | 丢包率 | 吞吐量 (kbps) |
|-----|------|-----|-----|--------|---------------|
| CSMA/CA | LEACH | 741 | 2000 | 86.4% | 29.91 |
| CSMA/CA | PEGASIS | 32 | 2000 | 95.3% | 1.70 |
| CSMA/CA | min_energy | 15 | 2000 | 74.8% | 15.49 |
| TDMA | LEACH | **818** | 1745 | 85.5% | **33.80** |
| TDMA | PEGASIS | 52 | 1769 | 95.4% | 1.82 |
| TDMA | min_energy | 23 | 1924 | 76.4% | 15.10 |

**关键发现:**
- 最优 FND: **TDMA + LEACH** (Round 818)
- 最差 FND: CSMA/CA + min_energy (Round 15)
- FND 差异: 803 轮 — **论文核心数据支撑**
- LEACH 簇结构明显优于链式/逐跳路由在生存期上的表现

---

## 开题报告技术承诺完成情况

| 编号 | 承诺技术 | 状态 | 说明 |
|------|---------|------|------|
| T1 | 多源数据仿真生成（传感器/无人机/无人车） | ✅ | `data_gen.py` 实现 |
| T2 | MAC 层通信竞争机制（CSMA/CA, TDMA） | ✅ | CSMA/CA + TDMA 完成 |
| T3 | 多跳路由协议（LEACH, PEGASIS, 最小能耗） | ✅ | 3 种协议全部实现 |
| T4 | 数据汇聚策略 + 优化算法（IGA-BACA, LO） | 🔧 | 简单汇聚 ✅, 优化算法待实现 |
| T5 | 节点能耗模型 | ✅ | `energy.py` (first-order radio model) |
| T6 | 云端数据存储（MySQL + Neo4j） | ⏳ | 数据库连接待实现 |
| T7 | 性能指标评估（FND/LND/延迟/丢包率） | ✅ | `engine.py` + 对比 API |
| T8 | 3D 林区可视化 + 网络拓扑展示 | 🔧 | ECharts 曲线 ✅, Three.js 待实现 |
| T9 | 自定义数据分析（异常检测/趋势分析） | ⏳ | 待实现 |

---

## 测试覆盖

```
Total: 103 tests passed

test_aggregation.py:   6 tests ✅ (简单汇聚)
test_api.py:           8 tests ✅ (API 端点 + 对比接口)
test_channel.py:       8 tests ✅ (信道模型)
test_energy.py:        7 tests ✅ (能耗模型)
test_engine.py:       17 tests ✅ (仿真引擎 + 协议组合)
test_mac.py:           7 tests ✅ (CSMA/CA)
test_min_energy.py:    8 tests ✅ (最小能耗路由)
test_node.py:          9 tests ✅ (节点)
test_pegasis.py:      10 tests ✅ (PEGASIS)
test_routing.py:       9 tests ✅ (LEACH)
test_schemas.py:       6 tests ✅ (数据模型)
test_tdma.py:          8 tests ✅ (TDMA)
```

---

## 待办任务

### P1 - Round 4（可视化增强）
- [ ] Three.js 3D 林区场景
- [ ] 拓扑变化动画

### P2 - Round 5+（优化 + 存储）
- [ ] IGA-BACA 优化算法
- [ ] 狮子优化算法 (LO)
- [ ] MySQL + Neo4j 集成
- [ ] 异常检测模块
- [ ] 论文撰写

---

## 文件结构

```
zyc/
├── backend/                      ✅ Python FastAPI 后端
│   ├── app/
│   │   ├── api/routes.py         ✅ 仿真 API (5 端点 + 对比接口)
│   │   ├── models/schemas.py     ✅ 数据模型 + 对比请求/响应
│   │   ├── simulation/
│   │   │   ├── engine.py         ✅ 仿真引擎 (协议切换)
│   │   │   ├── node.py           ✅ 节点模型
│   │   │   ├── energy.py         ✅ 能耗模型
│   │   │   ├── channel.py        ✅ 信道模型
│   │   │   ├── data_gen.py       ✅ 数据生成
│   │   │   ├── mac/
│   │   │   │   ├── csma_ca.py    ✅ CSMA/CA 协议
│   │   │   │   └── tdma.py       ✅ TDMA 协议
│   │   │   └── routing/
│   │   │       ├── leach.py      ✅ LEACH 协议
│   │   │       ├── pegasis.py    ✅ PEGASIS 协议
│   │   │       └── min_energy.py ✅ 最小能耗路由
│   │   └── aggregation/
│   │       └── simple_agg.py     ✅ 简单汇聚
│   ├── tests/                    ✅ 103 个测试
│   ├── scripts/
│   │   ├── run_experiment.py     ✅ 基准实验脚本
│   │   └── run_comparison.py     ✅ 协议对比脚本
│   └── requirements.txt          ✅ 12 个依赖
│
├── frontend/                     ✅ Vue 3 + Vite 前端
│   ├── src/
│   │   ├── views/
│   │   │   ├── HomePage.vue      ✅ 首页
│   │   │   ├── SimConfigPage.vue ✅ 仿真配置
│   │   │   ├── SimRunPage.vue    ✅ 运行页面
│   │   │   ├── ResultPage.vue    ✅ 结果分析 + ECharts
│   │   │   └── ComparePage.vue   ✅ 协议对比页面
│   │   ├── router/               ✅ 路由配置 (5 页面)
│   │   ├── api/                  ✅ API 封装 + compareProtocols
│   │   └── App.vue               ✅ 导航栏 (含协议对比)
│   └── package.json              ✅ 依赖配置
│
├── Makefile                      ✅ 开发命令
├── CLAUDE.md                     ✅ 项目上下文
├── PROGRESS.md                   ✅ 本文件
└── .gitignore                    ✅ 忽略配置
```

---

## Git 提交历史

```
b819c2e feat(simulation): TDMA + PEGASIS + 最小能耗路由 + 引擎协议切换
078ed2a feat: 基准实验验证 + API 联调 + 进度更新
4115997 feat(simulation): CSMA/CA + LEACH + 数据汇聚 + 仿真引擎实现
3bad49d feat: API 路由 + Makefile + 集成测试
adc1adc feat(frontend): 初始化前端 + 4 页面 + 路由 + API 层
c5117a3 feat(backend): 初始化后端脚手架 + 仿真引擎骨架
```
