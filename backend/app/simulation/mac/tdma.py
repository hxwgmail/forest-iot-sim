"""TDMA MAC protocol implementation.

This module implements a TDMA (Time Division Multiple Access) protocol
for WSN simulation. TDMA eliminates collisions by assigning each node
a dedicated time slot.
"""

import numpy as np
from typing import Dict, List, Any

from app.simulation.mac.base import BaseMACProtocol
from app.simulation.node import SensorNode
from app.models.schemas import Packet
from app.simulation.channel import ChannelModel


class TDMAProtocol(BaseMACProtocol):
    """TDMA MAC protocol with collision-free time slot allocation.

    Each node is assigned a unique time slot within a frame, eliminating
    collisions. Packet loss occurs only due to channel quality issues.

    Attributes:
        frame_size: Number of time slots per frame
        slot_time: Duration of each time slot in seconds
        schedule: Mapping of node_id to slot_number
        current_slot: Current time slot within frame
        success_count: Number of successful transmissions in current round
        fail_count: Number of failed transmissions in current round
    """

    def __init__(
        self,
        frame_size: int = 100,
        slot_time: float = 0.001,
        seed: int = 42,
    ):
        """Initialize TDMA protocol.

        Args:
            frame_size: Number of time slots per frame (usually = num nodes)
            slot_time: Duration of each time slot in seconds
            seed: Random seed for reproducibility
        """
        self.frame_size = frame_size
        self.slot_time = slot_time
        self.rng = np.random.default_rng(seed)

        # Slot schedule: node_id -> slot_number
        self.schedule: Dict[int, int] = {}
        self.current_slot: int = 0

        # Round statistics
        self.success_count: int = 0
        self.fail_count: int = 0

    def assign_slots(self, node_ids: List[int]) -> None:
        """Assign time slots to nodes.

        Each node receives a unique slot. No collisions possible.

        Args:
            node_ids: List of node IDs to assign slots to
        """
        # Sort node IDs for deterministic slot assignment
        sorted_ids = sorted(node_ids)

        # Assign slots sequentially
        self.schedule.clear()
        for slot_index, node_id in enumerate(sorted_ids):
            self.schedule[node_id] = slot_index % self.frame_size

    def try_transmit(
        self,
        node: SensorNode,
        packet: Packet,
        channel: ChannelModel,
    ) -> bool:
        """Attempt to transmit a packet using TDMA.

        TDMA has no collisions; packet loss only from channel quality.

        Args:
            node: Transmitting node
            packet: Packet to transmit
            channel: Channel model for determining success

        Returns:
            True if transmission successful, False otherwise
        """
        # Dead nodes cannot transmit
        if not node.is_alive():
            return False

        # Node must have an assigned slot
        if node.node_id not in self.schedule:
            self.fail_count += 1
            packet.dropped = True
            return False

        # Get transmission distance from packet if available, else use default
        distance = getattr(packet, '_tx_distance', 50.0)

        # TDMA: no collision, only channel-based packet loss
        loss_prob = channel.packet_loss_probability(distance)

        # Determine if packet is received based on loss probability
        if self.rng.random() > loss_prob:
            # Transmission successful
            self.success_count += 1
            return True
        else:
            # Channel-induced packet loss
            self.fail_count += 1
            packet.dropped = True
            return False

    def try_transmit_with_distance(
        self,
        node: SensorNode,
        packet: Packet,
        channel: ChannelModel,
        distance: float,
    ) -> bool:
        """Attempt transmission with explicit distance.

        Args:
            node: Transmitting node
            packet: Packet to transmit
            channel: Channel model
            distance: Distance to receiver in meters

        Returns:
            True if transmission successful, False otherwise
        """
        # Dead nodes cannot transmit
        if not node.is_alive():
            return False

        # Node must have an assigned slot
        if node.node_id not in self.schedule:
            self.fail_count += 1
            packet.dropped = True
            return False

        # TDMA: no collision, only channel-based packet loss
        loss_prob = channel.packet_loss_probability(distance)

        # Determine if packet is received based on loss probability
        if self.rng.random() > loss_prob:
            # Transmission successful
            self.success_count += 1
            return True
        else:
            # Channel-induced packet loss
            self.fail_count += 1
            packet.dropped = True
            return False

    def reset_round(self) -> None:
        """Reset TDMA statistics for new round.

        Note: Schedule is NOT cleared; call assign_slots() to reassign.
        """
        self.current_slot = 0
        self.success_count = 0
        self.fail_count = 0

    def get_stats(self) -> Dict[str, Any]:
        """Get TDMA statistics.

        Returns:
            Dictionary with success count, failure count, and collision rate
        """
        return {
            "successes": self.success_count,
            "failures": self.fail_count,
            "collision_rate": 0.0,  # TDMA has no collisions
        }

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"TDMAProtocol(frame_size={self.frame_size}, "
            f"slot_time={self.slot_time}s, "
            f"scheduled_nodes={len(self.schedule)})"
        )
