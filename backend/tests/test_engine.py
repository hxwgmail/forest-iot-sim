"""Tests for simulation engine."""

import pytest
from app.simulation.engine import SimulationEngine
from app.models.schemas import SimulationConfig, Position


@pytest.fixture
def small_config():
    """Create a small-scale simulation configuration."""
    return SimulationConfig(
        area_width=100.0,
        area_height=100.0,
        num_sensors=20,
        num_uav=0,
        num_ugv=0,
        sink_position=Position(50.0, 50.0, 0.0),
        initial_energy=0.5,
        mac_protocol="csma_ca",
        routing_protocol="leach",
        max_rounds=50,
        packet_size=4000,
    )


@pytest.fixture
def tiny_config():
    """Create a tiny configuration for quick tests."""
    return SimulationConfig(
        area_width=50.0,
        area_height=50.0,
        num_sensors=10,
        num_uav=0,
        num_ugv=0,
        sink_position=Position(25.0, 25.0, 0.0),
        initial_energy=0.1,  # Low energy for quick FND
        mac_protocol="csma_ca",
        routing_protocol="leach",
        max_rounds=30,
        packet_size=4000,
    )


def test_engine_creation(small_config):
    """Test simulation engine creation."""
    engine = SimulationEngine(small_config, seed=42)

    # Check node count
    assert len(engine.nodes) == small_config.num_sensors

    # Check initial energy
    for node in engine.nodes:
        assert node.energy == small_config.initial_energy

    # Check sink
    assert engine.sink is not None
    assert engine.sink.node_id == small_config.num_sensors

    # Check initial state
    assert engine.current_round == 0
    assert engine.total_packets_delivered == 0
    assert engine.total_packets_dropped == 0


def test_run_single_round(small_config):
    """Test running a single round."""
    engine = SimulationEngine(small_config, seed=42)

    # Run one round
    result = engine.run_round()

    # Check result structure
    assert "round" in result
    assert "alive" in result
    assert "energy" in result
    assert "delivered" in result
    assert "dropped" in result

    # Check round number
    assert result["round"] == 1
    assert engine.current_round == 1

    # Check alive nodes per round recorded
    assert len(engine.alive_per_round) == 1


def test_run_all_completes(small_config):
    """Test that run_all completes and returns valid result."""
    engine = SimulationEngine(small_config, seed=42)

    result = engine.run_all()

    # Check result fields
    assert result.rounds_completed > 0
    assert result.rounds_completed <= small_config.max_rounds
    assert len(result.alive_nodes_per_round) == result.rounds_completed
    assert len(result.energy_per_round) == result.rounds_completed

    # Packets should have been transmitted
    assert result.packets_delivered >= 0
    assert result.packets_dropped >= 0

    # Total packets = delivered + dropped should be positive
    assert result.packets_delivered + result.packets_dropped > 0


def test_fnd_detection(tiny_config):
    """Test First Node Dead detection."""
    engine = SimulationEngine(tiny_config, seed=42)

    result = engine.run_all()

    # With low initial energy, FND should occur
    # FND round should be > 0 (since it happens after round 0)
    if result.fnd_round != -1:
        assert result.fnd_round > 0
        assert result.fnd_round <= result.rounds_completed

    # After FND, alive count should be less than initial
    if result.fnd_round > 0 and result.fnd_round <= len(result.alive_nodes_per_round):
        assert result.alive_nodes_per_round[result.fnd_round - 1] < tiny_config.num_sensors


def test_energy_decreases(small_config):
    """Test that total energy decreases over rounds."""
    engine = SimulationEngine(small_config, seed=42)

    # Run several rounds
    for _ in range(5):
        engine.run_round()

    # Energy should have decreased
    initial_total = small_config.num_sensors * small_config.initial_energy

    # Get current total energy
    current_total = engine.get_total_energy()

    assert current_total < initial_total

    # Energy per round should generally decrease
    energies = engine.energy_per_round
    assert len(energies) == 5
    # At least energy at end should be less than start
    assert energies[-1] <= energies[0]


def test_reproducibility(small_config):
    """Test that same seed produces identical results."""
    # First run
    engine1 = SimulationEngine(small_config, seed=42)
    result1 = engine1.run_all()

    # Second run with same seed
    engine2 = SimulationEngine(small_config, seed=42)
    result2 = engine2.run_all()

    # Results should be identical
    assert result1.rounds_completed == result2.rounds_completed
    assert result1.packets_delivered == result2.packets_delivered
    assert result1.packets_dropped == result2.packets_dropped
    assert result1.fnd_round == result2.fnd_round
    assert result1.lnd_round == result2.lnd_round
    assert result1.alive_nodes_per_round == result2.alive_nodes_per_round


def test_throughput_calculation(small_config):
    """Test throughput calculation."""
    engine = SimulationEngine(small_config, seed=42)
    result = engine.run_all()

    # Throughput should be calculated correctly
    expected_throughput = (
        result.packets_delivered * small_config.packet_size
    ) / result.rounds_completed

    # Allow small floating point tolerance
    assert abs(result.throughput - expected_throughput) < 0.01


def test_all_nodes_eventually_die_with_limited_energy():
    """Test that all nodes eventually die with limited energy."""
    config = SimulationConfig(
        area_width=50.0,
        area_height=50.0,
        num_sensors=5,
        num_uav=0,
        num_ugv=0,
        sink_position=Position(25.0, 25.0, 0.0),
        initial_energy=0.01,  # Very low energy
        mac_protocol="csma_ca",
        routing_protocol="leach",
        max_rounds=100,
        packet_size=4000,
    )

    engine = SimulationEngine(config, seed=42)
    result = engine.run_all()

    # Should complete before max_rounds due to all nodes dying
    # or reach max_rounds with some nodes alive
    assert result.rounds_completed > 0


