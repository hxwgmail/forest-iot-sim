"""Abstract base class for data aggregation strategies.

This module defines the interface that all aggregation strategies must implement.
"""

from abc import ABC, abstractmethod
from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.schemas import Packet


class BaseAggregationStrategy(ABC):
    """Abstract base class for data aggregation strategies.

    All aggregation strategies (simple aggregation, optimized aggregation, etc.)
    must inherit from this class and implement the required methods.
    """

    @abstractmethod
    def aggregate(self, packets: List["Packet"]) -> "Packet":
        """Aggregate multiple packets into one.

        This method takes a list of packets and combines them into a single
        aggregated packet. The aggregation strategy determines how data
        is combined (e.g., average, max, min, or optimized fusion).

        Args:
            packets: List of packets to aggregate

        Returns:
            Single aggregated packet

        Raises:
            ValueError: If packets list is empty
        """
        pass
