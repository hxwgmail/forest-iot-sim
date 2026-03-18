"""Tests for API endpoints."""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Small-scale config for fast API tests
FAST_CONFIG = {
    "area_width": 50.0,
    "area_height": 50.0,
    "num_sensors": 10,
    "num_uav": 0,
    "num_ugv": 0,
    "sink_position": {"x": 25.0, "y": 25.0, "z": 0.0},
    "initial_energy": 0.5,
    "mac_protocol": "csma_ca",
    "routing_protocol": "leach",
    "max_rounds": 20,
    "packet_size": 4000,
}


def test_health():
    """Test health check endpoint."""
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_simulation():
    """Test creating a simulation task."""
    response = client.post("/api/simulation/create", json=FAST_CONFIG)
    assert response.status_code == 200

    data = response.json()
    assert "task_id" in data
    assert data["status"] == "pending"
    assert len(data["task_id"]) > 0


def test_start_simulation():
    """Test starting a simulation."""
    create_response = client.post("/api/simulation/create", json=FAST_CONFIG)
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
    create_response = client.post("/api/simulation/create", json=FAST_CONFIG)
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
    create_resp = client.post("/api/simulation/create", json=FAST_CONFIG)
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
    create_resp = client.post("/api/simulation/create", json=FAST_CONFIG)
    task_id = create_resp.json()["task_id"]

    # Try to get result before starting
    result_resp = client.get(f"/api/simulation/{task_id}/result")
    assert result_resp.status_code == 400
    assert "not completed" in result_resp.json()["detail"].lower()


def test_compare_endpoint():
    """Test protocol comparison endpoint."""
    compare_request = {
        "configs": [
            {"mac_protocol": "csma_ca", "routing_protocol": "leach"},
            {"mac_protocol": "tdma", "routing_protocol": "pegasis"},
        ],
        "num_sensors": 10,
        "area_width": 50.0,
        "area_height": 50.0,
        "initial_energy": 0.5,
        "max_rounds": 20,
        "seed": 42,
    }

    response = client.post("/api/analysis/compare", json=compare_request)
    assert response.status_code == 200

    data = response.json()
    assert "experiments" in data
    assert len(data["experiments"]) == 2

    # Check first experiment
    exp1 = data["experiments"][0]
    assert exp1["mac"] == "csma_ca"
    assert exp1["routing"] == "leach"
    assert "fnd" in exp1
    assert "lnd" in exp1
    assert "loss_rate" in exp1
    assert "throughput" in exp1
    assert "alive_per_round" in exp1
    assert "energy_per_round" in exp1

    # Check second experiment
    exp2 = data["experiments"][1]
    assert exp2["mac"] == "tdma"
    assert exp2["routing"] == "pegasis"
