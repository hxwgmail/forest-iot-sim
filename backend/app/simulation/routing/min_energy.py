"""Minimum Energy Routing protocol implementation.

This module implements a simple minimum energy routing protocol that
selects next-hop based on transmission energy minimization.
"""

import math
import numpy as np
from typing import Dict, List, Optional

from app.simulation.routing.base import BaseRoutingProtocol
from app.simulation.node import SensorNode
from app.models.schemas import NodeType


class MinEnergyRoutingProtocol(BaseRoutingProtocol):
    """Minimum Energy Routing protocol.

    Each node selects its next-hop to minimize transmission energy.
    Uses the first-order radio energy model:
        E_tx = E_elec * k + E_amp * k * d^2

    Constraints:
    - Relay node must be closer to sink than current node (prevents loops)
    - Only selects relay if E_relay < E_direct

    Attributes:
        e_elec: Electronics energy (J/bit)
        e_amp: Amplification energy (J/bit/m^2)
        node_next_hop: Mapping of node_id to next_hop_id
        round_number: Current round number
    """

    def __init__(
        self,
        e_elec: float = 50e-9,    # 50 nJ/bit
        e_amp: float = 100e-12,    # 100 pJ/bit/m^2
        packet_size: int = 4000,   # Default packet size in bits
        seed: int = 42,
    ):
        """Initialize Min Energy Routing protocol.

        Args:
            e_elec: Electronics energy in J/bit (matches energy.py)
            e_amp: Amplification energy in J/bit/m^2 (matches energy.py)
            packet_size: Default packet size in bits
            seed: Random seed for reproducibility
        """
        self.e_elec = e_elec
        self.e_amp = e_amp
        self.packet_size = packet_size
        self.seed = seed
        self.rng = np.random.default_rng(seed)

        # Routing table: node_id -> next_hop_id
        self.node_next_hop: Dict[int, int] = {}
        self.round_number: int = 0
        self.sink_id: Optional[int] = None

        # Cache for node lookup
        self._node_map: Dict[int, SensorNode] = {}

    def _tx_energy_cost(self, k: int, d: float) -> float:
        """Calculate transmission energy cost.

        E_tx = E_elec * k + E_amp * k * d^2

        Args:
            k: Number of bits to transmit
            d: Distance to receiver in meters

        Returns:
            Transmission energy in Joules
        """
        if d <= 0:
            return self.e_elec * k

        return self.e_elec * k + self.e_amp * k * (d ** 2)

    def _calculate_distance(
        self,
        node1: SensorNode,
        node2: SensorNode,
    ) -> float:
        """Calculate Euclidean distance between two nodes.

        Args:
            node1: First node
            node2: Second node

        Returns:
            Distance in meters
        """
        pos1 = node1.position
        pos2 = node2.position

        dx = pos1.x - pos2.x
        dy = pos1.y - pos2.y
        dz = pos1.z - pos2.z

        return math.sqrt(dx * dx + dy * dy + dz * dz)

    def setup_phase(
        self,
        nodes: List[SensorNode],
        sink: SensorNode,
    ) -> None:
        """Execute minimum energy routing setup.

        For each node, selects next-hop that minimizes transmission energy
        while ensuring progress toward sink (relay must be closer to sink).

        Args:
            nodes: List of sensor nodes
            sink: Sink node
        """
        self.round_number += 1
        self.sink_id = sink.node_id

        # Clear previous routing
        self.node_next_hop.clear()

        # Get alive non-sink nodes
        alive_nodes = [
            n for n in nodes
            if n.is_alive() and n.data.node_type != NodeType.SINK
        ]

        if not alive_nodes:
            return

        # Build node map for quick lookup
        self._node_map = {n.node_id: n for n in alive_nodes}

        # Calculate distance from each node to sink
        node_to_sink_dist: Dict[int, float] = {}
        for node in alive_nodes:
            node_to_sink_dist[node.node_id] = self._calculate_distance(node, sink)

        # For each node, find optimal next hop
        for node in alive_nodes:
            node_id = node.node_id
            d_sink = node_to_sink_dist[node_id]

            # Cost to send directly to sink
            e_direct = self._tx_energy_cost(self.packet_size, d_sink)

            # Find best relay
            best_relay_id: Optional[int] = None
            best_relay_energy = e_direct  # Must be better than direct

            for candidate in alive_nodes:
                if candidate.node_id == node_id:
                    continue

                # Constraint: relay must be closer to sink
                d_candidate_to_sink = node_to_sink_dist[candidate.node_id]
                if d_candidate_to_sink >= d_sink:
                    continue

                # Calculate energy to relay
                d_to_relay = self._calculate_distance(node, candidate)
                e_relay = self._tx_energy_cost(self.packet_size, d_to_relay)

                # Select if energy is lower
                if e_relay < best_relay_energy:
                    best_relay_energy = e_relay
                    best_relay_id = candidate.node_id

            # Set next hop
            if best_relay_id is not None:
                self.node_next_hop[node_id] = best_relay_id
                node.set_parent(best_relay_id)
            else:
                # Send directly to sink
                self.node_next_hop[node_id] = self.sink_id
                node.set_parent(self.sink_id)

    def get_next_hop(self, node: SensorNode) -> Optional[int]:
        """Get next hop for a given node.

        Args:
            node: Source node

        Returns:
            Next hop node ID, or None if not in routing table
        """
        return self.node_next_hop.get(node.node_id, None)

    def reset_round(self) -> None:
        """Reset routing state for new round."""
        self.node_next_hop.clear()

    def get_routing_info(self) -> Dict:
        """Get routing information.

        Returns:
            Dictionary with routing statistics
        """
        direct_count = sum(
            1 for next_hop in self.node_next_hop.values()
            if next_hop == self.sink_id
        )
        relay_count = len(self.node_next_hop) - direct_count

        return {
            "round": self.round_number,
            "total_routes": len(self.node_next_hop),
            "direct_to_sink": direct_count,
            "via_relay": relay_count,
        }

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"MinEnergyRoutingProtocol(round={self.round_number}, "
            f"routes={len(self.node_next_hop)}, "
            f"E_elec={self.e_elec*1e9:.0f}nJ/bit)"
        )
