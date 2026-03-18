"""CSMA/CA MAC protocol implementation.

This module implements a simplified CSMA/CA (Carrier Sense Multiple Access
with Collision Avoidance) protocol for WSN simulation.
"""

import numpy as np
from typing import Dict, Any

from app.simulation.mac.base import BaseMACProtocol
from app.simulation.node import SensorNode
from app.models.schemas import Packet
from app.simulation.channel import ChannelModel


class CSMACAProtocol(BaseMACProtocol):
    """Simplified CSMA/CA MAC protocol.

    Implements carrier sensing with random backoff and retry mechanism.

    Attributes:
        max_retries: Maximum number of transmission retries
        min_backoff: Minimum backoff exponent
        max_backoff: Maximum backoff exponent (window = 2^exponent slots)
        slot_time: Duration of one time slot in seconds
        collision_count: Number of collisions in current round
        success_count: Number of successful transmissions in current round
    """

    def __init__(
        self,
        max_retries: int = 3,
        min_backoff: int = 1,
        max_backoff: int = 7,
        slot_time: float = 0.001,
        seed: int = 42,
    ):
        """Initialize CSMA/CA protocol.

        Args:
            max_retries: Maximum transmission retries before dropping packet
            min_backoff: Minimum backoff exponent
            max_backoff: Maximum backoff exponent (2^max_backoff slots max)
            slot_time: Time slot duration in seconds
            seed: Random seed for reproducibility
        """
        self.max_retries = max_retries
        self.min_backoff = min_backoff
        self.max_backoff = max_backoff
        self.slot_time = slot_time
        self.rng = np.random.default_rng(seed)

        # Round statistics
        self.collision_count: int = 0
        self.success_count: int = 0

    def try_transmit(
        self,
        node: SensorNode,
        packet: Packet,
        channel: ChannelModel,
    ) -> bool:
        """Attempt to transmit a packet using CSMA/CA.

        Simulates the CSMA/CA process:
        1. Check if node is alive
        2. Random backoff
        3. Channel assessment (via packet loss probability)
        4. Transmit or retry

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

        # Calculate distance to destination (for channel assessment)
        # We use a default distance for channel assessment
        # In real simulation, distance would be calculated from node positions
        assessment_distance = 50.0  # Default assessment distance

        for attempt in range(self.max_retries + 1):
            # Calculate backoff window
            backoff_exponent = min(self.min_backoff + attempt, self.max_backoff)
            max_slots = 2 ** backoff_exponent
            backoff_slots = self.rng.integers(0, max_slots + 1)

            # Backoff time (not directly used, but represents waiting)
            _ = backoff_slots * self.slot_time

            # Channel assessment: use packet loss probability
            # If loss probability < 0.5, consider channel idle
            loss_prob = channel.packet_loss_probability(assessment_distance)

            if loss_prob < 0.5:
                # Channel appears idle, attempt transmission
                # Use channel's is_packet_received for final decision
                if channel.is_packet_received(assessment_distance):
                    # Transmission successful
                    self.success_count += 1
                    return True
                else:
                    # Collision/interference
                    self.collision_count += 1
            else:
                # Channel busy
                self.collision_count += 1

        # All retries exhausted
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

        for attempt in range(self.max_retries + 1):
            # Calculate backoff window
            backoff_exponent = min(self.min_backoff + attempt, self.max_backoff)
            max_slots = 2 ** backoff_exponent
            backoff_slots = self.rng.integers(0, max_slots + 1)

            # Backoff time
            _ = backoff_slots * self.slot_time

            # Channel assessment using actual distance
            loss_prob = channel.packet_loss_probability(distance)

            if loss_prob < 0.5:
                # Channel appears idle, attempt transmission
                if channel.is_packet_received(distance):
                    self.success_count += 1
                    return True
                else:
                    self.collision_count += 1
            else:
                self.collision_count += 1

        # All retries exhausted
        packet.dropped = True
        return False

    def reset_round(self) -> None:
        """Reset MAC statistics for new round."""
        self.collision_count = 0
        self.success_count = 0

    def get_stats(self) -> Dict[str, Any]:
        """Get MAC layer statistics.

        Returns:
            Dictionary with collision count, success count, and collision rate
        """
        total = self.collision_count + self.success_count
        collision_rate = self.collision_count / total if total > 0 else 0.0

        return {
            "collisions": self.collision_count,
            "successes": self.success_count,
            "collision_rate": collision_rate,
        }

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"CSMACAProtocol(max_retries={self.max_retries}, "
            f"backoff=[{self.min_backoff}, {self.max_backoff}], "
            f"slot_time={self.slot_time}s)"
        )
