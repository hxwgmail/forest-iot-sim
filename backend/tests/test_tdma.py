"""Tests for TDMA MAC protocol."""

import pytest
import numpy as np
from app.simulation.mac.tdma import TDMAProtocol
from app.simulation.channel import ChannelModel
from app.simulation.node import SensorNode
from app.models.schemas import (
    SensorNode as SensorNodeData,
    NodeType,
    NodeState,
    Position,
    Packet,
)


@pytest.fixture
def tdma():
    """Create TDMA protocol instance."""
    return TDMAProtocol(frame_size=100, slot_time=0.001, seed=42)


@pytest.fixture
def channel():
    """Create channel model."""
    return ChannelModel(seed=42)


@pytest.fixture
def sensor_node():
    """Create a sensor node."""
    node_data = SensorNodeData(
        node_id=1,
        node_type=NodeType.SENSOR,
        position=Position(10.0, 10.0, 0.0),
        energy=0.5,
        initial_energy=0.5,
        state=NodeState.ACTIVE,
    )
    return SensorNode(node_data)


@pytest.fixture
def dead_node():
    """Create a dead sensor node."""
    node_data = SensorNodeData(
        node_id=2,
        node_type=NodeType.SENSOR,
        position=Position(20.0, 20.0, 0.0),
        energy=0.0,
        initial_energy=0.5,
        state=NodeState.DEAD,
    )
    return SensorNode(node_data)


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


def test_tdma_creation(tdma):
    """Test TDMA protocol creation with default parameters."""
    assert tdma.frame_size == 100
    assert tdma.slot_time == 0.001
    assert len(tdma.schedule) == 0
    assert tdma.current_slot == 0
    assert tdma.success_count == 0
    assert tdma.fail_count == 0


def test_assign_slots(tdma):
    """Test time slot assignment."""
    node_ids = [5, 3, 1, 4, 2]
    tdma.assign_slots(node_ids)

    # All nodes should be assigned
    assert len(tdma.schedule) == 5

    # Slots should be assigned in sorted order of node IDs
    assert tdma.schedule[1] == 0
    assert tdma.schedule[2] == 1
    assert tdma.schedule[3] == 2
    assert tdma.schedule[4] == 3
    assert tdma.schedule[5] == 4


def test_no_collision(tdma, sensor_node, sample_packet, channel):
    """Test that TDMA has zero collision rate."""
    # Assign slot to the node
    tdma.assign_slots([sensor_node.node_id])

    # Multiple transmissions
    for _ in range(10):
        tdma.try_transmit_with_distance(
            sensor_node, sample_packet, channel, 10.0
        )

    stats = tdma.get_stats()
    assert stats["collision_rate"] == 0.0


def test_transmit_success(tdma, sensor_node, sample_packet, channel):
    """Test successful transmission at short distance."""
    tdma.assign_slots([sensor_node.node_id])

    # Use short distance for high success probability
    success_count = 0
    for _ in range(20):
        packet = Packet(
            packet_id=1,
            source_id=1,
            dest_id=0,
            data={"temperature": 25.0},
            size=4000,
            timestamp=1.0,
            hops=0,
            dropped=False,
        )
        if tdma.try_transmit_with_distance(sensor_node, packet, channel, 5.0):
            success_count += 1

    # At short distance, most transmissions should succeed
    assert success_count > 10


def test_dead_node_fails(tdma, dead_node, sample_packet, channel):
    """Test that dead nodes cannot transmit."""
    tdma.assign_slots([dead_node.node_id])

    result = tdma.try_transmit_with_distance(
        dead_node, sample_packet, channel, 10.0
    )

    assert result is False


def test_unassigned_node_fails(tdma, sensor_node, sample_packet, channel):
    """Test that unassigned nodes cannot transmit."""
    # Do NOT assign slot to the node
    result = tdma.try_transmit_with_distance(
        sensor_node, sample_packet, channel, 10.0
    )

    assert result is False
    assert sample_packet.dropped is True
    assert tdma.fail_count == 1


def test_reset_round(tdma, sensor_node, sample_packet, channel):
    """Test that reset_round clears stats but keeps schedule."""
    # Setup and transmit
    tdma.assign_slots([sensor_node.node_id])
    tdma.try_transmit_with_distance(sensor_node, sample_packet, channel, 10.0)

    # Reset
    tdma.reset_round()

    # Stats should be reset
    assert tdma.success_count == 0
    assert tdma.fail_count == 0
    assert tdma.current_slot == 0

    # Schedule should be preserved
    assert len(tdma.schedule) == 1
    assert sensor_node.node_id in tdma.schedule


def test_tdma_repr(tdma):
    """Test string representation."""
    repr_str = repr(tdma)
    assert "TDMAProtocol" in repr_str
    assert "frame_size=100" in repr_str
