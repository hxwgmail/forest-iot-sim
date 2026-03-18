"""Tests for LEACH routing protocol."""

import pytest
from app.simulation.routing.leach import LEACHProtocol
from app.simulation.node import SensorNode
from app.models.schemas import (
    SensorNode as SensorNodeData,
    Position,
    NodeType,
    NodeState,
)


@pytest.fixture
def leach_protocol():
    """Create LEACH protocol instance."""
    return LEACHProtocol(p=0.05, seed=42)


@pytest.fixture
def sensor_nodes():
    """Create a list of 100 sensor nodes."""
    nodes = []
    for i in range(100):
        data = SensorNodeData(
            node_id=i,
            node_type=NodeType.SENSOR,
            position=Position(x=float(i % 10) * 20, y=float(i // 10) * 20, z=0.0),
            energy=0.5,
            initial_energy=0.5,
            state=NodeState.ACTIVE,
        )
        nodes.append(SensorNode(data))
    return nodes


@pytest.fixture
def small_nodes():
    """Create a small set of 20 sensor nodes."""
    nodes = []
    for i in range(20):
        data = SensorNodeData(
            node_id=i,
            node_type=NodeType.SENSOR,
            position=Position(x=float(i % 5) * 40, y=float(i // 5) * 40, z=0.0),
            energy=0.5,
            initial_energy=0.5,
            state=NodeState.ACTIVE,
        )
        nodes.append(SensorNode(data))
    return nodes


@pytest.fixture
def sink_node():
    """Create a sink node."""
    data = SensorNodeData(
        node_id=100,
        node_type=NodeType.SINK,
        position=Position(x=100.0, y=100.0, z=0.0),
        energy=float('inf'),
        initial_energy=float('inf'),
        state=NodeState.ACTIVE,
    )
    return SensorNode(data)


def test_leach_creation(leach_protocol):
    """Test LEACH protocol creation with default parameters."""
    assert leach_protocol.p == 0.05
    assert leach_protocol.round_number == 0
    assert len(leach_protocol.clusters) == 0
    assert len(leach_protocol.node_ch_map) == 0


def test_setup_phase_elects_cluster_heads(leach_protocol, sensor_nodes, sink_node):
    """Test that setup phase elects approximately p% cluster heads."""
    leach_protocol.setup_phase(sensor_nodes, sink_node)

    # Count cluster heads
    ch_count = sum(1 for n in sensor_nodes if n.is_cluster_head)

    # With p=0.05 and 100 nodes, expect ~5 CHs (allow variance)
    assert ch_count >= 1  # At least one CH (forced election)
    assert ch_count <= 20  # Reasonable upper bound


def test_all_nodes_assigned_to_cluster(leach_protocol, sensor_nodes, sink_node):
    """Test that all non-CH nodes have a parent (assigned to a cluster)."""
    leach_protocol.setup_phase(sensor_nodes, sink_node)

    for node in sensor_nodes:
        if node.is_cluster_head:
            # CHs should have sink as parent
            assert node.data.parent_id == sink_node.node_id
        else:
            # Non-CHs should have a CH as parent
            assert node.data.parent_id is not None
            # Verify parent is a CH
            ch_ids = [n.node_id for n in sensor_nodes if n.is_cluster_head]
            assert node.data.parent_id in ch_ids


def test_get_next_hop_member(leach_protocol, small_nodes, sink_node):
    """Test that non-CH nodes' next hop is their cluster head."""
    leach_protocol.setup_phase(small_nodes, sink_node)

    for node in small_nodes:
        if not node.is_cluster_head:
            next_hop = leach_protocol.get_next_hop(node)
            assert next_hop == node.data.parent_id
            # Verify next hop is a CH
            ch_ids = [n.node_id for n in small_nodes if n.is_cluster_head]
            assert next_hop in ch_ids


def test_get_next_hop_ch(leach_protocol, small_nodes, sink_node):
    """Test that cluster heads' next hop is the sink."""
    leach_protocol.setup_phase(small_nodes, sink_node)

    for node in small_nodes:
        if node.is_cluster_head:
            next_hop = leach_protocol.get_next_hop(node)
            assert next_hop == sink_node.node_id


def test_forced_ch_election(sink_node):
    """Test that at least one CH is elected even if random numbers are unfavorable."""
    # Use a protocol with very low probability
    protocol = LEACHProtocol(p=0.001, seed=123)

    # Create 10 nodes
    nodes = []
    for i in range(10):
        data = SensorNodeData(
            node_id=i,
            node_type=NodeType.SENSOR,
            position=Position(x=float(i) * 10, y=0.0, z=0.0),
            energy=0.5,
            initial_energy=0.5,
            state=NodeState.ACTIVE,
        )
        nodes.append(SensorNode(data))

    protocol.setup_phase(nodes, sink_node)

    # Even with very low p, at least one CH should be elected
    ch_count = sum(1 for n in nodes if n.is_cluster_head)
    assert ch_count >= 1


def test_multiple_rounds_rotation(small_nodes, sink_node):
    """Test that cluster heads rotate over multiple rounds."""
    protocol = LEACHProtocol(p=0.1, seed=42)

    ch_history = set()

    # Run 20 rounds
    for _ in range(20):
        # Reset node states for new round
        for node in small_nodes:
            node.reset_round()

        protocol.setup_phase(small_nodes, sink_node)

        # Record CHs for this round
        for node in small_nodes:
            if node.is_cluster_head:
                ch_history.add(node.node_id)

    # Over 20 rounds, multiple different nodes should have been CHs
    assert len(ch_history) > 3  # More than 3 different CHs


def test_cluster_info(leach_protocol, sensor_nodes, sink_node):
    """Test get_cluster_info returns correct format."""
    leach_protocol.setup_phase(sensor_nodes, sink_node)

    info = leach_protocol.get_cluster_info()

    assert "num_clusters" in info
    assert "clusters" in info
    assert "round" in info

    assert info["round"] == 1
    assert info["num_clusters"] == len(info["clusters"])
    assert info["num_clusters"] > 0


def test_reset_round(leach_protocol, sensor_nodes, sink_node):
    """Test reset_round clears cluster information but keeps round number."""
    leach_protocol.setup_phase(sensor_nodes, sink_node)

    round_before = leach_protocol.round_number
    assert len(leach_protocol.clusters) > 0

    leach_protocol.reset_round()

    # Clusters should be cleared
    assert len(leach_protocol.clusters) == 0
    assert len(leach_protocol.node_ch_map) == 0

    # Round number should NOT be reset
    assert leach_protocol.round_number == round_before
