"""Abstract base class for MAC layer protocols.

This module defines the interface that all MAC protocols must implement.
"""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.simulation.node import SensorNode
    from app.models.schemas import Packet
    from app.simulation.channel import ChannelModel


class BaseMACProtocol(ABC):
    """Abstract base class for MAC layer protocols.

    All MAC protocols (CSMA/CA, TDMA, etc.) must inherit from this
    class and implement the required methods.
    """

    @abstractmethod
    def try_transmit(
        self,
        node: "SensorNode",
        packet: "Packet",
        channel: "ChannelModel",
    ) -> bool:
        """Attempt to transmit a packet.

        Args:
            node: Transmitting node
            packet: Packet to transmit
            channel: Channel model for determining success

        Returns:
            True if transmission successful, False if failed/dropped
        """
        pass

    @abstractmethod
    def reset_round(self) -> None:
        """Reset MAC protocol state for a new round.

        Called at the beginning of each simulation round to reset
        any protocol-specific state (e.g., time slots, backoff counters).
        """
        pass
