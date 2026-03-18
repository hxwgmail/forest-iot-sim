"""PEGASIS routing protocol implementation.

This module implements the PEGASIS (Power-Efficient Gathering in Sensor
Information Systems) protocol for WSN simulation.

References:
    Lindsey et al., "PEGASIS: Power-Efficient Gathering in Sensor
    Information Systems" (2002)
"""

import math
import numpy as np
from typing import Dict, List, Optional

from app.simulation.routing.base import BaseRoutingProtocol
from app.simulation.node import SensorNode
from app.models.schemas import NodeType


class PEGASISProtocol(BaseRoutingProtocol):
    """PEGASIS chain-based routing protocol.

    Constructs a chain of nodes using greedy nearest-neighbor algorithm.
    Each round, a leader is selected to transmit aggregated data to sink.

    Attributes:
        chain: Ordered list of node IDs forming the chain
        leader_id: Current round's leader (transmits to sink)
        round_number: Current round number (cumulative)
        node_next_hop: Mapping of node_id to next_hop_id (toward leader)
    """

    def __init__(self, seed: int = 42):
        """Initialize PEGASIS protocol.

        Args:
            seed: Random seed for reproducibility
        """
        self.seed = seed
        self.rng = np.random.default_rng(seed)

        # Chain and leader state
        self.chain: List[int] = []
        self.leader_id: int = -1
        self.round_number: int = 0
        self.sink_id: Optional[int] = None

        # Routing table: node_id -> next_hop_id
        self.node_next_hop: Dict[int, int] = {}

        # Cache for node lookup
        self._node_map: Dict[int, SensorNode] = {}

    def _build_chain(
        self,
        nodes: List[SensorNode],
        sink: SensorNode,
    ) -> None:
        """Build the PEGASIS chain using greedy nearest-neighbor.

        Starts from the node farthest from sink and greedily adds
        nearest unvisited node to the chain.

        Args:
            nodes: List of alive sensor nodes
            sink: Sink node
        """
        if not nodes:
            self.chain = []
            return

        # Build node map for quick lookup
        self._node_map = {n.node_id: n for n in nodes}

        # Find the node farthest from sink to start the chain
        farthest_node = max(
            nodes,
            key=lambda n: self._calculate_distance(n, sink)
        )

        # Initialize chain with farthest node
        self.chain = [farthest_node.node_id]
        remaining = {n.node_id for n in nodes} - {farthest_node.node_id}

        # Greedily add nearest neighbor
        while remaining:
            last_node = self._node_map[self.chain[-1]]

            # Find nearest unvisited node
            nearest_id = None
            min_dist = float('inf')

            for node_id in remaining:
                node = self._node_map[node_id]
                dist = self._calculate_distance(last_node, node)
                if dist < min_dist:
                    min_dist = dist
                    nearest_id = node_id

            if nearest_id is not None:
                self.chain.append(nearest_id)
                remaining.remove(nearest_id)

    def setup_phase(
        self,
        nodes: List[SensorNode],
        sink: SensorNode,
    ) -> None:
        """Execute PEGASIS setup phase.

        Builds chain if needed, selects leader, and sets up routing.

        Args:
            nodes: List of sensor nodes
            sink: Sink node
        """
        self.round_number += 1
        self.sink_id = sink.node_id

        # Get alive non-sink nodes
        alive_nodes = [
            n for n in nodes
            if n.is_alive() and n.data.node_type != NodeType.SINK
        ]

        if len(alive_nodes) <= 1:
            # Single or no nodes: minimal setup
            self.node_next_hop.clear()
            if alive_nodes:
                node = alive_nodes[0]
                self.chain = [node.node_id]
                self.leader_id = node.node_id
                self.node_next_hop[node.node_id] = self.sink_id
                node.set_parent(self.sink_id)
            return

        # Update node map
        self._node_map = {n.node_id: n for n in alive_nodes}
        alive_ids = set(n.node_id for n in alive_nodes)

        # Check if chain needs rebuilding
        # Rebuild if first round or if any chain node is dead
        chain_has_dead = any(nid not in alive_ids for nid in self.chain)

        if self.round_number == 1 or chain_has_dead or not self.chain:
            self._build_chain(alive_nodes, sink)

        # Filter chain to only alive nodes (just in case)
        self.chain = [nid for nid in self.chain if nid in alive_ids]

        if not self.chain:
            return

        # Select leader: rotate based on round number
        leader_index = (self.round_number - 1) % len(self.chain)
        self.leader_id = self.chain[leader_index]

        # Build routing: each node's next_hop points toward leader
        self.node_next_hop.clear()

        for i, node_id in enumerate(self.chain):
            node = self._node_map.get(node_id)
            if node is None:
                continue

            if node_id == self.leader_id:
                # Leader sends directly to sink
                self.node_next_hop[node_id] = self.sink_id
                node.set_parent(self.sink_id)
            elif i < leader_index:
                # Left of leader: next_hop is to the right (toward leader)
                self.node_next_hop[node_id] = self.chain[i + 1]
                node.set_parent(self.chain[i + 1])
            else:
                # Right of leader: next_hop is to the left (toward leader)
                self.node_next_hop[node_id] = self.chain[i - 1]
                node.set_parent(self.chain[i - 1])

    def get_next_hop(self, node: SensorNode) -> Optional[int]:
        """Get next hop for a given node.

        Args:
            node: Source node

        Returns:
            Next hop node ID, or None if not in routing table
        """
        return self.node_next_hop.get(node.node_id, None)

    def reset_round(self) -> None:
        """Reset routing state for new round.

        Note: Chain is preserved; setup_phase decides if rebuild needed.
        """
        self.node_next_hop.clear()

    def get_chain_info(self) -> Dict:
        """Get chain information.

        Returns:
            Dictionary with chain statistics
        """
        return {
            "chain_length": len(self.chain),
            "chain": self.chain.copy(),
            "leader_id": self.leader_id,
            "round": self.round_number,
        }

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

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"PEGASISProtocol(round={self.round_number}, "
            f"chain_len={len(self.chain)}, leader={self.leader_id})"
        )
