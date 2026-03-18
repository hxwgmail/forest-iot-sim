"""Core data structures and Pydantic models for Forest IoT Simulation.

This module defines all the data structures used in the simulation engine
and the corresponding Pydantic models for API request/response validation.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field


class NodeType(str, Enum):
    """Type of network node."""
    SENSOR = "sensor"           # Ground sensor
    GATEWAY = "gateway"         # Gateway node
    UAV = "uav"                 # Unmanned Aerial Vehicle
    UGV = "ugv"                 # Unmanned Ground Vehicle
    SINK = "sink"               # Sink node


class NodeState(str, Enum):
    """State of a network node."""
    ACTIVE = "active"
    IDLE = "idle"
    SLEEP = "sleep"
    DEAD = "dead"


@dataclass
class Position:
    """3D position coordinates.

    Attributes:
        x: X-coordinate in meters
        y: Y-coordinate in meters
        z: Z-coordinate in meters (default 0.0 for ground nodes)
    """
    x: float
    y: float
    z: float = 0.0


@dataclass
class SensorNode:
    """Sensor node in the WSN.

    Attributes:
        node_id: Unique identifier
        node_type: Type of the node
        position: 3D position
        energy: Remaining energy in Joules
        initial_energy: Initial energy in Joules
        state: Current node state
        cluster_head: Whether this node is a cluster head
        parent_id: Parent node ID in routing tree
        data_buffer: Buffer for storing packets
    """
    node_id: int
    node_type: NodeType
    position: Position
    energy: float
    initial_energy: float
    state: NodeState = NodeState.ACTIVE
    cluster_head: bool = False
    parent_id: Optional[int] = None
    data_buffer: List = field(default_factory=list)


@dataclass
class Packet:
    """Data packet in the network.

    Attributes:
        packet_id: Unique packet identifier
        source_id: Source node ID
        dest_id: Destination node ID
        data: Sensor data payload
        size: Packet size in bits
        timestamp: Simulation timestamp
        hops: Number of hops traversed
        dropped: Whether packet was dropped
    """
    packet_id: int
    source_id: int
    dest_id: int
    data: dict
    size: int
    timestamp: float
    hops: int = 0
    dropped: bool = False


@dataclass
class SimulationConfig:
    """Configuration parameters for simulation.

    Attributes:
        area_width: Simulation area width in meters
        area_height: Simulation area height in meters
        num_sensors: Number of sensor nodes
        num_uav: Number of UAVs
        num_ugv: Number of UGVs
        sink_position: Position of the sink node
        initial_energy: Initial energy per node in Joules
        mac_protocol: MAC protocol to use (csma_ca | tdma)
        routing_protocol: Routing protocol (leach | pegasis | min_energy)
        max_rounds: Maximum simulation rounds
        packet_size: Packet size in bits
    """
    area_width: float = 200.0
    area_height: float = 200.0
    num_sensors: int = 100
    num_uav: int = 0
    num_ugv: int = 0
    sink_position: Position = field(default_factory=lambda: Position(100, 100))
    initial_energy: float = 0.5
    mac_protocol: str = "csma_ca"
    routing_protocol: str = "leach"
    max_rounds: int = 2000
    packet_size: int = 4000


@dataclass
class SimulationResult:
    """Results from a simulation run.

    Attributes:
        rounds_completed: Total rounds executed
        alive_nodes_per_round: Number of alive nodes in each round
        energy_per_round: Average energy per round
        packets_delivered: Total packets successfully delivered
        packets_dropped: Total packets dropped
        avg_delay: Average end-to-end delay
        fnd_round: First Node Dead round
        lnd_round: Last Node Dead round
        throughput: Network throughput in bps
    """
    rounds_completed: int
    alive_nodes_per_round: List[int]
    energy_per_round: List[float]
    packets_delivered: int
    packets_dropped: int
    avg_delay: float
    fnd_round: int
    lnd_round: int
    throughput: float


# Pydantic models for API

class PositionModel(BaseModel):
    """Pydantic model for Position."""
    x: float
    y: float
    z: float = 0.0


class SimulationConfigModel(BaseModel):
    """Pydantic model for simulation configuration."""
    area_width: float = Field(200.0, gt=0, description="Simulation area width in meters")
    area_height: float = Field(200.0, gt=0, description="Simulation area height in meters")
    num_sensors: int = Field(100, gt=0, le=1000, description="Number of sensor nodes")
    num_uav: int = Field(0, ge=0, le=10, description="Number of UAVs")
    num_ugv: int = Field(0, ge=0, le=10, description="Number of UGVs")
    sink_position: PositionModel = Field(default_factory=lambda: PositionModel(x=100, y=100))
    initial_energy: float = Field(0.5, gt=0, le=10, description="Initial energy in Joules")
    mac_protocol: str = Field("csma_ca", pattern="^(csma_ca|tdma)$")
    routing_protocol: str = Field("leach", pattern="^(leach|pegasis|min_energy)$")
    max_rounds: int = Field(2000, gt=0, le=10000, description="Maximum simulation rounds")
    packet_size: int = Field(4000, gt=0, le=10000, description="Packet size in bits")


class NodeStateModel(BaseModel):
    """Pydantic model for node state."""
    node_id: int
    node_type: NodeType
    position: PositionModel
    energy: float
    state: NodeState
    cluster_head: bool = False
    parent_id: Optional[int] = None


class SimulationResultModel(BaseModel):
    """Pydantic model for simulation results."""
    rounds_completed: int
    alive_nodes_per_round: List[int]
    energy_per_round: List[float]
    packets_delivered: int
    packets_dropped: int
    avg_delay: float
    fnd_round: int
    lnd_round: int
    throughput: float


class HealthResponse(BaseModel):
    """Health check response."""
    status: str


# Comparison API models

class ProtocolConfig(BaseModel):
    """Protocol configuration for comparison."""
    mac_protocol: str = Field("csma_ca", pattern="^(csma_ca|tdma)$")
    routing_protocol: str = Field("leach", pattern="^(leach|pegasis|min_energy)$")


class CompareRequest(BaseModel):
    """Request model for protocol comparison."""
    configs: List[ProtocolConfig] = Field(
        ...,
        min_length=1,
        max_length=6,
        description="List of protocol combinations to compare"
    )
    num_sensors: int = Field(100, gt=0, le=500)
    area_width: float = Field(200.0, gt=0)
    area_height: float = Field(200.0, gt=0)
    initial_energy: float = Field(0.5, gt=0, le=10)
    max_rounds: int = Field(500, gt=0, le=2000)
    seed: int = Field(42, ge=0)


class CompareResultItem(BaseModel):
    """Single experiment result in comparison."""
    mac: str
    routing: str
    fnd: int
    lnd: int
    packets_delivered: int
    packets_dropped: int
    loss_rate: float
    avg_delay: float
    throughput: float
    alive_per_round: List[int]
    energy_per_round: List[float]
    rounds_completed: int


class CompareResponse(BaseModel):
    """Response model for protocol comparison."""
    experiments: List[CompareResultItem]
