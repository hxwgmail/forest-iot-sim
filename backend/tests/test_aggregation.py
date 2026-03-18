"""Tests for data aggregation strategies."""

import pytest
from app.aggregation.simple_agg import SimpleAggregation
from app.models.schemas import Packet


@pytest.fixture
def aggregation():
    """Create SimpleAggregation instance."""
    return SimpleAggregation()


@pytest.fixture
def sample_packets():
    """Create sample packets for aggregation."""
    return [
        Packet(
            packet_id=1,
            source_id=1,
            dest_id=0,
            data={
                "temperature": 24.0,
                "humidity": 60.0,
                "soil_ph": 6.0,
                "node_id": 1,
                "timestamp": 1.0,
            },
            size=4000,
            timestamp=1.0,
            hops=1,
            dropped=False,
        ),
        Packet(
            packet_id=2,
            source_id=2,
            dest_id=0,
            data={
                "temperature": 26.0,
                "humidity": 70.0,
                "soil_ph": 6.5,
                "node_id": 2,
                "timestamp": 1.0,
            },
            size=4000,
            timestamp=1.0,
            hops=1,
            dropped=False,
        ),
        Packet(
            packet_id=3,
            source_id=3,
            dest_id=0,
            data={
                "temperature": 25.0,
                "humidity": 65.0,
                "soil_ph": 6.25,
                "node_id": 3,
                "timestamp": 1.0,
            },
            size=4000,
            timestamp=1.0,
            hops=2,
            dropped=False,
        ),
    ]


def test_simple_aggregation(aggregation, sample_packets):
    """Test aggregation of multiple packets averages values."""
    result = aggregation.aggregate(sample_packets)

    # Check averaged values
    # temperature: (24 + 26 + 25) / 3 = 25
    assert result.data["temperature"] == 25.0

    # humidity: (60 + 70 + 65) / 3 = 65
    assert result.data["humidity"] == 65.0

    # soil_ph: (6.0 + 6.5 + 6.25) / 3 = 6.25
    assert result.data["soil_ph"] == 6.25

    # Check metadata
    assert result.data["packet_count"] == 3
    assert result.data["aggregated"] is True
    assert "source_ids" in result.data
    assert len(result.data["source_ids"]) == 3

    # Check hops (max + 1)
    assert result.hops == 3  # max(1, 1, 2) + 1

    # Size should not increase (compression)
    assert result.size == sample_packets[0].size


def test_aggregation_single_packet(aggregation):
    """Test aggregation of a single packet."""
    single_packet = Packet(
        packet_id=1,
        source_id=1,
        dest_id=0,
        data={
            "temperature": 25.0,
            "humidity": 60.0,
        },
        size=4000,
        timestamp=1.0,
        hops=0,
        dropped=False,
    )

    result = aggregation.aggregate([single_packet])

    # Values should remain the same
    assert result.data["temperature"] == 25.0
    assert result.data["humidity"] == 60.0

    # Hops should increment
    assert result.hops == 1

    # Should not be dropped
    assert result.dropped is False


def test_aggregation_empty_raises(aggregation):
    """Test that aggregating empty list raises ValueError."""
    with pytest.raises(ValueError) as excinfo:
        aggregation.aggregate([])

    assert "empty" in str(excinfo.value).lower()


def test_aggregation_preserves_packet_id(aggregation, sample_packets):
    """Test that aggregated packet uses first packet's ID."""
    result = aggregation.aggregate(sample_packets)

    assert result.packet_id == sample_packets[0].packet_id


def test_aggregation_preserves_dest_id(aggregation, sample_packets):
    """Test that destination ID is preserved."""
    result = aggregation.aggregate(sample_packets)

    assert result.dest_id == sample_packets[0].dest_id


def test_aggregation_repr(aggregation):
    """Test string representation."""
    repr_str = repr(aggregation)
    assert "SimpleAggregation" in repr_str
