import pytest

@pytest.mark.asyncio
async def test_mriipe_api_flow(client, db_session):
    # 1. POST /api/v1/ecosystem/initialize
    response = await client.post("/api/v1/ecosystem/initialize")
    assert response.status_code == 201
    init_data = response.json()
    assert init_data["status"] == "SUCCESS"
    assert init_data["nodes_inserted"] == 9
    assert init_data["edges_inserted"] == 8
    
    registry_id = init_data["registry_id"]

    # 2. GET /api/v1/ecosystem/dashboard
    response = await client.get(f"/api/v1/ecosystem/dashboard?registry_id={registry_id}")
    assert response.status_code == 200
    dash = response.json()
    assert dash["nodes_count"] == 9
    assert dash["edges_count"] == 8
    assert dash["status"] == "ACTIVE"

    # 3. GET /api/v1/ecosystem/research
    response = await client.get(f"/api/v1/ecosystem/research?registry_id={registry_id}")
    assert response.status_code == 200
    research = response.json()
    assert len(research["themes"]) == 2
    assert any(h["hypothesis"] == "Asynchronous delta modulators reduce active edge battery draw by up to 82%." for h in research["hypotheses"])

    # 4. GET /api/v1/ecosystem/publications
    response = await client.get(f"/api/v1/ecosystem/publications?registry_id={registry_id}")
    assert response.status_code == 200
    pubs = response.json()
    assert len(pubs["publications"]) == 1
    assert "Asynchronous Spiking Neural Networks" in pubs["publications"][0]["title"]

    # 5. GET /api/v1/ecosystem/patents
    response = await client.get(f"/api/v1/ecosystem/patents?registry_id={registry_id}")
    assert response.status_code == 200
    pats = response.json()
    assert len(pats["patents"]) == 1
    assert pats["patents"][0]["claims_tree"]["root"] == [1]

    # 6. GET /api/v1/ecosystem/commercialization
    response = await client.get(f"/api/v1/ecosystem/commercialization?registry_id={registry_id}")
    assert response.status_code == 200
    comm = response.json()
    assert len(comm["commercialization"]) == 1
    assert comm["commercialization"][0]["technology_readiness_level"] == 4

    # 7. GET /api/v1/ecosystem/roadmap
    response = await client.get(f"/api/v1/ecosystem/roadmap?registry_id={registry_id}")
    assert response.status_code == 200
    rd = response.json()
    assert len(rd["roadmap"]) == 1
    assert rd["roadmap"][0]["horizon_1_year"][0]["milestone"] == "Ward Clinical Pilot (TRL-5)"

    # 8. GET /api/v1/ecosystem/governance
    response = await client.get(f"/api/v1/ecosystem/governance?registry_id={registry_id}")
    assert response.status_code == 200
    gov = response.json()
    assert any(g["policy"] == "IEC 62304 Compliance" for g in gov["governance_policies"])
