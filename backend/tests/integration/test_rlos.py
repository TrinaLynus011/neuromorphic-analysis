import pytest

@pytest.mark.asyncio
async def test_rlos_api_flow(client, db_session):
    # 1. POST /api/v1/lab/initialize
    response = await client.post("/api/v1/lab/initialize")
    assert response.status_code == 201
    init_data = response.json()
    assert init_data["status"] == "SUCCESS"
    assert init_data["milestones_initialized"] == 6

    # 2. POST /api/v1/lab/knowledge
    payload = {
        "category": "HYPOTHESIS",
        "title": "Norse SNN delta modulators reduce active edge power draws below 100 uJ.",
        "content": "By skipping updates on baseline vitals, active drawing remains restricted.",
        "metadata_json": {"tags": ["modulator", "SNN"], "author": "Jane Doe"}
    }
    response = await client.post("/api/v1/lab/knowledge", json=payload)
    assert response.status_code == 201
    kn_data = response.json()
    assert kn_data["title"] == payload["title"]

    # 3. GET /api/v1/lab/archive
    response = await client.get("/api/v1/lab/archive?project_name=NeuCareFlow CPCI Research Project")
    assert response.status_code == 200
    arc = response.json()
    assert len(arc["contributors"]) == 3
    assert any(c["name"] == "Trina Lynus" for c in arc["contributors"])

    # 4. GET /api/v1/lab/notebook
    response = await client.get("/api/v1/lab/notebook?limit=5")
    assert response.status_code == 200
    notes = response.json()
    assert len(notes) >= 1
    assert "delta-spike" in notes[0]["title"]

    # 5. GET /api/v1/lab/publications
    response = await client.get("/api/v1/lab/publications")
    assert response.status_code == 200
    pubs = response.json()
    assert len(pubs) >= 1
    assert "Asynchronous Spiking Neural Networks" in pubs[0]["title"]

    # 6. GET /api/v1/lab/patents
    response = await client.get("/api/v1/lab/patents")
    assert response.status_code == 200
    pats = response.json()
    assert len(pats) >= 1
    assert "Spiking Neural Network Edge Gateway" in pats[0]["title"]

    # 7. GET /api/v1/lab/roadmap
    response = await client.get("/api/v1/lab/roadmap?project_name=NeuCareFlow CPCI Research Project")
    assert response.status_code == 200
    rd = response.json()
    assert rd["milestones_count"] == 6

    # 8. GET /api/v1/lab/search
    response = await client.get("/api/v1/lab/search?query=delta-modulator")
    assert response.status_code == 200
    res = response.json()
    assert res["query"] == "delta-modulator"
    assert len(res["knowledge_entries"]) >= 1 or len(res["notebook_entries"]) >= 1
