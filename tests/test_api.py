import pytest
from fastapi.testclient import TestClient
from main import app
import pandas as pd
import io

client = TestClient(app)

def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
    assert "NeuralInsight" in response.text

def test_upload_file():
    # Create a dummy CSV
    csv_content = "id,name,value\n1,Alice,100\n2,Bob,200\n"
    file = io.BytesIO(csv_content.encode('utf-8'))
    
    response = client.post(
        "/api/upload",
        files={"file": ("test.csv", file, "text/csv")}
    )
    assert response.status_code == 200
    data = response.json()
    assert "session_id" in data
    assert data["rows"] == 2
    assert data["columns"] == 3
    
    # Store session id for further tests if needed
    return data["session_id"]

def test_get_dashboard():
    session_id = test_upload_file()
    
    response = client.get(f"/api/dashboard/{session_id}")
    assert response.status_code == 200
    data = response.json()
    assert "kpis" in data
    assert "charts" in data
    assert "insights" in data

def test_ask_question():
    session_id = test_upload_file()
    
    response = client.post(
        "/api/ask",
        json={"session_id": session_id, "question": "What is the total value?"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
