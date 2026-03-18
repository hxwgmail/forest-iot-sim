"""Tests for wireless channel model."""

import pytest
import numpy as np
from app.simulation.channel import ChannelModel


def test_channel_creation(channel_model):
    """Test channel model creation."""
    assert channel_model.tx_power == 0.0
    assert channel_model.rx_threshold == -90.0
    assert channel_model.path_loss_exponent == 3.0
    assert channel_model.shadowing_std == 6.0


def test_free_space_loss(channel_model):
    """Test free space path loss calculation."""
    # Path loss should increase with distance
    d1 = 10.0
    d2 = 20.0

    pl1 = channel_model.free_space_loss(d1)
    pl2 = channel_model.free_space_loss(d2)

    assert pl1 > 0
    assert pl2 > pl1  # Loss increases with distance

    # Zero distance should return zero
    assert channel_model.free_space_loss(0.0) == 0.0


def test_log_distance_loss(channel_model):
    """Test log-distance path loss."""
    d = 50.0

    # Without shadowing (deterministic)
    pl_no_shadow = channel_model.log_distance_loss(d, add_shadowing=False)
    assert pl_no_shadow > 0

    # Expected: PL(d0) + 10*n*log10(d/d0)
    expected = channel_model.pl_d0 + 10 * channel_model.path_loss_exponent * np.log10(
        d / channel_model.d0
    )
    assert pl_no_shadow == pytest.approx(expected)

    # With shadowing (stochastic, just check it's different)
    pl_with_shadow = channel_model.log_distance_loss(d, add_shadowing=True)
    # Can't do exact comparison due to randomness, but should be close
    assert abs(pl_with_shadow - pl_no_shadow) < 20  # Within reasonable range


def test_received_power(channel_model):
    """Test received power calculation."""
    d = 50.0

    # P_rx = P_tx - PL(d)
    rx_power = channel_model.received_power(d, use_shadowing=False)

    pl = channel_model.log_distance_loss(d, add_shadowing=False)
    expected = channel_model.tx_power - pl

    assert rx_power == pytest.approx(expected)
    assert rx_power < channel_model.tx_power  # Always less than transmitted


def test_packet_loss_probability(channel_model):
    """Test packet loss probability."""
    # Close distance should have low loss probability
    p_loss_close = channel_model.packet_loss_probability(10.0)
    assert 0.0 <= p_loss_close <= 1.0

    # Far distance should have high loss probability
    p_loss_far = channel_model.packet_loss_probability(200.0)
    assert 0.0 <= p_loss_far <= 1.0

    # Loss should increase with distance
    assert p_loss_far >= p_loss_close


def test_can_communicate(channel_model):
    """Test communication possibility check."""
    # Should be able to communicate at short distance
    assert channel_model.can_communicate(10.0) == True

    # May not be able to communicate at very long distance
    # (depends on parameters, but should be deterministic)
    result_far = channel_model.can_communicate(300.0)
    assert isinstance(result_far, (bool, np.bool_))


def test_max_communication_range(channel_model):
    """Test maximum communication range calculation."""
    max_range = channel_model.max_communication_range()

    assert max_range > 0
    assert max_range < 1000  # Reasonable upper bound

    # Should be able to communicate just within max range
    assert channel_model.can_communicate(max_range * 0.9) == True

    # Should not be able to communicate far beyond max range
    assert channel_model.can_communicate(max_range * 2.0) == False


def test_reproducibility_with_seed():
    """Test that channel with same seed produces same results."""
    channel1 = ChannelModel(seed=42)
    channel2 = ChannelModel(seed=42)

    d = 50.0

    # Shadowing with same seed should give same results
    pl1 = channel1.log_distance_loss(d, add_shadowing=True)
    pl2 = channel2.log_distance_loss(d, add_shadowing=True)

    assert pl1 == pytest.approx(pl2)
