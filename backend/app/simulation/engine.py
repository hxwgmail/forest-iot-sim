"""Discrete-event simulation engine for WSN.

This module provides the core simulation engine that orchestrates
the execution of WSN protocols across multiple rounds.
"""

import math
from typing import List, Optional, Dict, Any

import numpy as np

from app.models.schemas import (
    SimulationConfig,
    SimulationResult,
    SensorNode as SensorNodeData,
    Position,
    NodeType,
    NodeState,
    Packet,
)
from app.simulation.node import SensorNode
from app.simulation.energy import EnergyModel
from app.simulation.channel import ChannelModel
from app.simulation.data_gen import DataGenerator
from app.simulation.mac.csma_ca import CSMACAProtocol
from app.simulation.mac.tdma import TDMAProtocol
from app.simulation.routing.leach import LEACHProtocol
from app.simulation.routing.pegasis import PEGASISProtocol
from app.simulation.routing.min_energy import MinEnergyRoutingProtocol
from app.aggregation.simple_agg import SimpleAggregation


class SimulationEngine:
    """Discrete-event simulation engine for WSN.

    Orchestrates the simulation of WSN protocols including MAC layer,
    routing, and data aggregation across multiple rounds.

    Attributes:
        config: Simulation configuration
        nodes: List of sensor nodes
        sink: Sink node
        energy_model: Energy consumption model
        channel_model: Wireless channel model
        data_generator: Sensor data generator
        mac: MAC layer protocol
        routing: Routing protocol
        aggregation: Data aggregation strategy
        current_round: Current simulation round
    """

    def __init__(
        self,
        config: SimulationConfig,
        seed: Optional[int] = None,
    ):
        """Initialize simulation engine.

        Args:
            config: Simulation configuration
            seed: Random seed for reproducibility
        """
        self.config = config
        self.seed = seed if seed is not None else 42
        self.rng = np.random.default_rng(self.seed)

        # Initialize models
        self.energy_model = EnergyModel()
        self.channel_model = ChannelModel(seed=self.seed)
        self.data_generator = DataGenerator(seed=self.seed)

        # Initialize MAC protocol based on config
        if config.mac_protocol == "csma_ca":
            self.mac = CSMACAProtocol(seed=self.seed)
        elif config.mac_protocol == "tdma":
            self.mac = TDMAProtocol(seed=self.seed)
        else:
            raise ValueError(f"Unknown MAC protocol: {config.mac_protocol}")

        # Initialize routing protocol based on config
        if config.routing_protocol == "leach":
            self.routing = LEACHProtocol(p=0.05, seed=self.seed)
        elif config.routing_protocol == "pegasis":
            self.routing = PEGASISProtocol(seed=self.seed)
        elif config.routing_protocol == "min_energy":
            self.routing = MinEnergyRoutingProtocol(seed=self.seed)
        else:
            raise ValueError(f"Unknown routing protocol: {config.routing_protocol}")

        # Initialize aggregation strategy
        self.aggregation = SimpleAggregation()

        # Initialize nodes
        self.nodes: List[SensorNode] = []
        self.sink: Optional[SensorNode] = None

        # Results tracking
        self.alive_per_round: List[int] = []
        self.energy_per_round: List[float] = []
        self.total_packets_delivered: int = 0
        self.total_packets_dropped: int = 0
        self.delays: List[float] = []
        self.current_round: int = 0
        self.fnd_round: int = 0  # First Node Dead round (0 = not happened)
        self.lnd_round: int = 0  # Last Node Dead round

        # Packet ID counter
        self._packet_id_counter: int = 0

        # Initialize network
        self._initialize_network()

    def _initialize_network(self) -> None:
        """Initialize sensor nodes and sink.

        Creates nodes with random positions in the simulation area.
        """
        # Create sensor nodes (IDs 0 to num_sensors-1)
        for i in range(self.config.num_sensors):
            x = self.rng.uniform(0, self.config.area_width)
            y = self.rng.uniform(0, self.config.area_height)

            node_data = SensorNodeData(
                node_id=i,
                node_type=NodeType.SENSOR,
                position=Position(x, y, 0.0),
                energy=self.config.initial_energy,
                initial_energy=self.config.initial_energy,
                state=NodeState.ACTIVE,
            )
            self.nodes.append(SensorNode(node_data))

        # Create sink node (ID = num_sensors)
        sink_data = SensorNodeData(
            node_id=self.config.num_sensors,
            node_type=NodeType.SINK,
            position=self.config.sink_position,
            energy=float('inf'),
            initial_energy=float('inf'),
            state=NodeState.ACTIVE,
        )
        self.sink = SensorNode(sink_data)

    def _calculate_distance(self, node1: SensorNode, node2: SensorNode) -> float:
        """Calculate Euclidean distance between two nodes.

        Args:
            node1: First node
            node2: Second node

        Returns:
            Distance in meters
        """
        pos1 = node1.position
        pos2 = node2.position

        dx = pos1.x - pos2.x
        dy = pos1.y - pos2.y
        dz = pos1.z - pos2.z

        return math.sqrt(dx * dx + dy * dy + dz * dz)

    def _get_node_by_id(self, node_id: int) -> Optional[SensorNode]:
        """Get node by ID.

        Args:
            node_id: Node identifier

        Returns:
            SensorNode or None if not found
        """
        if node_id == self.sink.node_id:
            return self.sink
        for node in self.nodes:
            if node.node_id == node_id:
                return node
        return None

    def run_round(self) -> Dict[str, Any]:
        """Execute one simulation round.

        Dispatches to appropriate transmission method based on routing protocol:
        - LEACH: cluster-based transmission (_run_round_cluster)
        - PEGASIS/MinEnergy: chain/hop-based transmission (_run_round_chain)

        Returns:
            Dictionary with round statistics
        """
        self.current_round += 1

        # Reset MAC for new round
        self.mac.reset_round()

        # Get alive nodes
        alive_nodes = [n for n in self.nodes if n.is_alive()]

        if not alive_nodes:
            # All nodes dead
            self.alive_per_round.append(0)
            self.energy_per_round.append(0.0)
            return {
                "round": self.current_round,
                "alive": 0,
                "energy": 0.0,
                "delivered": 0,
                "dropped": 0,
            }

        # Phase 1: Routing setup
        self.routing.setup_phase(alive_nodes, self.sink)

        # TDMA: assign time slots after routing setup
        if isinstance(self.mac, TDMAProtocol):
            self.mac.assign_slots([n.node_id for n in alive_nodes])

        # Dispatch to appropriate transmission method
        if isinstance(self.routing, LEACHProtocol):
            round_delivered, round_dropped = self._run_round_cluster(alive_nodes)
        else:
            # PEGASIS, MinEnergy, or other chain-based protocols
            round_delivered, round_dropped = self._run_round_chain(alive_nodes)

        # Phase 6: Energy check and state update
        for node in self.nodes:
            _ = node.is_alive()

        # Record metrics
        alive_count = sum(1 for n in self.nodes if n.is_alive())
        total_energy = sum(n.energy for n in self.nodes if n.is_alive())

        self.alive_per_round.append(alive_count)
        self.energy_per_round.append(total_energy)
        self.total_packets_delivered += round_delivered
        self.total_packets_dropped += round_dropped

        # FND/LND detection
        if self.fnd_round == 0 and alive_count < self.config.num_sensors:
            self.fnd_round = self.current_round

        if alive_count == 0 and self.lnd_round == 0:
            self.lnd_round = self.current_round

        return {
            "round": self.current_round,
            "alive": alive_count,
            "energy": total_energy,
            "delivered": round_delivered,
            "dropped": round_dropped,
        }

    def _run_round_cluster(
        self,
        alive_nodes: List[SensorNode],
    ) -> tuple:
        """Execute cluster-based transmission (LEACH).

        Phases:
        2. Data generation at member nodes
        3. Member -> CH transmission
        4. Data aggregation at CHs
        5. CH -> Sink transmission

        Args:
            alive_nodes: List of alive sensor nodes

        Returns:
            Tuple of (packets_delivered, packets_dropped)
        """
        round_delivered = 0
        round_dropped = 0

        # Separate nodes into CHs and non-CHs
        cluster_heads = [n for n in alive_nodes if n.is_cluster_head]
        member_nodes = [n for n in alive_nodes if not n.is_cluster_head]

        # Phase 2: Data generation - each member generates a packet
        member_packets: Dict[int, Packet] = {}

        for node in member_nodes:
            time_factor = (self.current_round % 24) / 24.0
            sensor_data = self.data_generator.generate_data(
                node.node_id,
                float(self.current_round),
                time_factor,
            )

            self._packet_id_counter += 1
            packet = Packet(
                packet_id=self._packet_id_counter,
                source_id=node.node_id,
                dest_id=self.sink.node_id,
                data=sensor_data,
                size=self.config.packet_size,
                timestamp=float(self.current_round),
                hops=0,
                dropped=False,
            )
            member_packets[node.node_id] = packet

        # Phase 3: Member -> CH transmission
        ch_received_packets: Dict[int, List[Packet]] = {
            ch.node_id: [] for ch in cluster_heads
        }

        for node in member_nodes:
            packet = member_packets.get(node.node_id)
            if packet is None:
                continue

            next_hop_id = self.routing.get_next_hop(node)
            if next_hop_id is None:
                packet.dropped = True
                round_dropped += 1
                continue

            next_hop_node = self._get_node_by_id(next_hop_id)
            if next_hop_node is None or not next_hop_node.is_alive():
                packet.dropped = True
                round_dropped += 1
                continue

            distance = self._calculate_distance(node, next_hop_node)

            success = self.mac.try_transmit_with_distance(
                node, packet, self.channel_model, distance
            )

            if success:
                tx_energy = self.energy_model.tx_energy(packet.size, distance)
                node.consume_energy(tx_energy)

                rx_energy = self.energy_model.rx_energy(packet.size)
                next_hop_node.consume_energy(rx_energy)

                packet.hops += 1
                ch_received_packets[next_hop_id].append(packet)

                delay = packet.hops * self.mac.slot_time
                self.delays.append(delay)
            else:
                packet.dropped = True
                round_dropped += 1

        # Phase 4: Data aggregation at CHs
        ch_aggregated_packets: Dict[int, Packet] = {}

        for ch in cluster_heads:
            packets = ch_received_packets.get(ch.node_id, [])

            time_factor = (self.current_round % 24) / 24.0
            ch_data = self.data_generator.generate_data(
                ch.node_id,
                float(self.current_round),
                time_factor,
            )

            self._packet_id_counter += 1
            ch_packet = Packet(
                packet_id=self._packet_id_counter,
                source_id=ch.node_id,
                dest_id=self.sink.node_id,
                data=ch_data,
                size=self.config.packet_size,
                timestamp=float(self.current_round),
                hops=0,
                dropped=False,
            )

            all_packets = packets + [ch_packet]

            if all_packets:
                aggregated = self.aggregation.aggregate(all_packets)

                agg_energy = self.energy_model.aggregation_energy(
                    self.config.packet_size,
                    len(all_packets),
                )
                ch.consume_energy(agg_energy)

                ch_aggregated_packets[ch.node_id] = aggregated

        # Phase 5: CH -> Sink transmission
        for ch in cluster_heads:
            if ch.node_id not in ch_aggregated_packets:
                continue

            agg_packet = ch_aggregated_packets[ch.node_id]
            distance = self._calculate_distance(ch, self.sink)

            success = self.mac.try_transmit_with_distance(
                ch, agg_packet, self.channel_model, distance
            )

            packet_count = agg_packet.data.get('packet_count', 1)

            if success:
                tx_energy = self.energy_model.tx_energy(agg_packet.size, distance)
                ch.consume_energy(tx_energy)

                round_delivered += packet_count

                delay = agg_packet.hops * self.mac.slot_time
                self.delays.append(delay)
            else:
                agg_packet.dropped = True
                round_dropped += packet_count

        return round_delivered, round_dropped

    def _run_round_chain(
        self,
        alive_nodes: List[SensorNode],
    ) -> tuple:
        """Execute chain/hop-based transmission (PEGASIS, MinEnergy).

        Each node generates data and forwards it hop-by-hop toward sink.
        Aggregation occurs at each intermediate node.

        Args:
            alive_nodes: List of alive sensor nodes

        Returns:
            Tuple of (packets_delivered, packets_dropped)
        """
        round_delivered = 0
        round_dropped = 0

        MAX_HOPS = 20  # Prevent infinite loops

        # Phase 2: Each node generates a packet
        for node in alive_nodes:
            time_factor = (self.current_round % 24) / 24.0
            sensor_data = self.data_generator.generate_data(
                node.node_id,
                float(self.current_round),
                time_factor,
            )

            self._packet_id_counter += 1
            packet = Packet(
                packet_id=self._packet_id_counter,
                source_id=node.node_id,
                dest_id=self.sink.node_id,
                data=sensor_data,
                size=self.config.packet_size,
                timestamp=float(self.current_round),
                hops=0,
                dropped=False,
            )

            # Forward packet hop-by-hop until it reaches sink
            current_node = node
            current_packet = packet

            while current_packet.hops < MAX_HOPS:
                next_hop_id = self.routing.get_next_hop(current_node)

                if next_hop_id is None:
                    # No route - drop packet
                    current_packet.dropped = True
                    round_dropped += 1
                    break

                next_hop_node = self._get_node_by_id(next_hop_id)
                if next_hop_node is None:
                    current_packet.dropped = True
                    round_dropped += 1
                    break

                # Check if reached sink
                if next_hop_id == self.sink.node_id:
                    distance = self._calculate_distance(current_node, self.sink)

                    success = self.mac.try_transmit_with_distance(
                        current_node, current_packet, self.channel_model, distance
                    )

                    if success:
                        tx_energy = self.energy_model.tx_energy(
                            current_packet.size, distance
                        )
                        current_node.consume_energy(tx_energy)

                        current_packet.hops += 1
                        round_delivered += 1

                        delay = current_packet.hops * self.mac.slot_time
                        self.delays.append(delay)
                    else:
                        current_packet.dropped = True
                        round_dropped += 1

                    break

                # Intermediate hop
                if not next_hop_node.is_alive():
                    current_packet.dropped = True
                    round_dropped += 1
                    break

                distance = self._calculate_distance(current_node, next_hop_node)

                success = self.mac.try_transmit_with_distance(
                    current_node, current_packet, self.channel_model, distance
                )

                if success:
                    # Energy consumption
                    tx_energy = self.energy_model.tx_energy(
                        current_packet.size, distance
                    )
                    current_node.consume_energy(tx_energy)

                    rx_energy = self.energy_model.rx_energy(current_packet.size)
                    next_hop_node.consume_energy(rx_energy)

                    current_packet.hops += 1

                    # Move to next node
                    current_node = next_hop_node
                else:
                    current_packet.dropped = True
                    round_dropped += 1
                    break

            # Check for loop (max hops exceeded)
            if current_packet.hops >= MAX_HOPS and not current_packet.dropped:
                current_packet.dropped = True
                round_dropped += 1

        return round_delivered, round_dropped

    def run_all(self) -> SimulationResult:
        """Execute complete simulation.

        Runs simulation for max_rounds or until all nodes dead.

        Returns:
            Complete simulation results
        """
        while self.current_round < self.config.max_rounds:
            # Run one round
            round_result = self.run_round()

            # Check termination: all sensors dead
            if round_result["alive"] == 0:
                break

        # Set LND if not already set
        if self.lnd_round == 0:
            self.lnd_round = self.current_round

        return self.get_result()

    def get_result(self) -> SimulationResult:
        """Get current simulation results.

        Returns:
            Simulation results up to current round
        """
        if self.current_round == 0:
            # Run simulation if not yet run
            return self.run_all()

        # Calculate average delay
        avg_delay = float(np.mean(self.delays)) if self.delays else 0.0

        # Calculate throughput (bits/second)
        # Assuming round_time = 1.0 second
        round_time = 1.0
        if self.current_round > 0:
            total_bits = self.total_packets_delivered * self.config.packet_size
            throughput = total_bits / (self.current_round * round_time)
        else:
            throughput = 0.0

        return SimulationResult(
            rounds_completed=self.current_round,
            alive_nodes_per_round=self.alive_per_round.copy(),
            energy_per_round=self.energy_per_round.copy(),
            packets_delivered=self.total_packets_delivered,
            packets_dropped=self.total_packets_dropped,
            avg_delay=avg_delay,
            fnd_round=self.fnd_round if self.fnd_round > 0 else -1,
            lnd_round=self.lnd_round if self.lnd_round > 0 else -1,
            throughput=throughput,
        )

    def get_alive_nodes_count(self) -> int:
        """Get count of alive nodes.

        Returns:
            Number of alive nodes
        """
        return sum(1 for node in self.nodes if node.is_alive())

    def get_total_energy(self) -> float:
        """Get total remaining energy in network.

        Returns:
            Sum of all nodes' remaining energy
        """
        return sum(node.energy for node in self.nodes if node.is_alive())

    def __repr__(self) -> str:
        """String representation."""
        alive = self.get_alive_nodes_count()
        return (
            f"SimulationEngine(nodes={len(self.nodes)}, "
            f"alive={alive}, round={self.current_round})"
        )
