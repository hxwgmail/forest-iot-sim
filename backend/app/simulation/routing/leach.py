"""LEACH routing protocol implementation.

This module implements the Low-Energy Adaptive Clustering Hierarchy (LEACH)
protocol for WSN simulation.

References:
    Heinzelman et al., "Energy-Efficient Communication Protocol for
    Wireless Microsensor Networks" (2000)
"""

import math
import numpy as np
from typing import Dict, List, Optional

from app.simulation.routing.base import BaseRoutingProtocol
from app.simulation.node import SensorNode
from app.models.schemas import NodeType


class LEACHProtocol(BaseRoutingProtocol):
    """LEACH clustering and routing protocol.

    Implements cluster head election using the classic LEACH threshold
    formula and assigns non-CH nodes to nearest cluster head.

    Attributes:
        p: Desired percentage of cluster heads
        round_number: Current round number (cumulative)
        clusters: Mapping of CH node ID to list of member node IDs
        node_ch_map: Mapping of node ID to assigned CH node ID
    """

    def __init__(self, p: float = 0.05, seed: int = 42):
        """Initialize LEACH protocol.

        Args:
            p: Cluster head probability/percentage (default 5%)
            seed: Random seed for reproducibility
        """
        self.p = p
        self.seed = seed
        self.rng = np.random.default_rng(seed)

        # Internal state
        self.round_number: int = 0
        self.clusters: Dict[int, List[int]] = {}
        self.node_ch_map: Dict[int, int] = {}
        self.sink_id: Optional[int] = None

        # Track which nodes have been CH in current epoch
        self._ch_history: set = set()

    def setup_phase(
        self,
        nodes: List[SensorNode],
        sink: SensorNode,
    ) -> None:
        """Execute LEACH cluster head election and cluster formation.

        Args:
            nodes: List of sensor nodes (excluding sink)
            sink: Sink node
        """
        self.round_number += 1
        self.sink_id = sink.node_id

        # Clear previous round's clusters
        self.clusters.clear()
        self.node_ch_map.clear()

        # Reset CH status for all nodes
        for node in nodes:
            if node.is_alive():
                node.set_cluster_head(False)
                node.set_parent(None)

        # Calculate epoch length (rounds per epoch)
        epoch_length = int(1 / self.p) if self.p > 0 else 20

        # Reset CH history at start of new epoch
        if (self.round_number - 1) % epoch_length == 0:
            self._ch_history.clear()

        # Get alive non-sink nodes
        alive_nodes = [n for n in nodes if n.is_alive() and n.data.node_type != NodeType.SINK]

        if not alive_nodes:
            return

        # Phase 1: Cluster head election
        cluster_heads: List[SensorNode] = []

        for node in alive_nodes:
            # Skip if node was CH in this epoch
            if node.node_id in self._ch_history:
                continue

            # Calculate threshold T(n)
            r_mod = (self.round_number - 1) % epoch_length
            denominator = 1 - self.p * r_mod

            if denominator <= 0:
                threshold = 1.0  # Ensure election happens
            else:
                threshold = self.p / denominator

            # Election
            random_value = self.rng.random()
            if random_value < threshold:
                node.set_cluster_head(True)
                cluster_heads.append(node)
                self.clusters[node.node_id] = []
                self._ch_history.add(node.node_id)

        # If no CH elected, force elect the node with highest energy
        if not cluster_heads:
            best_node = max(alive_nodes, key=lambda n: n.energy)
            best_node.set_cluster_head(True)
            cluster_heads.append(best_node)
            self.clusters[best_node.node_id] = []
            self._ch_history.add(best_node.node_id)

        # Phase 2: Cluster formation - assign non-CH nodes to nearest CH
        for node in alive_nodes:
            if node.is_cluster_head:
                # CH nodes report directly to sink
                node.set_parent(self.sink_id)
                continue

            # Find nearest cluster head
            min_distance = float('inf')
            nearest_ch_id: Optional[int] = None

            for ch in cluster_heads:
                distance = self._calculate_distance(node, ch)
                if distance < min_distance:
                    min_distance = distance
                    nearest_ch_id = ch.node_id

            if nearest_ch_id is not None:
                node.set_parent(nearest_ch_id)
                node.set_cluster_head(False)
                self.clusters[nearest_ch_id].append(node.node_id)
                self.node_ch_map[node.node_id] = nearest_ch_id

    def get_next_hop(self, node: SensorNode) -> Optional[int]:
        """Get next hop for a given node.

        Args:
            node: Source node

        Returns:
            Next hop node ID (CH for members, sink for CHs)
        """
        if node.is_cluster_head:
            # Cluster heads send directly to sink
            return self.sink_id
        else:
            # Non-CH nodes send to their cluster head
            return node.data.parent_id

    def reset_round(self) -> None:
        """Reset routing state for new round.

        Note: round_number is NOT reset as it's cumulative.
        """
        self.clusters.clear()
        self.node_ch_map.clear()

    def get_cluster_info(self) -> Dict:
        """Get cluster formation information.

        Returns:
            Dictionary with cluster statistics
        """
        return {
            "num_clusters": len(self.clusters),
            "clusters": {ch_id: len(members) for ch_id, members in self.clusters.items()},
            "round": self.round_number,
        }

    def _calculate_distance(self, node1: SensorNode, node2: SensorNode) -> float:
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

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"LEACHProtocol(p={self.p}, round={self.round_number}, "
            f"clusters={len(self.clusters)})"
        )
