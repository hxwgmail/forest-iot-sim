"""Tests for Minimum Energy Routing protocol."""

import pytest
import math
from app.simulation.routing.min_energy import MinEnergyRoutingProtocol
from app.simulation.node import SensorNode
from app.models.schemas import (
    SensorNode as SensorNodeData,
    NodeType,
    NodeState,
    Position,
)


def create_node(node_id: int, x: float, y: float, energy: float = 0.5) -> SensorNode:
    """Helper to create a sensor node."""
    node_data = SensorNodeData(
        node_id=node_id,
        node_type=NodeType.SENSOR,
        position=Position(x, y, 0.0),
        energy=energy,
        initial_energy=0.5,
        state=NodeState.ACTIVE if energy > 0 else NodeState.DEAD,
    )
    return SensorNode(node_data)


def create_sink(node_id: int, x: float, y: float) -> SensorNode:
    """Helper to create a sink node."""
    node_data = SensorNodeData(
        node_id=node_id,
        node_type=NodeType.SINK,
        position=Position(x, y, 0.0),
        energy=float('inf'),
        initial_energy=float('inf'),
        state=NodeState.ACTIVE,
    )
    return SensorNode(node_data)


@pytest.fixture
def min_energy():
    """Create MinEnergy routing protocol instance."""
    return MinEnergyRoutingProtocol(seed=42)


@pytest.fixture
def sink():
    """Create a sink node at origin."""
    return create_sink(100, 0.0, 0.0)


def test_min_energy_creation(min_energy):
    """Test MinEnergy protocol creation."""
    assert min_energy.e_elec == 50e-9
    assert min_energy.e_amp == 100e-12
    assert min_energy.round_number == 0
    assert len(min_energy.node_next_hop) == 0


def test_next_hop_is_closer_to_sink(min_energy, sink):
    """Test that selected relay is closer to sink than source."""
    # Create nodes at varying distances from sink (at origin)
    # Node 0: far from sink (100, 0)
    # Node 1: medium distance (50, 0) - potential relay
    # Node 2: close to sink (10, 0) - potential relay
    nodes = [
        create_node(0, 100.0, 0.0),
        create_node(1, 50.0, 0.0),
        create_node(2, 10.0, 0.0),
    ]

    min_energy.setup_phase(nodes, sink)

    # Node 0 should use a relay (not direct to sink)
    # because relay distance is much shorter
    next_hop_0 = min_energy.node_next_hop.get(0)

    # Calculate distances
    def dist_to_sink(node):
        return math.sqrt(node.position.x ** 2 + node.position.y ** 2)

    if next_hop_0 != sink.node_id:
        # If using relay, relay should be closer to sink
        relay_node = next((n for n in nodes if n.node_id == next_hop_0), None)
        assert relay_node is not None
        assert dist_to_sink(relay_node) < dist_to_sink(nodes[0])


def test_nearby_node_goes_direct(min_energy, sink):
    """Test that nodes very close to sink send directly."""
    # Create a node very close to sink
    close_node = create_node(0, 5.0, 0.0)

    # Create another node farther from sink
    far_node = create_node(1, 50.0, 0.0)

    min_energy.setup_phase([close_node, far_node], sink)

    # Close node should go direct to sink
    # (no relay available that is closer to sink and saves energy)
    next_hop_close = min_energy.node_next_hop.get(0)
    assert next_hop_close == sink.node_id


def test_all_nodes_have_route(min_energy, sink):
    """Test that all alive nodes get a route."""
    nodes = [
        create_node(0, 10.0, 10.0),
        create_node(1, 30.0, 30.0),
        create_node(2, 50.0, 50.0),
        create_node(3, 70.0, 70.0),
    ]

    min_energy.setup_phase(nodes, sink)

    # All nodes should have a route
    assert len(min_energy.node_next_hop) == 4

    for node in nodes:
        next_hop = min_energy.get_next_hop(node)
        assert next_hop is not None


def test_no_loop_constraint(min_energy, sink):
    """Test that relay selection prevents loops."""
    # Place nodes in a line from far to close to sink
    nodes = [
        create_node(0, 90.0, 0.0),   # Far
        create_node(1, 70.0, 0.0),
        create_node(2, 50.0, 0.0),
        create_node(3, 30.0, 0.0),
        create_node(4, 10.0, 0.0),   # Close to sink
    ]

    min_energy.setup_phase(nodes, sink)

    # Check that no node points to a node farther from sink
    def dist_to_sink(nid):
        if nid == sink.node_id:
            return 0
        node = next((n for n in nodes if n.node_id == nid), None)
        if node is None:
            return float('inf')
        return math.sqrt(node.position.x ** 2 + node.position.y ** 2)

    for node in nodes:
        next_hop = min_energy.node_next_hop.get(node.node_id)
        assert dist_to_sink(next_hop) < dist_to_sink(node.node_id)


def test_routing_info(min_energy, sink):
    """Test get_routing_info method."""
    nodes = [
        create_node(0, 10.0, 0.0),
        create_node(1, 50.0, 0.0),
    ]

    min_energy.setup_phase(nodes, sink)

    info = min_energy.get_routing_info()

    assert info["round"] == 1
    assert info["total_routes"] == 2
    assert "direct_to_sink" in info
    assert "via_relay" in info


def test_reset_round(min_energy, sink):
    """Test reset_round clears routing table."""
    nodes = [create_node(0, 10.0, 10.0)]
    min_energy.setup_phase(nodes, sink)

    assert len(min_energy.node_next_hop) == 1

    min_energy.reset_round()

    assert len(min_energy.node_next_hop) == 0


def test_min_energy_repr(min_energy, sink):
    """Test string representation."""
    nodes = [create_node(0, 10.0, 10.0)]
    min_energy.setup_phase(nodes, sink)

    repr_str = repr(min_energy)
    assert "MinEnergyRoutingProtocol" in repr_str
    assert "round=1" in repr_str
