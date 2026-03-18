"""Simple data aggregation strategy.

This module implements a basic aggregation strategy that combines
multiple sensor readings by averaging numeric values.
"""

from typing import List, Dict, Any

from app.aggregation.base import BaseAggregationStrategy
from app.models.schemas import Packet


class SimpleAggregation(BaseAggregationStrategy):
    """Simple averaging aggregation strategy.

    Combines multiple packets by averaging numeric sensor values
    and compressing the data into a single packet.
    """

    def aggregate(self, packets: List[Packet]) -> Packet:
        """Aggregate multiple packets into one.

        For numeric fields (temperature, humidity, soil_ph, etc.),
        calculates the average value. Preserves source IDs in a list.

        Args:
            packets: List of packets to aggregate

        Returns:
            Single aggregated packet

        Raises:
            ValueError: If packets list is empty
        """
        if not packets:
            raise ValueError("Cannot aggregate empty packet list")

        if len(packets) == 1:
            # Single packet, just increment hops
            single = packets[0]
            return Packet(
                packet_id=single.packet_id,
                source_id=single.source_id,
                dest_id=single.dest_id,
                data=single.data.copy(),
                size=single.size,
                timestamp=single.timestamp,
                hops=single.hops + 1,
                dropped=False,
            )

        # Collect all numeric fields for averaging
        numeric_fields: Dict[str, List[float]] = {}
        source_ids: List[int] = []
        max_hops = 0

        for packet in packets:
            source_ids.append(packet.source_id)
            max_hops = max(max_hops, packet.hops)

            # Extract numeric values from data
            if isinstance(packet.data, dict):
                for key, value in packet.data.items():
                    if isinstance(value, (int, float)) and key not in ['node_id', 'timestamp']:
                        if key not in numeric_fields:
                            numeric_fields[key] = []
                        numeric_fields[key].append(float(value))

        # Calculate averages
        aggregated_data: Dict[str, Any] = {}
        for key, values in numeric_fields.items():
            if values:
                aggregated_data[key] = round(sum(values) / len(values), 2)

        # Add metadata
        aggregated_data['source_ids'] = source_ids
        aggregated_data['packet_count'] = len(packets)
        aggregated_data['aggregated'] = True

        # Use first packet's timestamp as reference
        reference_packet = packets[0]

        return Packet(
            packet_id=reference_packet.packet_id,
            source_id=reference_packet.source_id,  # CH's ID
            dest_id=reference_packet.dest_id,
            data=aggregated_data,
            size=reference_packet.size,  # Compression: size doesn't increase
            timestamp=reference_packet.timestamp,
            hops=max_hops + 1,
            dropped=False,
        )

    def __repr__(self) -> str:
        """String representation."""
        return "SimpleAggregation()"
