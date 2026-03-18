"""Discrete-event simulation engine for WSN.

This module provides the core simulation engine that orchestrates
the execution of WSN protocols across multiple rounds.
"""

from typing import List, Optional, Dict, Any
from app.models.schemas import (
    SimulationConfig,
    SimulationResult,
    SensorNode as SensorNodeData,
    Position,
    NodeType,
    NodeState,
)
from app.simulation.node import SensorNode
from app.simulation.energy import EnergyModel
from app.simulation.channel import ChannelModel
from app.simulation.data_gen import DataGenerator
import numpy as np


class SimulationEngine:
    """Discrete-event simulation engine for WSN.

    Orchestrates the simulation of WSN protocols including MAC layer,
    routing, and data aggregation across multiple rounds.

    Attributes:
        config: Simulation configuration
        nodes: List of sensor nodes
        energy_model: Energy consumption model
        channel_model: Wireless channel model
        data_generator: Sensor data generator
        current_round: Current simulation round
        results: Accumulated simulation results
    """

    def __init__(
        self,
        config: SimulationConfig,
        seed: Optional[int] = None,
    ):
        """Initialize simulation engine.

        Args:
            config: Simulation configuration
            seed: Random seed for reproducibility
        """
        self.config = config
        self.seed = seed
        self.rng = np.random.default_rng(seed)

        # Initialize models
        self.energy_model = EnergyModel()
        self.channel_model = ChannelModel(seed=seed)
        self.data_generator = DataGenerator(seed=seed)

        # Initialize nodes
        self.nodes: List[SensorNode] = []
        self.sink: Optional[SensorNode] = None

        # Simulation state
        self.current_round = 0
        self.results: Dict[str, Any] = {
            "alive_nodes_per_round": [],
            "energy_per_round": [],
            "packets_delivered": 0,
            "packets_dropped": 0,
            "delays": [],
            "fnd_round": -1,  # First Node Dead
            "lnd_round": -1,  # Last Node Dead
        }

        # Initialize network
        self._initialize_network()

    def _initialize_network(self) -> None:
        """Initialize sensor nodes and sink.

        Creates nodes with random positions in the simulation area.
        """
        # Create sink node
        sink_data = SensorNodeData(
            node_id=0,
            node_type=NodeType.SINK,
            position=self.config.sink_position,
            energy=float('inf'),  # Sink has unlimited energy
            initial_energy=float('inf'),
            state=NodeState.ACTIVE,
        )
        self.sink = SensorNode(sink_data)

        # Create sensor nodes
        for i in range(1, self.config.num_sensors + 1):
            # Random position in area
            x = self.rng.uniform(0, self.config.area_width)
            y = self.rng.uniform(0, self.config.area_height)

            node_data = SensorNodeData(
                node_id=i,
                node_type=NodeType.SENSOR,
                position=Position(x, y, 0.0),
                energy=self.config.initial_energy,
                initial_energy=self.config.initial_energy,
                state=NodeState.ACTIVE,
            )
            self.nodes.append(SensorNode(node_data))

        # TODO: Add UAV and UGV nodes if configured

    def run_round(self) -> Dict[str, Any]:
        """Execute one simulation round.

        A round consists of:
        1. Setup phase (routing establishment)
        2. Steady-state phase (data transmission)
        3. Metrics collection

        Returns:
            Dictionary with round statistics

        Note:
            Core protocol logic will be implemented in Round 2.
            This is a skeleton implementation.
        """
        # TODO: Implement in Round 2
        # - MAC protocol setup
        # - Routing protocol setup
        # - Data generation and transmission
        # - Energy consumption
        # - Metrics collection

        pass

    def run_all(self) -> SimulationResult:
        """Execute complete simulation.

        Runs simulation for max_rounds or until all nodes dead.

        Returns:
            Complete simulation results

        Note:
            Core protocol logic will be implemented in Round 2.
            This is a skeleton implementation.
        """
        # TODO: Implement in Round 2

        pass

    def get_result(self) -> SimulationResult:
        """Get current simulation results.

        Returns:
            Simulation results up to current round

        Note:
            Placeholder implementation.
        """
        # Calculate metrics
        if len(self.results["alive_nodes_per_round"]) == 0:
            # No rounds completed yet
            return SimulationResult(
                rounds_completed=0,
                alive_nodes_per_round=[],
                energy_per_round=[],
                packets_delivered=0,
                packets_dropped=0,
                avg_delay=0.0,
                fnd_round=-1,
                lnd_round=-1,
                throughput=0.0,
            )

        # Calculate average delay
        avg_delay = (
            np.mean(self.results["delays"]) if self.results["delays"] else 0.0
        )

        # Calculate throughput (bits/second)
        # Assuming each round is 1 second for now
        if self.current_round > 0:
            total_bits = self.results["packets_delivered"] * self.config.packet_size
            throughput = total_bits / self.current_round
        else:
            throughput = 0.0

        return SimulationResult(
            rounds_completed=self.current_round,
            alive_nodes_per_round=self.results["alive_nodes_per_round"].copy(),
            energy_per_round=self.results["energy_per_round"].copy(),
            packets_delivered=self.results["packets_delivered"],
            packets_dropped=self.results["packets_dropped"],
            avg_delay=avg_delay,
            fnd_round=self.results["fnd_round"],
            lnd_round=self.results["lnd_round"],
            throughput=throughput,
        )

    def get_alive_nodes_count(self) -> int:
        """Get count of alive nodes.

        Returns:
            Number of alive nodes
        """
        return sum(1 for node in self.nodes if node.is_alive())

    def get_total_energy(self) -> float:
        """Get total remaining energy in network.

        Returns:
            Sum of all nodes' remaining energy
        """
        return sum(node.energy for node in self.nodes)

    def __repr__(self) -> str:
        """String representation."""
        alive = self.get_alive_nodes_count()
        return (
            f"SimulationEngine(nodes={len(self.nodes)}, "
            f"alive={alive}, round={self.current_round})"
        )
