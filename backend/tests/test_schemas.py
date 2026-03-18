"""Tests for Pydantic schemas."""

import pytest
from pydantic import ValidationError
from app.models.schemas import (
    PositionModel,
    SimulationConfigModel,
    NodeStateModel,
    SimulationResultModel,
    NodeType,
    NodeState,
)


def test_position_model_validation():
    """Test Position model validation."""
    # Valid position
    pos = PositionModel(x=10.0, y=20.0, z=5.0)
    assert pos.x == 10.0
    assert pos.y == 20.0
    assert pos.z == 5.0

    # Default z value
    pos2 = PositionModel(x=10.0, y=20.0)
    assert pos2.z == 0.0


def test_simulation_config_validation():
    """Test SimulationConfig model validation."""
    # Valid config
    config = SimulationConfigModel(
        area_width=200.0,
        area_height=200.0,
        num_sensors=100,
        initial_energy=0.5,
    )
    assert config.area_width == 200.0
    assert config.num_sensors == 100

    # Invalid: negative area
    with pytest.raises(ValidationError):
        SimulationConfigModel(area_width=-100.0)

    # Invalid: zero sensors
    with pytest.raises(ValidationError):
        SimulationConfigModel(num_sensors=0)

    # Invalid: too many sensors
    with pytest.raises(ValidationError):
        SimulationConfigModel(num_sensors=2000)

    # Invalid: MAC protocol
    with pytest.raises(ValidationError):
        SimulationConfigModel(mac_protocol="invalid")

    # Invalid: routing protocol
    with pytest.raises(ValidationError):
        SimulationConfigModel(routing_protocol="invalid")


def test_node_state_model():
    """Test NodeState model."""
    node_state = NodeStateModel(
        node_id=1,
        node_type=NodeType.SENSOR,
        position=PositionModel(x=50.0, y=50.0),
        energy=0.5,
        state=NodeState.ACTIVE,
    )

    assert node_state.node_id == 1
    assert node_state.node_type == NodeType.SENSOR
    assert node_state.state == NodeState.ACTIVE
    assert node_state.cluster_head is False


def test_simulation_result_model():
    """Test SimulationResult model."""
    result = SimulationResultModel(
        rounds_completed=100,
        alive_nodes_per_round=[100] * 100,
        energy_per_round=[0.5] * 100,
        packets_delivered=1000,
        packets_dropped=10,
        avg_delay=0.05,
        fnd_round=50,
        lnd_round=95,
        throughput=8000.0,
    )

    assert result.rounds_completed == 100
    assert result.packets_delivered == 1000
    assert result.fnd_round == 50
    assert result.lnd_round == 95


def test_config_defaults():
    """Test default values in configuration."""
    config = SimulationConfigModel()

    assert config.area_width == 200.0
    assert config.area_height == 200.0
    assert config.num_sensors == 100
    assert config.num_uav == 0
    assert config.num_ugv == 0
    assert config.initial_energy == 0.5
    assert config.mac_protocol == "csma_ca"
    assert config.routing_protocol == "leach"
    assert config.max_rounds == 2000
    assert config.packet_size == 4000


def test_enum_validation():
    """Test enum validation for node types and states."""
    # Valid node type
    node = NodeStateModel(
        node_id=1,
        node_type=NodeType.SENSOR,
        position=PositionModel(x=0, y=0),
        energy=0.5,
        state=NodeState.ACTIVE,
    )
    assert node.node_type == NodeType.SENSOR

    # Valid state
    assert node.state == NodeState.ACTIVE

    # String values should also work
    node2 = NodeStateModel(
        node_id=2,
        node_type="sensor",
        position=PositionModel(x=0, y=0),
        energy=0.5,
        state="active",
    )
    assert node2.node_type == NodeType.SENSOR
    assert node2.state == NodeState.ACTIVE
