"""Wireless channel model for WSN simulation.

This module implements path loss models and packet loss probability
for simulating wireless channel effects in forest environments.
"""

import numpy as np
from typing import Optional


class ChannelModel:
    """Wireless channel with path loss and shadowing.

    Implements two path loss models:
    1. Free space path loss (for short distances)
    2. Log-distance path loss with shadowing (for forest environments)

    Attributes:
        tx_power: Transmit power in dBm
        rx_threshold: Receiver sensitivity in dBm
        path_loss_exponent: Path loss exponent (n)
        shadowing_std: Shadowing standard deviation (σ) in dB
        d0: Reference distance in meters
        pl_d0: Path loss at reference distance in dB
        rng: Random number generator for reproducibility
    """

    def __init__(
        self,
        tx_power: float = 0.0,          # 0 dBm (1 mW)
        rx_threshold: float = -90.0,    # -90 dBm
        path_loss_exponent: float = 3.0,  # n=3.0 for forest
        shadowing_std: float = 6.0,     # σ=6 dB
        d0: float = 1.0,                # 1 meter reference
        pl_d0: float = 40.0,            # Path loss at d0
        seed: Optional[int] = None,
    ):
        """Initialize channel model.

        Args:
            tx_power: Transmit power in dBm
            rx_threshold: Minimum receivable power in dBm
            path_loss_exponent: Path loss exponent (typical 2-4, forest ~3)
            shadowing_std: Standard deviation of shadowing in dB
            d0: Reference distance in meters
            pl_d0: Path loss at reference distance in dB
            seed: Random seed for reproducibility
        """
        self.tx_power = tx_power
        self.rx_threshold = rx_threshold
        self.path_loss_exponent = path_loss_exponent
        self.shadowing_std = shadowing_std
        self.d0 = d0
        self.pl_d0 = pl_d0
        self.rng = np.random.default_rng(seed)

    def free_space_loss(self, d: float, frequency: float = 2.4e9) -> float:
        """Calculate free space path loss.

        FSPL(dB) = 20*log10(d) + 20*log10(f) + 20*log10(4π/c)

        Args:
            d: Distance in meters
            frequency: Frequency in Hz (default 2.4 GHz)

        Returns:
            Path loss in dB
        """
        if d <= 0:
            return 0.0

        c = 3e8  # Speed of light
        wavelength = c / frequency

        # Free space path loss formula
        fspl = 20 * np.log10(d) + 20 * np.log10(frequency) - 147.55

        return fspl

    def log_distance_loss(self, d: float, add_shadowing: bool = True) -> float:
        """Calculate log-distance path loss with optional shadowing.

        PL(d) = PL(d0) + 10*n*log10(d/d0) + X_σ

        where X_σ ~ N(0, σ²) is log-normal shadowing

        Args:
            d: Distance in meters
            add_shadowing: Whether to add shadowing component

        Returns:
            Path loss in dB
        """
        if d <= 0:
            return 0.0

        # Use d0 if distance is less than reference
        if d < self.d0:
            d = self.d0

        # Log-distance path loss
        pl = self.pl_d0 + 10 * self.path_loss_exponent * np.log10(d / self.d0)

        # Add shadowing if requested
        if add_shadowing and self.shadowing_std > 0:
            shadowing = self.rng.normal(0, self.shadowing_std)
            pl += shadowing

        return pl

    def received_power(self, d: float, use_shadowing: bool = True) -> float:
        """Calculate received power at distance d.

        P_rx = P_tx - PL(d)

        Args:
            d: Distance in meters
            use_shadowing: Whether to include shadowing effects

        Returns:
            Received power in dBm
        """
        path_loss = self.log_distance_loss(d, add_shadowing=use_shadowing)
        rx_power = self.tx_power - path_loss

        return rx_power

    def packet_loss_probability(self, d: float) -> float:
        """Calculate packet loss probability based on received power.

        Uses a sigmoid function around the receiver threshold:
        - If rx_power >> threshold: low loss probability
        - If rx_power << threshold: high loss probability

        Args:
            d: Distance in meters

        Returns:
            Packet loss probability in range [0, 1]
        """
        rx_power = self.received_power(d, use_shadowing=True)

        # Margin from threshold (positive = good signal)
        margin = rx_power - self.rx_threshold

        # Sigmoid function: p_loss = 1 / (1 + exp(k * margin))
        # k controls steepness; higher k = sharper transition
        k = 0.5
        p_loss = 1.0 / (1.0 + np.exp(k * margin))

        return np.clip(p_loss, 0.0, 1.0)

    def is_packet_received(self, d: float) -> bool:
        """Determine if packet is successfully received.

        Args:
            d: Distance in meters

        Returns:
            True if packet received, False if dropped
        """
        p_loss = self.packet_loss_probability(d)
        return self.rng.random() > p_loss

    def can_communicate(self, d: float) -> bool:
        """Check if two nodes can communicate at distance d.

        Based on deterministic threshold (without random shadowing).

        Args:
            d: Distance in meters

        Returns:
            True if communication possible, False otherwise
        """
        rx_power = self.received_power(d, use_shadowing=False)
        return rx_power >= self.rx_threshold

    def max_communication_range(self) -> float:
        """Calculate maximum communication range.

        Based on deterministic path loss model.

        Returns:
            Maximum range in meters
        """
        # P_rx = P_tx - PL(d) >= P_rx_threshold
        # PL(d) = PL(d0) + 10*n*log10(d/d0) <= P_tx - P_rx_threshold
        max_pl = self.tx_power - self.rx_threshold

        # Solve for d: d = d0 * 10^((max_pl - PL(d0)) / (10*n))
        exponent = (max_pl - self.pl_d0) / (10 * self.path_loss_exponent)
        max_range = self.d0 * (10 ** exponent)

        return max_range

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"ChannelModel(Ptx={self.tx_power}dBm, "
            f"Pth={self.rx_threshold}dBm, n={self.path_loss_exponent}, "
            f"σ={self.shadowing_std}dB, max_range={self.max_communication_range():.1f}m)"
        )
