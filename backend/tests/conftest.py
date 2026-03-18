"""Shared test fixtures and configuration.

This module provides pytest fixtures that can be used across all test files.
"""

import pytest
from app.models.schemas import (
    SensorNode as SensorNodeData,
    Position,
    NodeType,
    NodeState,
    SimulationConfig,
)
from app.simulation.node import SensorNode
from app.simulation.energy import EnergyModel
from app.simulation.channel import ChannelModel
from app.simulation.data_gen import DataGenerator


@pytest.fixture
def sample_position():
    """Create a sample position."""
    return Position(x=50.0, y=50.0, z=0.0)


@pytest.fixture
def sample_node_data(sample_position):
    """Create sample node data."""
    return SensorNodeData(
        node_id=1,
        node_type=NodeType.SENSOR,
        position=sample_position,
        energy=0.5,
        initial_energy=0.5,
        state=NodeState.ACTIVE,
    )


@pytest.fixture
def sample_node(sample_node_data):
    """Create a sample sensor node."""
    return SensorNode(sample_node_data)


@pytest.fixture
def energy_model():
    """Create an energy model with default parameters."""
    return EnergyModel()


@pytest.fixture
def channel_model():
    """Create a channel model with fixed seed."""
    return ChannelModel(seed=42)


@pytest.fixture
def data_generator():
    """Create a data generator with fixed seed."""
    return DataGenerator(seed=42)


@pytest.fixture
def simulation_config():
    """Create default simulation configuration."""
    return SimulationConfig()
