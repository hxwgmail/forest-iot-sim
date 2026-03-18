"""Tests for PEGASIS routing protocol."""

import pytest
from app.simulation.routing.pegasis import PEGASISProtocol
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
def pegasis():
    """Create PEGASIS protocol instance."""
    return PEGASISProtocol(seed=42)


@pytest.fixture
def nodes():
    """Create a list of sensor nodes in a line."""
    return [
        create_node(0, 0.0, 0.0),
        create_node(1, 10.0, 0.0),
        create_node(2, 20.0, 0.0),
        create_node(3, 30.0, 0.0),
        create_node(4, 40.0, 0.0),
    ]


@pytest.fixture
def sink():
    """Create a sink node."""
    return create_sink(100, 50.0, 0.0)


def test_pegasis_creation(pegasis):
    """Test PEGASIS protocol creation."""
    assert pegasis.round_number == 0
    assert len(pegasis.chain) == 0
    assert pegasis.leader_id == -1
    assert len(pegasis.node_next_hop) == 0


def test_chain_built(pegasis, nodes, sink):
    """Test that chain contains all alive nodes after setup."""
    pegasis.setup_phase(nodes, sink)

    # Chain should contain all 5 nodes
    assert len(pegasis.chain) == 5

    # All node IDs should be in the chain
    node_ids = {n.node_id for n in nodes}
    chain_ids = set(pegasis.chain)
    assert node_ids == chain_ids


def test_leader_rotates(pegasis, nodes, sink):
    """Test that leader rotates each round."""
    leaders = set()

    for _ in range(5):
        pegasis.setup_phase(nodes, sink)
        leaders.add(pegasis.leader_id)
        pegasis.reset_round()

    # After 5 rounds, should have 5 different leaders (one per node)
    assert len(leaders) == 5


def test_next_hop_toward_leader(pegasis, nodes, sink):
    """Test that next_hop moves packets toward leader."""
    pegasis.setup_phase(nodes, sink)

    leader_id = pegasis.leader_id
    chain = pegasis.chain
    leader_idx = chain.index(leader_id)

    # Nodes left of leader should point right (toward leader)
    for i in range(leader_idx):
        node_id = chain[i]
        next_hop = pegasis.node_next_hop.get(node_id)
        assert next_hop == chain[i + 1], f"Node {node_id} should point to {chain[i+1]}"

    # Nodes right of leader should point left (toward leader)
    for i in range(leader_idx + 1, len(chain)):
        node_id = chain[i]
        next_hop = pegasis.node_next_hop.get(node_id)
        assert next_hop == chain[i - 1], f"Node {node_id} should point to {chain[i-1]}"

    # Leader should point to sink
    assert pegasis.node_next_hop[leader_id] == sink.node_id


def test_chain_rebuilt_on_death(pegasis, nodes, sink):
    """Test that chain is rebuilt when a node dies."""
    # First round - build chain
    pegasis.setup_phase(nodes, sink)
    initial_chain = pegasis.chain.copy()
    assert len(initial_chain) == 5

    pegasis.reset_round()

    # Kill node 2
    nodes[2].consume_energy(nodes[2].energy)  # Drain all energy

    # Second round - chain should be rebuilt
    alive_nodes = [n for n in nodes if n.is_alive()]
    pegasis.setup_phase(alive_nodes, sink)

    # Chain should now have 4 nodes
    assert len(pegasis.chain) == 4

    # Dead node should not be in chain
    assert 2 not in pegasis.chain


def test_single_node(pegasis, sink):
    """Test behavior with only one node."""
    single_node = create_node(0, 10.0, 10.0)

    pegasis.setup_phase([single_node], sink)

    assert len(pegasis.chain) == 1
    assert pegasis.leader_id == 0
    assert pegasis.node_next_hop[0] == sink.node_id


def test_empty_nodes(pegasis, sink):
    """Test behavior with no nodes."""
    pegasis.setup_phase([], sink)

    assert len(pegasis.chain) == 0
    assert len(pegasis.node_next_hop) == 0


def test_get_next_hop(pegasis, nodes, sink):
    """Test get_next_hop method."""
    pegasis.setup_phase(nodes, sink)

    for node in nodes:
        next_hop = pegasis.get_next_hop(node)
        assert next_hop is not None


def test_chain_info(pegasis, nodes, sink):
    """Test get_chain_info method."""
    pegasis.setup_phase(nodes, sink)

    info = pegasis.get_chain_info()

    assert info["chain_length"] == 5
    assert info["round"] == 1
    assert info["leader_id"] == pegasis.leader_id
    assert len(info["chain"]) == 5


def test_pegasis_repr(pegasis, nodes, sink):
    """Test string representation."""
    pegasis.setup_phase(nodes, sink)

    repr_str = repr(pegasis)
    assert "PEGASISProtocol" in repr_str
    assert "round=1" in repr_str
