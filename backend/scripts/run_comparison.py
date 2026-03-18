#!/usr/bin/env python3
"""Protocol comparison experiment: 6 combinations of MAC x Routing.

Runs all combinations and exports results to JSON for analysis.

Usage:
    cd backend && python scripts/run_comparison.py
"""

import json
import sys
import time
from pathlib import Path
from typing import List, Dict, Any

# Ensure we can import app modules
sys.path.insert(0, '.')

from app.models.schemas import SimulationConfig, Position
from app.simulation.engine import SimulationEngine


def run_single_experiment(
    mac_protocol: str,
    routing_protocol: str,
    config_base: Dict[str, Any],
    seed: int = 42,
) -> Dict[str, Any]:
    """Run a single experiment with specified protocols.

    Args:
        mac_protocol: MAC protocol name (csma_ca or tdma)
        routing_protocol: Routing protocol name (leach, pegasis, min_energy)
        config_base: Base configuration parameters
        seed: Random seed for reproducibility

    Returns:
        Dictionary with experiment results
    """
    config = SimulationConfig(
        area_width=config_base["area_width"],
        area_height=config_base["area_height"],
        num_sensors=config_base["num_sensors"],
        num_uav=0,
        num_ugv=0,
        sink_position=Position(
            config_base["area_width"] / 2,
            config_base["area_height"] / 2,
            0.0
        ),
        initial_energy=config_base["initial_energy"],
        mac_protocol=mac_protocol,
        routing_protocol=routing_protocol,
        max_rounds=config_base["max_rounds"],
        packet_size=config_base["packet_size"],
    )

    print(f"  Running {mac_protocol.upper()} + {routing_protocol.upper()}...", end=" ")
    start = time.time()

    engine = SimulationEngine(config, seed=seed)
    result = engine.run_all()

    elapsed = time.time() - start
    print(f"Done in {elapsed:.2f}s (FND={result.fnd_round})")

    # Calculate metrics
    total_packets = result.packets_delivered + result.packets_dropped
    loss_rate = result.packets_dropped / total_packets if total_packets > 0 else 0.0

    return {
        "mac": mac_protocol,
        "routing": routing_protocol,
        "fnd": result.fnd_round,
        "lnd": result.lnd_round,
        "packets_delivered": result.packets_delivered,
        "packets_dropped": result.packets_dropped,
        "loss_rate": round(loss_rate, 4),
        "avg_delay": round(result.avg_delay, 6),
        "throughput": round(result.throughput, 2),
        "alive_per_round": result.alive_nodes_per_round,
        "energy_per_round": [round(e, 4) for e in result.energy_per_round],
        "rounds_completed": result.rounds_completed,
        "elapsed_seconds": round(elapsed, 2),
    }


def run_all_comparisons(config_base: Dict[str, Any], seed: int = 42) -> List[Dict[str, Any]]:
    """Run all 6 protocol combinations.

    Args:
        config_base: Base configuration parameters
        seed: Random seed

    Returns:
        List of experiment results
    """
    mac_protocols = ["csma_ca", "tdma"]
    routing_protocols = ["leach", "pegasis", "min_energy"]

    results = []

    for mac in mac_protocols:
        for routing in routing_protocols:
            result = run_single_experiment(mac, routing, config_base, seed)
            results.append(result)

    return results


def main() -> None:
    """Run comparison experiments and save results."""
    print("=" * 60)
    print("林区 IoT 仿真 - 协议对比实验")
    print("Forest IoT Simulation - Protocol Comparison")
    print("=" * 60)

    # Configuration matching baseline experiment
    config_base = {
        "num_sensors": 100,
        "area_width": 200.0,
        "area_height": 200.0,
        "initial_energy": 0.5,
        "max_rounds": 2000,
        "packet_size": 4000,
    }
    seed = 42

    print(f"\n配置:")
    print(f"  节点数: {config_base['num_sensors']}")
    print(f"  区域: {config_base['area_width']}x{config_base['area_height']}m")
    print(f"  初始能量: {config_base['initial_energy']}J")
    print(f"  最大轮次: {config_base['max_rounds']}")
    print(f"  随机种子: {seed}")
    print()

    print("运行 6 种协议组合...")
    total_start = time.time()

    experiments = run_all_comparisons(config_base, seed)

    total_elapsed = time.time() - total_start
    print(f"\n总耗时: {total_elapsed:.2f}s")

    # Build output JSON
    output = {
        "experiments": experiments,
        "config": {
            "num_sensors": config_base["num_sensors"],
            "area": f"{int(config_base['area_width'])}x{int(config_base['area_height'])}",
            "initial_energy": config_base["initial_energy"],
            "max_rounds": config_base["max_rounds"],
            "seed": seed,
        },
    }

    # Save to JSON
    output_path = Path(__file__).parent / "comparison_results.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"\n结果已保存至: {output_path}")

    # Print summary table
    print("\n" + "=" * 80)
    print("对比结果摘要")
    print("=" * 80)
    print(f"{'MAC':<10} {'Routing':<12} {'FND':>6} {'LND':>6} {'丢包率':>8} {'吞吐量(kbps)':>14}")
    print("-" * 80)

    for exp in experiments:
        print(
            f"{exp['mac']:<10} "
            f"{exp['routing']:<12} "
            f"{exp['fnd']:>6} "
            f"{exp['lnd']:>6} "
            f"{exp['loss_rate']*100:>7.1f}% "
            f"{exp['throughput']/1000:>14.2f}"
        )

    print("=" * 80)

    # Find best FND
    best_fnd = max(experiments, key=lambda x: x["fnd"])
    worst_fnd = min(experiments, key=lambda x: x["fnd"])

    print(f"\n最优 FND: {best_fnd['mac']} + {best_fnd['routing']} (Round {best_fnd['fnd']})")
    print(f"最差 FND: {worst_fnd['mac']} + {worst_fnd['routing']} (Round {worst_fnd['fnd']})")
    print(f"FND 差异: {best_fnd['fnd'] - worst_fnd['fnd']} 轮")


if __name__ == "__main__":
    main()
