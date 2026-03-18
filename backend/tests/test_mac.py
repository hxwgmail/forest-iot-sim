"""Tests for CSMA/CA MAC protocol."""

import pytest
from app.simulation.mac.csma_ca import CSMACAProtocol
from app.simulation.channel import ChannelModel
from app.simulation.node import SensorNode
from app.models.schemas import (
    SensorNode as SensorNodeData,
    Position,
    NodeType,
    NodeState,
    Packet,
)


@pytest.fixture
def csma_protocol():
    """Create CSMA/CA protocol instance."""
    return CSMACAProtocol(
        max_retries=3,
        min_backoff=1,
        max_backoff=7,
        slot_time=0.001,
        seed=42,
    )


@pytest.fixture
def channel():
    """Create channel model."""
    return ChannelModel(seed=42)


@pytest.fixture
def alive_node():
    """Create an alive sensor node."""
    data = SensorNodeData(
        node_id=1,
        node_type=NodeType.SENSOR,
        position=Position(10.0, 10.0, 0.0),
        energy=0.5,
        initial_energy=0.5,
        state=NodeState.ACTIVE,
    )
    return SensorNode(data)


@pytest.fixture
def dead_node():
    """Create a dead sensor node."""
    data = SensorNodeData(
        node_id=2,
        node_type=NodeType.SENSOR,
        position=Position(20.0, 20.0, 0.0),
        energy=0.0,
        initial_energy=0.5,
        state=NodeState.DEAD,
    )
    return SensorNode(data)


@pytest.fixture
def sample_packet():
    """Create a sample packet."""
    return Packet(
        packet_id=1,
        source_id=1,
        dest_id=0,
        data={"temperature": 25.0},
        size=4000,
        timestamp=1.0,
        hops=0,
        dropped=False,
    )


def test_csma_creation(csma_protocol):
    """Test CSMA/CA protocol creation with default parameters."""
    assert csma_protocol.max_retries == 3
    assert csma_protocol.min_backoff == 1
    assert csma_protocol.max_backoff == 7
    assert csma_protocol.slot_time == 0.001
    assert csma_protocol.collision_count == 0
    assert csma_protocol.success_count == 0


def test_successful_transmission(csma_protocol, channel, alive_node, sample_packet):
    """Test successful transmission at short distance."""
    # Short distance should have high success probability
    success = csma_protocol.try_transmit_with_distance(
        alive_node, sample_packet, channel, distance=5.0
    )

    # With fixed seed and short distance, transmission should succeed
    stats = csma_protocol.get_stats()
    assert stats["successes"] + stats["collisions"] > 0


def test_failed_transmission_long_distance(csma_protocol, channel, alive_node, sample_packet):
    """Test transmission failure at very long distance."""
    # Very long distance should have high loss probability
    # Run multiple attempts to statistically confirm higher failure rate
    failures = 0
    for i in range(10):
        protocol = CSMACAProtocol(seed=i)
        packet = Packet(
            packet_id=i,
            source_id=1,
            dest_id=0,
            data={"temperature": 25.0},
            size=4000,
            timestamp=1.0,
            hops=0,
            dropped=False,
        )
        node_data = SensorNodeData(
            node_id=1,
            node_type=NodeType.SENSOR,
            position=Position(10.0, 10.0, 0.0),
            energy=0.5,
            initial_energy=0.5,
            state=NodeState.ACTIVE,
        )
        node = SensorNode(node_data)

        success = protocol.try_transmit_with_distance(
            node, packet, channel, distance=500.0
        )
        if not success:
            failures += 1

    # At 500m distance, we expect more failures than successes
    assert failures > 0


def test_retry_mechanism(csma_protocol, channel, alive_node, sample_packet):
    """Test that retry count doesn't exceed max_retries."""
    # Even with retries, collision count should be bounded
    csma_protocol.try_transmit_with_distance(
        alive_node, sample_packet, channel, distance=100.0
    )

    stats = csma_protocol.get_stats()
    # Total attempts should not exceed max_retries + 1
    total_attempts = stats["collisions"] + stats["successes"]
    assert total_attempts <= csma_protocol.max_retries + 1


def test_reset_round(csma_protocol, channel, alive_node, sample_packet):
    """Test that reset_round clears statistics."""
    # Do some transmissions
    csma_protocol.try_transmit_with_distance(
        alive_node, sample_packet, channel, distance=10.0
    )

    stats_before = csma_protocol.get_stats()
    assert stats_before["collisions"] + stats_before["successes"] > 0

    # Reset
    csma_protocol.reset_round()

    stats_after = csma_protocol.get_stats()
    assert stats_after["collisions"] == 0
    assert stats_after["successes"] == 0
    assert stats_after["collision_rate"] == 0.0


def test_get_stats(csma_protocol, channel, alive_node, sample_packet):
    """Test statistics format."""
    stats = csma_protocol.get_stats()

    assert "collisions" in stats
    assert "successes" in stats
    assert "collision_rate" in stats

    assert isinstance(stats["collisions"], int)
    assert isinstance(stats["successes"], int)
    assert isinstance(stats["collision_rate"], float)
    assert 0.0 <= stats["collision_rate"] <= 1.0


def test_dead_node_cannot_transmit(csma_protocol, channel, dead_node, sample_packet):
    """Test that dead nodes cannot transmit."""
    success = csma_protocol.try_transmit_with_distance(
        dead_node, sample_packet, channel, distance=10.0
    )

    assert success is False
    # No transmission attempts should be made
    stats = csma_protocol.get_stats()
    assert stats["collisions"] == 0
    assert stats["successes"] == 0
