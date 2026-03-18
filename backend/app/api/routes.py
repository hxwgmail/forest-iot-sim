"""API routes for simulation management.

This module provides REST API endpoints for creating and managing
simulation tasks.
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import uuid

from app.models.schemas import (
    HealthResponse,
    SimulationConfigModel,
    SimulationResultModel,
    CompareRequest,
    CompareResultItem,
    CompareResponse,
)
from app.simulation.engine import SimulationEngine
from app.models.schemas import SimulationConfig, Position
from typing import List

router = APIRouter()

# In-memory task storage
# task_id -> {"config": ..., "status": ..., "result": ...}
tasks: Dict[str, Dict[str, Any]] = {}


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint.

    Returns:
        Health status response
    """
    return HealthResponse(status="ok")


@router.post("/simulation/create")
async def create_simulation(config: SimulationConfigModel) -> Dict[str, str]:
    """Create a new simulation task.

    Args:
        config: Simulation configuration

    Returns:
        Dictionary with task_id and status
    """
    # Generate unique task ID
    task_id = str(uuid.uuid4())

    # Convert Pydantic model to dataclass
    sim_config = SimulationConfig(
        area_width=config.area_width,
        area_height=config.area_height,
        num_sensors=config.num_sensors,
        num_uav=config.num_uav,
        num_ugv=config.num_ugv,
        sink_position=Position(
            x=config.sink_position.x,
            y=config.sink_position.y,
            z=config.sink_position.z,
        ),
        initial_energy=config.initial_energy,
        mac_protocol=config.mac_protocol,
        routing_protocol=config.routing_protocol,
        max_rounds=config.max_rounds,
        packet_size=config.packet_size,
    )

    # Store task
    tasks[task_id] = {
        "config": sim_config,
        "status": "pending",
        "result": None,
    }

    return {"task_id": task_id, "status": "pending"}


@router.post("/simulation/{task_id}/start")
async def start_simulation(task_id: str) -> Dict[str, str]:
    """Start a simulation task.

    Args:
        task_id: Task identifier

    Returns:
        Dictionary with task_id and status

    Raises:
        HTTPException: If task not found
    """
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    task = tasks[task_id]

    # Update status
    task["status"] = "running"

    # Create and run simulation engine
    config = task["config"]
    engine = SimulationEngine(config, seed=42)

    # Run complete simulation
    result = engine.run_all()

    # Update task status and result
    task["status"] = "completed"
    task["result"] = result

    return {"task_id": task_id, "status": "completed"}


@router.get("/simulation/{task_id}/status")
async def get_simulation_status(task_id: str) -> Dict[str, str]:
    """Get simulation task status.

    Args:
        task_id: Task identifier

    Returns:
        Dictionary with task_id and status

    Raises:
        HTTPException: If task not found
    """
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    return {"task_id": task_id, "status": tasks[task_id]["status"]}


@router.get("/simulation/{task_id}/result", response_model=SimulationResultModel)
async def get_simulation_result(task_id: str) -> SimulationResultModel:
    """Get simulation result.

    Args:
        task_id: Task identifier

    Returns:
        Complete simulation result

    Raises:
        HTTPException: If task not found or not completed
    """
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    task = tasks[task_id]

    if task["status"] != "completed":
        raise HTTPException(
            status_code=400,
            detail=f"Simulation not completed. Current status: {task['status']}",
        )

    result = task["result"]

    return SimulationResultModel(
        rounds_completed=result.rounds_completed,
        alive_nodes_per_round=result.alive_nodes_per_round,
        energy_per_round=result.energy_per_round,
        packets_delivered=result.packets_delivered,
        packets_dropped=result.packets_dropped,
        avg_delay=result.avg_delay,
        fnd_round=result.fnd_round,
        lnd_round=result.lnd_round,
        throughput=result.throughput,
    )


@router.post("/analysis/compare", response_model=CompareResponse)
async def compare_protocols(request: CompareRequest) -> CompareResponse:
    """Compare multiple protocol combinations.

    Runs simulations for each protocol combination and returns comparative results.

    Args:
        request: Comparison request with protocol configs and shared parameters

    Returns:
        CompareResponse with experiment results for each combination
    """
    experiments: List[CompareResultItem] = []

    for protocol_config in request.configs:
        # Create simulation config
        sim_config = SimulationConfig(
            area_width=request.area_width,
            area_height=request.area_height,
            num_sensors=request.num_sensors,
            num_uav=0,
            num_ugv=0,
            sink_position=Position(
                x=request.area_width / 2,
                y=request.area_height / 2,
                z=0.0,
            ),
            initial_energy=request.initial_energy,
            mac_protocol=protocol_config.mac_protocol,
            routing_protocol=protocol_config.routing_protocol,
            max_rounds=request.max_rounds,
            packet_size=4000,
        )

        # Run simulation
        engine = SimulationEngine(sim_config, seed=request.seed)
        result = engine.run_all()

        # Calculate loss rate
        total_packets = result.packets_delivered + result.packets_dropped
        loss_rate = result.packets_dropped / total_packets if total_packets > 0 else 0.0

        # Build result item
        experiments.append(
            CompareResultItem(
                mac=protocol_config.mac_protocol,
                routing=protocol_config.routing_protocol,
                fnd=result.fnd_round,
                lnd=result.lnd_round,
                packets_delivered=result.packets_delivered,
                packets_dropped=result.packets_dropped,
                loss_rate=round(loss_rate, 4),
                avg_delay=round(result.avg_delay, 6),
                throughput=round(result.throughput, 2),
                alive_per_round=result.alive_nodes_per_round,
                energy_per_round=[round(e, 4) for e in result.energy_per_round],
                rounds_completed=result.rounds_completed,
            )
        )

    return CompareResponse(experiments=experiments)
