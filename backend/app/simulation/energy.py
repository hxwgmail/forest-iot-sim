"""Energy model for WSN nodes.

This module implements the first-order radio energy model for calculating
energy consumption in transmission, reception, idle, and sleep states.

References:
    Heinzelman et al., "Energy-Efficient Communication Protocol for
    Wireless Microsensor Networks" (LEACH paper)
"""

import numpy as np
from typing import Tuple


class EnergyModel:
    """First-order radio energy model.

    Energy consumption parameters based on classic WSN literature:
    - E_elec: Energy dissipated in transmitter/receiver electronics
    - E_amp: Transmit amplifier energy
    - E_DA: Data aggregation energy

    Attributes:
        e_elec: Electronics energy (J/bit)
        e_amp: Amplification energy (J/bit/m²)
        e_da: Data aggregation energy (J/bit/signal)
        e_idle: Idle state energy (J/s)
        e_sleep: Sleep state energy (J/s)
    """

    def __init__(
        self,
        e_elec: float = 50e-9,      # 50 nJ/bit
        e_amp: float = 100e-12,      # 100 pJ/bit/m²
        e_da: float = 5e-9,          # 5 nJ/bit/signal
        e_idle: float = 1e-6,        # 1 μJ/s
        e_sleep: float = 1e-9,       # 1 nJ/s
    ):
        """Initialize energy model.

        Args:
            e_elec: Electronics energy in J/bit
            e_amp: Amplification energy in J/bit/m²
            e_da: Data aggregation energy in J/bit/signal
            e_idle: Idle state power in J/s
            e_sleep: Sleep state power in J/s
        """
        self.e_elec = e_elec
        self.e_amp = e_amp
        self.e_da = e_da
        self.e_idle = e_idle
        self.e_sleep = e_sleep

    def tx_energy(self, k: int, d: float) -> float:
        """Calculate energy to transmit k bits over distance d.

        E_tx = E_elec * k + E_amp * k * d²

        Args:
            k: Number of bits to transmit
            d: Distance to receiver in meters

        Returns:
            Energy consumed in Joules
        """
        if k <= 0 or d < 0:
            return 0.0

        e_electronics = self.e_elec * k
        e_amplification = self.e_amp * k * (d ** 2)

        return e_electronics + e_amplification

    def rx_energy(self, k: int) -> float:
        """Calculate energy to receive k bits.

        E_rx = E_elec * k

        Args:
            k: Number of bits to receive

        Returns:
            Energy consumed in Joules
        """
        if k <= 0:
            return 0.0

        return self.e_elec * k

    def aggregation_energy(self, k: int, num_signals: int) -> float:
        """Calculate energy for data aggregation.

        E_DA = E_DA * k * num_signals

        Args:
            k: Number of bits per signal
            num_signals: Number of signals to aggregate

        Returns:
            Energy consumed in Joules
        """
        if k <= 0 or num_signals <= 0:
            return 0.0

        return self.e_da * k * num_signals

    def idle_energy(self, duration: float) -> float:
        """Calculate energy consumed in idle state.

        Args:
            duration: Idle duration in seconds

        Returns:
            Energy consumed in Joules
        """
        if duration <= 0:
            return 0.0

        return self.e_idle * duration

    def sleep_energy(self, duration: float) -> float:
        """Calculate energy consumed in sleep state.

        Args:
            duration: Sleep duration in seconds

        Returns:
            Energy consumed in Joules
        """
        if duration <= 0:
            return 0.0

        return self.e_sleep * duration

    def total_transmission_energy(
        self, k: int, d: float, num_aggregated: int = 0
    ) -> Tuple[float, float]:
        """Calculate total energy for transmitting data.

        Includes both transmission and optional aggregation.

        Args:
            k: Number of bits
            d: Transmission distance in meters
            num_aggregated: Number of signals aggregated (0 for no aggregation)

        Returns:
            Tuple of (transmission_energy, aggregation_energy)
        """
        tx_e = self.tx_energy(k, d)
        agg_e = self.aggregation_energy(k, num_aggregated) if num_aggregated > 0 else 0.0

        return tx_e, agg_e

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"EnergyModel(E_elec={self.e_elec*1e9:.1f}nJ/bit, "
            f"E_amp={self.e_amp*1e12:.1f}pJ/bit/m², "
            f"E_DA={self.e_da*1e9:.1f}nJ/bit/signal)"
        )
