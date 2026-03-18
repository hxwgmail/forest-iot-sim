"""Tests for sensor node implementation."""

import pytest
from app.models.schemas import (
    SensorNode as SensorNodeData,
    Position,
    NodeType,
    NodeState,
    Packet,
)
from app.simulation.node import SensorNode


def test_node_creation(sample_node):
    """Test sensor node creation."""
    assert sample_node.node_id == 1
    assert sample_node.energy == 0.5
    assert sample_node.state == NodeState.ACTIVE
    assert sample_node.is_alive() is True


def test_energy_consumption(sample_node):
    """Test energy consumption."""
    initial_energy = sample_node.energy

    # Consume some energy
    sample_node.consume_energy(0.1)
    assert sample_node.energy == pytest.approx(initial_energy - 0.1)
    assert sample_node.is_alive() is True

    # Consume more energy
    sample_node.consume_energy(0.2)
    assert sample_node.energy == pytest.approx(initial_energy - 0.3)


def test_node_death(sample_node):
    """Test node death when energy depleted."""
    # Consume all energy
    sample_node.consume_energy(1.0)

    assert sample_node.energy == 0.0
    assert sample_node.state == NodeState.DEAD
    assert sample_node.is_alive() is False

    # Further energy consumption should have no effect
    sample_node.consume_energy(0.1)
    assert sample_node.energy == 0.0


def test_cluster_head_management(sample_node):
    """Test cluster head status management."""
    assert sample_node.is_cluster_head is False

    # Set as cluster head
    sample_node.set_cluster_head(True)
    assert sample_node.is_cluster_head is True

    # Unset cluster head
    sample_node.set_cluster_head(False)
    assert sample_node.is_cluster_head is False

    # Dead node cannot be cluster head
    sample_node.consume_energy(1.0)
    assert sample_node.state == NodeState.DEAD

    sample_node.set_cluster_head(True)
    assert sample_node.is_cluster_head is False


def test_state_transitions(sample_node):
    """Test node state transitions."""
    # Active to idle
    sample_node.set_state(NodeState.IDLE)
    assert sample_node.state == NodeState.IDLE

    # Idle to sleep
    sample_node.set_state(NodeState.SLEEP)
    assert sample_node.state == NodeState.SLEEP

    # Sleep back to active
    sample_node.set_state(NodeState.ACTIVE)
    assert sample_node.state == NodeState.ACTIVE

    # Dead state is permanent
    sample_node.consume_energy(1.0)
    assert sample_node.state == NodeState.DEAD

    sample_node.set_state(NodeState.ACTIVE)
    assert sample_node.state == NodeState.DEAD


def test_parent_assignment(sample_node):
    """Test parent node assignment for routing."""
    assert sample_node.data.parent_id is None

    # Set parent
    sample_node.set_parent(5)
    assert sample_node.data.parent_id == 5

    # Change parent
    sample_node.set_parent(10)
    assert sample_node.data.parent_id == 10

    # Clear parent
    sample_node.set_parent(None)
    assert sample_node.data.parent_id is None


def test_data_buffer(sample_node):
    """Test packet buffering."""
    # Create sample packets
    packet1 = Packet(
        packet_id=1,
        source_id=1,
        dest_id=0,
        data={"temp": 25.0},
        size=100,
        timestamp=1.0,
    )
    packet2 = Packet(
        packet_id=2,
        source_id=1,
        dest_id=0,
        data={"temp": 26.0},
        size=100,
        timestamp=2.0,
    )

    # Add packets
    sample_node.add_packet(packet1)
    sample_node.add_packet(packet2)

    assert len(sample_node.data.data_buffer) == 2

    # Clear buffer
    packets = sample_node.clear_buffer()
    assert len(packets) == 2
    assert len(sample_node.data.data_buffer) == 0


def test_reset_round(sample_node):
    """Test round reset functionality."""
    # Set up node as cluster head with parent
    sample_node.set_cluster_head(True)
    sample_node.set_parent(5)

    assert sample_node.is_cluster_head is True
    assert sample_node.data.parent_id == 5

    # Reset round
    sample_node.reset_round()

    assert sample_node.is_cluster_head is False
    assert sample_node.data.parent_id is None

    # Energy should not reset
    initial_energy = sample_node.energy
    sample_node.reset_round()
    assert sample_node.energy == initial_energy


def test_energy_ratio(sample_node):
    """Test energy ratio calculation."""
    # Full energy
    assert sample_node.get_energy_ratio() == pytest.approx(1.0)

    # Half energy
    sample_node.consume_energy(0.25)
    assert sample_node.get_energy_ratio() == pytest.approx(0.5)

    # No energy
    sample_node.consume_energy(0.5)
    assert sample_node.get_energy_ratio() == pytest.approx(0.0)
