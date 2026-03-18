"""Tests for API endpoints."""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    """Test health check endpoint."""
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_simulation():
    """Test creating a simulation task."""
    config = {
        "area_width": 200.0,
        "area_height": 200.0,
        "num_sensors": 100,
        "num_uav": 0,
        "num_ugv": 0,
        "sink_position": {"x": 100.0, "y": 100.0, "z": 0.0},
        "initial_energy": 0.5,
        "mac_protocol": "csma_ca",
        "routing_protocol": "leach",
        "max_rounds": 2000,
        "packet_size": 4000,
    }

    response = client.post("/api/simulation/create", json=config)
    assert response.status_code == 200

    data = response.json()
    assert "task_id" in data
    assert data["status"] == "pending"
    assert len(data["task_id"]) > 0


def test_start_simulation():
    """Test starting a simulation."""
    # First create a task
    config = {
        "area_width": 200.0,
        "area_height": 200.0,
        "num_sensors": 50,
        "num_uav": 0,
        "num_ugv": 0,
        "sink_position": {"x": 100.0, "y": 100.0, "z": 0.0},
        "initial_energy": 0.5,
        "mac_protocol": "csma_ca",
        "routing_protocol": "leach",
        "max_rounds": 100,
        "packet_size": 4000,
    }

    create_response = client.post("/api/simulation/create", json=config)
    task_id = create_response.json()["task_id"]

    # Start the simulation
    start_response = client.post(f"/api/simulation/{task_id}/start")
    assert start_response.status_code == 200

    data = start_response.json()
    assert data["task_id"] == task_id
    assert data["status"] == "completed"


def test_get_status_not_found():
    """Test getting status of non-existent task."""
    fake_id = "non-existent-task-id"
    response = client.get(f"/api/simulation/{fake_id}/status")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_get_result():
    """Test getting simulation result."""
    # Create and start a simulation
    config = {
        "area_width": 150.0,
        "area_height": 150.0,
        "num_sensors": 30,
        "num_uav": 0,
        "num_ugv": 0,
        "sink_position": {"x": 75.0, "y": 75.0, "z": 0.0},
        "initial_energy": 0.5,
        "mac_protocol": "csma_ca",
        "routing_protocol": "leach",
        "max_rounds": 100,
        "packet_size": 4000,
    }

    create_response = client.post("/api/simulation/create", json=config)
    task_id = create_response.json()["task_id"]

    # Start simulation
    client.post(f"/api/simulation/{task_id}/start")

    # Get result
    result_response = client.get(f"/api/simulation/{task_id}/result")
    assert result_response.status_code == 200

    result = result_response.json()
    assert "rounds_completed" in result
    assert "packets_delivered" in result
    assert "packets_dropped" in result
    assert "avg_delay" in result
    assert "fnd_round" in result
    assert "lnd_round" in result
    assert "throughput" in result


def test_full_workflow():
    """Test complete simulation workflow."""
    # Step 1: Create simulation
    config = {
        "area_width": 200.0,
        "area_height": 200.0,
        "num_sensors": 100,
        "num_uav": 0,
        "num_ugv": 0,
        "sink_position": {"x": 100.0, "y": 100.0, "z": 0.0},
        "initial_energy": 0.5,
        "mac_protocol": "csma_ca",
        "routing_protocol": "leach",
        "max_rounds": 500,
        "packet_size": 4000,
    }

    create_resp = client.post("/api/simulation/create", json=config)
    assert create_resp.status_code == 200
    task_id = create_resp.json()["task_id"]

    # Step 2: Check initial status
    status_resp = client.get(f"/api/simulation/{task_id}/status")
    assert status_resp.status_code == 200
    assert status_resp.json()["status"] == "pending"

    # Step 3: Start simulation
    start_resp = client.post(f"/api/simulation/{task_id}/start")
    assert start_resp.status_code == 200
    assert start_resp.json()["status"] == "completed"

    # Step 4: Check completed status
    status_resp2 = client.get(f"/api/simulation/{task_id}/status")
    assert status_resp2.status_code == 200
    assert status_resp2.json()["status"] == "completed"

    # Step 5: Get result
    result_resp = client.get(f"/api/simulation/{task_id}/result")
    assert result_resp.status_code == 200

    result = result_resp.json()
    assert isinstance(result["rounds_completed"], int)
    assert isinstance(result["packets_delivered"], int)
    assert isinstance(result["packets_dropped"], int)
    assert isinstance(result["avg_delay"], (int, float))
    assert isinstance(result["throughput"], (int, float))


def test_get_result_before_completion():
    """Test getting result before simulation completes."""
    # Create but don't start
    config = {
        "area_width": 200.0,
        "area_height": 200.0,
        "num_sensors": 50,
        "num_uav": 0,
        "num_ugv": 0,
        "sink_position": {"x": 100.0, "y": 100.0, "z": 0.0},
        "initial_energy": 0.5,
        "mac_protocol": "csma_ca",
        "routing_protocol": "leach",
        "max_rounds": 100,
        "packet_size": 4000,
    }

    create_resp = client.post("/api/simulation/create", json=config)
    task_id = create_resp.json()["task_id"]

    # Try to get result before starting
    result_resp = client.get(f"/api/simulation/{task_id}/result")
    assert result_resp.status_code == 400
    assert "not completed" in result_resp.json()["detail"].lower()
