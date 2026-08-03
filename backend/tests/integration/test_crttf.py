import pytest

@pytest.mark.asyncio
async def test_crttf_api_flow(client, db_session):
    # 1. POST /api/v1/commercialization/initialize
    response = await client.post("/api/v1/commercialization/initialize")
    assert response.status_code == 201
    init_data = response.json()
    assert init_data["status"] == "SUCCESS"
    assert init_data["trl_level"] == 4
    
    project_id = init_data["project_id"]

    # 2. GET /api/v1/commercialization/readiness
    response = await client.get(f"/api/v1/commercialization/readiness?project_id={project_id}")
    assert response.status_code == 200
    readiness = response.json()
    assert readiness["trl_level"] == 4
    assert "clinical_integration" in readiness["readiness_scores"]

    # 3. GET /api/v1/commercialization/business
    response = await client.get(f"/api/v1/commercialization/business?project_id={project_id}")
    assert response.status_code == 200
    canvas = response.json()
    assert "Hospital Health Networks" in canvas["key_partners"]
    assert "Reduce postoperative readmissions by 28.4% absolute ATE" in canvas["value_propositions"]

    # 4. GET /api/v1/commercialization/licensing
    response = await client.get(f"/api/v1/commercialization/licensing?project_id={project_id}")
    assert response.status_code == 200
    licensing = response.json()
    assert len(licensing) == 4
    assert any(l["license_type"] == "HOSPITAL" for l in licensing)

    # 5. GET /api/v1/commercialization/partners
    response = await client.get(f"/api/v1/commercialization/partners?project_id={project_id}")
    assert response.status_code == 200
    parts = response.json()
    assert len(parts) == 3
    assert any(p["name"] == "St. Jude Cardiology Research Ward" for p in parts)

    # 6. GET /api/v1/commercialization/roadmap
    response = await client.get("/api/v1/commercialization/roadmap")
    assert response.status_code == 200
    roadmap = response.json()
    assert "Chief Medical Officer (CMO)" in [c["persona"] for c in roadmap["Customer Personas"]]

    # 7. GET /api/v1/commercialization/report
    response = await client.get(f"/api/v1/commercialization/report?project_id={project_id}")
    assert response.status_code == 200
    rep = response.json()
    assert "technology_readiness_report" in rep
    assert "investor_brief" in rep
    assert "regulatory_planning" in rep
