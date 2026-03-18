"""Abstract base class for routing protocols.

This module defines the interface that all routing protocols must implement.
"""

from abc import ABC, abstractmethod
from typing import List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from app.simulation.node import SensorNode


class BaseRoutingProtocol(ABC):
    """Abstract base class for routing protocols.

    All routing protocols (LEACH, PEGASIS, etc.) must inherit from this
    class and implement the required methods.
    """

    @abstractmethod
    def setup_phase(
        self,
        nodes: List["SensorNode"],
        sink: "SensorNode",
    ) -> None:
        """Execute routing setup phase.

        This phase typically involves:
        - Cluster head election (for cluster-based protocols)
        - Route establishment
        - Topology construction

        Args:
            nodes: List of sensor nodes
            sink: Sink node
        """
        pass

    @abstractmethod
    def get_next_hop(self, node: "SensorNode") -> Optional[int]:
        """Get next hop node ID for a given node.

        Args:
            node: Source node

        Returns:
            Next hop node ID, or None if node should transmit to sink directly
        """
        pass

    @abstractmethod
    def reset_round(self) -> None:
        """Reset routing protocol state for a new round.

        Called at the beginning of each simulation round to reset
        protocol-specific state and potentially re-establish routes.
        """
        pass
