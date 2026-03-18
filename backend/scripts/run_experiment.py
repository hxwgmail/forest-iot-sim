#!/usr/bin/env python3
"""基准实验: 100 节点 × 2000 轮 LEACH + CSMA/CA

This script validates the simulation engine works end-to-end
with realistic parameters from classic LEACH paper.

Usage:
    cd backend && python scripts/run_experiment.py
"""

import sys
import time

# Ensure we can import app modules
sys.path.insert(0, '.')

from app.models.schemas import SimulationConfig, Position
from app.simulation.engine import SimulationEngine


def run_baseline_experiment() -> None:
    """Run baseline experiment with 100 nodes and 2000 rounds."""
    config = SimulationConfig(
        area_width=200.0,
        area_height=200.0,
        num_sensors=100,
        num_uav=0,
        num_ugv=0,
        sink_position=Position(100.0, 100.0, 0.0),
        initial_energy=0.5,
        mac_protocol="csma_ca",
        routing_protocol="leach",
        max_rounds=2000,
        packet_size=4000,
    )

    print("=" * 60)
    print("林区 IoT 仿真基准实验")
    print("Forest IoT Simulation Baseline Experiment")
    print("=" * 60)
    print(f"节点数: {config.num_sensors}")
    print(f"区域: {config.area_width} x {config.area_height} m")
    print(f"Sink 位置: ({config.sink_position.x}, {config.sink_position.y})")
    print(f"初始能量: {config.initial_energy} J")
    print(f"MAC 协议: {config.mac_protocol}")
    print(f"路由协议: {config.routing_protocol}")
    print(f"最大轮次: {config.max_rounds}")
    print(f"数据包大小: {config.packet_size} bits")
    print("=" * 60)

    print("\n正在运行仿真...")
    start = time.time()
    engine = SimulationEngine(config, seed=42)
    result = engine.run_all()
    elapsed = time.time() - start

    print(f"\n✅ 仿真完成! 耗时: {elapsed:.2f} 秒")
    print("-" * 60)
    print("【关键指标】")
    print(f"  实际轮次: {result.rounds_completed}")
    print(f"  FND (首个节点死亡): 第 {result.fnd_round} 轮")
    print(f"  LND (最后节点死亡): 第 {result.lnd_round} 轮")
    print(f"  网络生存期: {result.lnd_round - result.fnd_round} 轮 (FND→LND)")
    print("-" * 60)
    print("【数据传输】")
    print(f"  数据包送达: {result.packets_delivered}")
    print(f"  数据包丢弃: {result.packets_dropped}")
    total_packets = result.packets_delivered + result.packets_dropped
    if total_packets > 0:
        loss_rate = result.packets_dropped / total_packets * 100
        print(f"  丢包率: {loss_rate:.1f}%")
    print(f"  平均延迟: {result.avg_delay * 1000:.2f} ms")
    print(f"  吞吐量: {result.throughput:.2f} bps ({result.throughput/1000:.2f} kbps)")
    print("-" * 60)

    # 存活节点曲线
    print("\n【存活节点曲线】(每 200 轮采样)")
    alive = result.alive_nodes_per_round
    for i in range(0, len(alive), 200):
        bar_len = alive[i] // 2
        bar = "█" * bar_len + "░" * (50 - bar_len)
        print(f"  Round {i:>5}: {alive[i]:>3} |{bar}|")

    # 最后几轮
    if len(alive) > 0:
        print(f"  Round {len(alive)-1:>5}: {alive[-1]:>3} |{'█' * (alive[-1]//2)}{'░' * (50 - alive[-1]//2)}|")

    print("\n" + "=" * 60)
    print("实验完成!")
    print("=" * 60)


if __name__ == "__main__":
    run_baseline_experiment()
