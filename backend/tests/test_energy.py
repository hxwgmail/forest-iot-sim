"""Tests for energy model."""

import pytest
from app.simulation.energy import EnergyModel


def test_tx_energy_calculation(energy_model):
    """Test transmission energy calculation."""
    # E_tx = E_elec * k + E_amp * k * d²
    k = 4000  # bits
    d = 10.0  # meters

    energy = energy_model.tx_energy(k, d)

    # Expected: (50e-9 * 4000) + (100e-12 * 4000 * 100)
    expected = (50e-9 * 4000) + (100e-12 * 4000 * 100)
    assert energy == pytest.approx(expected)
    assert energy > 0


def test_rx_energy_calculation(energy_model):
    """Test reception energy calculation."""
    # E_rx = E_elec * k
    k = 4000  # bits

    energy = energy_model.rx_energy(k)

    # Expected: 50e-9 * 4000
    expected = 50e-9 * 4000
    assert energy == pytest.approx(expected)
    assert energy > 0


def test_aggregation_energy(energy_model):
    """Test data aggregation energy calculation."""
    k = 4000  # bits
    num_signals = 5

    energy = energy_model.aggregation_energy(k, num_signals)

    # Expected: 5e-9 * 4000 * 5
    expected = 5e-9 * 4000 * 5
    assert energy == pytest.approx(expected)
    assert energy > 0


def test_idle_and_sleep_energy(energy_model):
    """Test idle and sleep energy consumption."""
    duration = 1.0  # seconds

    # Idle energy
    idle_energy = energy_model.idle_energy(duration)
    assert idle_energy == pytest.approx(1e-6)

    # Sleep energy
    sleep_energy = energy_model.sleep_energy(duration)
    assert sleep_energy == pytest.approx(1e-9)

    # Sleep should consume less than idle
    assert sleep_energy < idle_energy


def test_energy_with_zero_inputs(energy_model):
    """Test energy calculations with zero inputs."""
    # Zero bits
    assert energy_model.tx_energy(0, 10.0) == 0.0
    assert energy_model.rx_energy(0) == 0.0
    assert energy_model.aggregation_energy(0, 5) == 0.0

    # Zero distance
    assert energy_model.tx_energy(4000, 0.0) == pytest.approx(50e-9 * 4000)

    # Zero duration
    assert energy_model.idle_energy(0.0) == 0.0
    assert energy_model.sleep_energy(0.0) == 0.0


def test_energy_scales_with_distance(energy_model):
    """Test that transmission energy scales with distance squared."""
    k = 4000
    d1 = 10.0
    d2 = 20.0

    energy1 = energy_model.tx_energy(k, d1)
    energy2 = energy_model.tx_energy(k, d2)

    # Energy should scale approximately with d²
    # (ignoring the constant electronics term)
    ratio = (energy2 - energy_model.e_elec * k) / (energy1 - energy_model.e_elec * k)
    assert ratio == pytest.approx((d2 / d1) ** 2)


def test_total_transmission_energy(energy_model):
    """Test total transmission energy with aggregation."""
    k = 4000
    d = 10.0
    num_aggregated = 3

    tx_e, agg_e = energy_model.total_transmission_energy(k, d, num_aggregated)

    # Check components
    assert tx_e == energy_model.tx_energy(k, d)
    assert agg_e == energy_model.aggregation_energy(k, num_aggregated)

    # Without aggregation
    tx_e2, agg_e2 = energy_model.total_transmission_energy(k, d, 0)
    assert agg_e2 == 0.0
