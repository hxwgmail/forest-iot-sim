"""Multi-source sensor data generator.

This module generates realistic sensor data for forest IoT monitoring,
including temperature, humidity, soil pH, and other environmental parameters.
"""

import numpy as np
from typing import Dict, Any, Optional
from datetime import datetime


class DataGenerator:
    """Generator for multi-source sensor data.

    Generates realistic environmental sensor readings with configurable
    noise levels and temporal variations.

    Attributes:
        temp_range: Temperature range (min, max) in Celsius
        humidity_range: Humidity range (min, max) in percentage
        ph_range: Soil pH range (min, max)
        noise_std: Standard deviation for Gaussian noise
        rng: Random number generator for reproducibility
    """

    def __init__(
        self,
        temp_range: tuple = (15.0, 35.0),
        humidity_range: tuple = (40.0, 90.0),
        ph_range: tuple = (4.5, 7.5),
        noise_std: float = 1.0,
        seed: Optional[int] = None,
    ):
        """Initialize data generator.

        Args:
            temp_range: (min, max) temperature in Celsius
            humidity_range: (min, max) humidity in percentage
            ph_range: (min, max) soil pH
            noise_std: Standard deviation for noise
            seed: Random seed for reproducibility
        """
        self.temp_range = temp_range
        self.humidity_range = humidity_range
        self.ph_range = ph_range
        self.noise_std = noise_std
        self.rng = np.random.default_rng(seed)

    def generate_temperature(self, time_factor: float = 0.0) -> float:
        """Generate temperature reading.

        Includes daily variation and random noise.

        Args:
            time_factor: Time factor for temporal variation (0-1)

        Returns:
            Temperature in Celsius
        """
        min_temp, max_temp = self.temp_range
        mean_temp = (min_temp + max_temp) / 2
        amplitude = (max_temp - min_temp) / 4

        # Sinusoidal daily variation
        daily_variation = amplitude * np.sin(2 * np.pi * time_factor)

        # Add Gaussian noise
        noise = self.rng.normal(0, self.noise_std)

        temp = mean_temp + daily_variation + noise

        # Clip to valid range
        return np.clip(temp, min_temp, max_temp)

    def generate_humidity(self, temperature: float) -> float:
        """Generate humidity reading.

        Humidity is inversely correlated with temperature.

        Args:
            temperature: Current temperature in Celsius

        Returns:
            Relative humidity in percentage
        """
        min_hum, max_hum = self.humidity_range

        # Inverse correlation with temperature
        temp_normalized = (temperature - self.temp_range[0]) / (
            self.temp_range[1] - self.temp_range[0]
        )
        base_humidity = max_hum - temp_normalized * (max_hum - min_hum)

        # Add noise
        noise = self.rng.normal(0, self.noise_std * 2)
        humidity = base_humidity + noise

        # Clip to valid range
        return np.clip(humidity, min_hum, max_hum)

    def generate_soil_ph(self) -> float:
        """Generate soil pH reading.

        pH is relatively stable with small variations.

        Returns:
            Soil pH value
        """
        min_ph, max_ph = self.ph_range
        mean_ph = (min_ph + max_ph) / 2

        # Small random variation
        noise = self.rng.normal(0, 0.2)
        ph = mean_ph + noise

        # Clip to valid range
        return np.clip(ph, min_ph, max_ph)

    def generate_light_intensity(self, time_factor: float = 0.0) -> float:
        """Generate light intensity reading.

        Varies with time of day.

        Args:
            time_factor: Time factor for temporal variation (0-1)

        Returns:
            Light intensity in lux (0-10000)
        """
        # Maximum at midday (time_factor ~ 0.5)
        max_intensity = 8000
        intensity = max_intensity * np.sin(np.pi * time_factor)

        # Add noise
        noise = self.rng.normal(0, 500)
        intensity = max(0, intensity + noise)

        return min(intensity, 10000)

    def generate_soil_moisture(self, humidity: float) -> float:
        """Generate soil moisture reading.

        Correlated with air humidity.

        Args:
            humidity: Current humidity in percentage

        Returns:
            Soil moisture in percentage
        """
        # Base on humidity with scaling
        base_moisture = humidity * 0.6  # Soil drier than air typically

        # Add noise
        noise = self.rng.normal(0, 5)
        moisture = base_moisture + noise

        return np.clip(moisture, 10, 100)

    def generate_data(
        self, node_id: int, timestamp: float, time_factor: float = 0.0
    ) -> Dict[str, Any]:
        """Generate complete sensor data reading.

        Args:
            node_id: ID of the sensor node
            timestamp: Simulation timestamp
            time_factor: Time factor for temporal variation (0-1)

        Returns:
            Dictionary with all sensor readings
        """
        # Generate correlated readings
        temperature = self.generate_temperature(time_factor)
        humidity = self.generate_humidity(temperature)
        soil_ph = self.generate_soil_ph()
        light = self.generate_light_intensity(time_factor)
        soil_moisture = self.generate_soil_moisture(humidity)

        return {
            "node_id": node_id,
            "timestamp": timestamp,
            "temperature": round(temperature, 2),
            "humidity": round(humidity, 2),
            "soil_ph": round(soil_ph, 2),
            "light_intensity": round(light, 2),
            "soil_moisture": round(soil_moisture, 2),
        }

    def generate_uav_data(
        self, node_id: int, timestamp: float, altitude: float
    ) -> Dict[str, Any]:
        """Generate UAV sensor data.

        Args:
            node_id: UAV node ID
            timestamp: Simulation timestamp
            altitude: UAV altitude in meters

        Returns:
            Dictionary with UAV sensor readings
        """
        # Temperature decreases with altitude (~0.65°C per 100m)
        base_temp = self.generate_temperature()
        temp = base_temp - (altitude / 100) * 0.65

        # Different sensor suite for UAV
        return {
            "node_id": node_id,
            "timestamp": timestamp,
            "temperature": round(temp, 2),
            "altitude": round(altitude, 2),
            "wind_speed": round(self.rng.uniform(0, 15), 2),  # m/s
            "air_quality_index": int(self.rng.uniform(50, 150)),
        }

    def generate_ugv_data(
        self, node_id: int, timestamp: float, position: tuple
    ) -> Dict[str, Any]:
        """Generate UGV sensor data.

        Args:
            node_id: UGV node ID
            timestamp: Simulation timestamp
            position: (x, y) position

        Returns:
            Dictionary with UGV sensor readings
        """
        return {
            "node_id": node_id,
            "timestamp": timestamp,
            "position": position,
            "soil_temperature": round(self.generate_temperature() - 3, 2),
            "soil_ph": round(self.generate_soil_ph(), 2),
            "obstacle_detected": bool(self.rng.random() < 0.1),
        }

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"DataGenerator(temp={self.temp_range}, "
            f"humidity={self.humidity_range}, "
            f"pH={self.ph_range})"
        )
