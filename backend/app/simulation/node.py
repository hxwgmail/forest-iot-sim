"""Sensor node implementation for WSN simulation.

This module provides the complete implementation of sensor nodes including
energy management, state transitions, and data buffering.
"""

from typing import Optional, List
from app.models.schemas import SensorNode as SensorNodeData, NodeState, Position, NodeType, Packet


class SensorNode:
    """Enhanced sensor node with energy management.

    This class wraps the SensorNode dataclass and provides methods for
    energy consumption, state management, and data buffering.
    """

    def __init__(self, node_data: SensorNodeData):
        """Initialize sensor node.

        Args:
            node_data: SensorNode dataclass with initial configuration
        """
        self.data = node_data

    @property
    def node_id(self) -> int:
        """Get node ID."""
        return self.data.node_id

    @property
    def position(self) -> Position:
        """Get node position."""
        return self.data.position

    @property
    def energy(self) -> float:
        """Get remaining energy."""
        return self.data.energy

    @property
    def state(self) -> NodeState:
        """Get current state."""
        return self.data.state

    @property
    def is_cluster_head(self) -> bool:
        """Check if node is cluster head."""
        return self.data.cluster_head

    def consume_energy(self, amount: float) -> None:
        """Consume energy from the node.

        Args:
            amount: Energy to consume in Joules

        Updates node state to DEAD if energy depleted.
        """
        if self.data.state == NodeState.DEAD:
            return

        self.data.energy = max(0.0, self.data.energy - amount)

        if self.data.energy <= 0.0:
            self.data.state = NodeState.DEAD
            self.data.cluster_head = False

    def is_alive(self) -> bool:
        """Check if node is alive.

        Returns:
            True if node has energy and is not DEAD, False otherwise
        """
        return self.data.energy > 0.0 and self.data.state != NodeState.DEAD

    def set_state(self, state: NodeState) -> None:
        """Set node state.

        Args:
            state: New node state

        Note:
            Cannot transition from DEAD to other states.
        """
        if self.data.state == NodeState.DEAD:
            return
        self.data.state = state

    def set_cluster_head(self, is_head: bool) -> None:
        """Set cluster head status.

        Args:
            is_head: Whether node should be cluster head
        """
        if self.is_alive():
            self.data.cluster_head = is_head

    def set_parent(self, parent_id: Optional[int]) -> None:
        """Set parent node in routing tree.

        Args:
            parent_id: Parent node ID or None
        """
        self.data.parent_id = parent_id

    def add_packet(self, packet: Packet) -> None:
        """Add packet to data buffer.

        Args:
            packet: Packet to buffer
        """
        self.data.data_buffer.append(packet)

    def clear_buffer(self) -> List[Packet]:
        """Clear and return all packets in buffer.

        Returns:
            List of packets that were in buffer
        """
        packets = self.data.data_buffer.copy()
        self.data.data_buffer.clear()
        return packets

    def reset_round(self) -> None:
        """Reset node state for new round.

        Clears cluster head status and parent assignment.
        Does not reset energy or state.
        """
        if self.is_alive():
            self.data.cluster_head = False
            self.data.parent_id = None

    def get_energy_ratio(self) -> float:
        """Get ratio of remaining energy to initial energy.

        Returns:
            Energy ratio in range [0.0, 1.0]
        """
        if self.data.initial_energy <= 0:
            return 0.0
        return self.data.energy / self.data.initial_energy

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"SensorNode(id={self.node_id}, type={self.data.node_type}, "
            f"energy={self.energy:.4f}J, state={self.state})"
        )