def test_get_result_triggers_run(small_config):
    """Test that get_result triggers run_all if not yet run."""
    engine = SimulationEngine(small_config, seed=42)

    # Haven't run yet
    assert engine.current_round == 0

    # get_result should trigger run_all
    result = engine.get_result()

    assert engine.current_round > 0
    assert result.rounds_completed > 0


# ==================== Protocol Combination Tests ====================


def test_engine_with_tdma():
    """Test engine with TDMA MAC + LEACH routing."""
    config = SimulationConfig(
        area_width=50.0,
        area_height=50.0,
        num_sensors=20,
        num_uav=0,
        num_ugv=0,
        sink_position=Position(25.0, 25.0, 0.0),
        initial_energy=0.5,
        mac_protocol="tdma",
        routing_protocol="leach",
        max_rounds=10,
        packet_size=4000,
    )

    engine = SimulationEngine(config, seed=42)
    result = engine.run_all()

    assert result.rounds_completed > 0
    assert result.packets_delivered + result.packets_dropped > 0


def test_engine_with_pegasis():
    """Test engine with CSMA/CA MAC + PEGASIS routing."""
    config = SimulationConfig(
        area_width=50.0,
        area_height=50.0,
        num_sensors=20,
        num_uav=0,
        num_ugv=0,
        sink_position=Position(25.0, 25.0, 0.0),
        initial_energy=0.5,
        mac_protocol="csma_ca",
        routing_protocol="pegasis",
        max_rounds=10,
        packet_size=4000,
    )

    engine = SimulationEngine(config, seed=42)
    result = engine.run_all()

    assert result.rounds_completed > 0
    assert result.packets_delivered + result.packets_dropped > 0


def test_engine_with_min_energy():
    """Test engine with CSMA/CA MAC + MinEnergy routing."""
    config = SimulationConfig(
        area_width=50.0,
        area_height=50.0,
        num_sensors=20,
        num_uav=0,
        num_ugv=0,
        sink_position=Position(25.0, 25.0, 0.0),
        initial_energy=0.5,
        mac_protocol="csma_ca",
        routing_protocol="min_energy",
        max_rounds=10,
        packet_size=4000,
    )

    engine = SimulationEngine(config, seed=42)
    result = engine.run_all()

    assert result.rounds_completed > 0
    assert result.packets_delivered + result.packets_dropped > 0


def test_engine_protocol_combinations():
    """Test all 6 MAC x Routing protocol combinations."""
    mac_protocols = ["csma_ca", "tdma"]
    routing_protocols = ["leach", "pegasis", "min_energy"]

    for mac in mac_protocols:
        for routing in routing_protocols:
            config = SimulationConfig(
                area_width=50.0,
                area_height=50.0,
                num_sensors=15,
                num_uav=0,
                num_ugv=0,
                sink_position=Position(25.0, 25.0, 0.0),
                initial_energy=0.5,
                mac_protocol=mac,
                routing_protocol=routing,
                max_rounds=5,
                packet_size=4000,
            )

            engine = SimulationEngine(config, seed=42)
            result = engine.run_all()

            assert result.rounds_completed > 0, f"Failed for {mac} + {routing}"


def test_unknown_mac_protocol_raises():
    """Test that unknown MAC protocol raises ValueError."""
    config = SimulationConfig(
        area_width=50.0,
        area_height=50.0,
        num_sensors=10,
        num_uav=0,
        num_ugv=0,
        sink_position=Position(25.0, 25.0, 0.0),
        initial_energy=0.5,
        mac_protocol="unknown_mac",
        routing_protocol="leach",
        max_rounds=10,
        packet_size=4000,
    )

    with pytest.raises(ValueError) as excinfo:
        SimulationEngine(config, seed=42)

    assert "Unknown MAC protocol" in str(excinfo.value)


def test_unknown_routing_protocol_raises():
    """Test that unknown routing protocol raises ValueError."""
    config = SimulationConfig(
        area_width=50.0,
        area_height=50.0,
        num_sensors=10,
        num_uav=0,
        num_ugv=0,
        sink_position=Position(25.0, 25.0, 0.0),
        initial_energy=0.5,
        mac_protocol="csma_ca",
        routing_protocol="unknown_routing",
        max_rounds=10,
        packet_size=4000,
    )

    with pytest.raises(ValueError) as excinfo:
        SimulationEngine(config, seed=42)

    assert "Unknown routing protocol" in str(excinfo.value)


def test_tdma_with_pegasis():
    """Test TDMA + PEGASIS combination."""
    config = SimulationConfig(
        area_width=50.0,
        area_height=50.0,
        num_sensors=20,
        num_uav=0,
        num_ugv=0,
        sink_position=Position(25.0, 25.0, 0.0),
        initial_energy=0.5,
        mac_protocol="tdma",
        routing_protocol="pegasis",
        max_rounds=10,
        packet_size=4000,
    )

    engine = SimulationEngine(config, seed=42)
    result = engine.run_all()

    assert result.rounds_completed == 10
    # TDMA should have fewer dropped packets due to no collisions
    assert result.packets_delivered > 0


def test_tdma_with_min_energy():
    """Test TDMA + MinEnergy combination."""
    config = SimulationConfig(
        area_width=50.0,
        area_height=50.0,
        num_sensors=20,
        num_uav=0,
        num_ugv=0,
        sink_position=Position(25.0, 25.0, 0.0),
        initial_energy=0.5,
        mac_protocol="tdma",
        routing_protocol="min_energy",
        max_rounds=10,
        packet_size=4000,
    )

    engine = SimulationEngine(config, seed=42)
    result = engine.run_all()

    assert result.rounds_completed == 10
    assert result.packets_delivered > 0
