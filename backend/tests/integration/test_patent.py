import pytest

@pytest.mark.asyncio
async def test_patent_api_flow(client, db_session):
    # 1. POST /api/v1/patent/analyze
    payload = {
        "title": "NeuCareFlow: A Continuous Post-Discharge Clinical Intelligence Platform (CPCI) with Spiking Neural Networks and Homeostatic Digital Twins",
        "inventors": ["Trina Lynus", "Jane Doe"],
        "filing_strategy": "PCT"
    }
    response = await client.post("/api/v1/patent/analyze", json=payload)
    assert response.status_code == 201
    gen_data = response.json()
    assert gen_data["status"] == "SUCCESS"
    assert "portfolio_id" in gen_data
    
    portfolio_id = gen_data["portfolio_id"]

    # 2. POST /api/v1/patent/portfolio
    payload_manual = {
        "title": "Secondary Patent Portfolio",
        "inventors": ["Trina Lynus"],
        "filing_strategy": "USPTO"
    }
    response = await client.post("/api/v1/patent/portfolio", json=payload_manual)
    assert response.status_code == 201
    port_data = response.json()
    assert port_data["title"] == "Secondary Patent Portfolio"

    # 3. GET /api/v1/patent/families
    response = await client.get(f"/api/v1/patent/families?portfolio_id={portfolio_id}")
    assert response.status_code == 200
    fam = response.json()
    assert fam["portfolio_id"] == portfolio_id
    assert len(fam["families"]) == 9
    assert any(f["title"] == "Homeostatic Cardiovascular Digital Twin System" for f in fam["families"])

    # 4. GET /api/v1/patent/evidence
    response = await client.get(f"/api/v1/patent/evidence?portfolio_id={portfolio_id}")
    assert response.status_code == 200
    ev = response.json()
    assert len(ev) >= 4
    assert ev[0]["claim_reference"] == "Claim 1"

    # 5. GET /api/v1/patent/claims
    response = await client.get(f"/api/v1/patent/claims?portfolio_id={portfolio_id}")
    assert response.status_code == 200
    clms = response.json()
    assert len(clms["independent_claims"]) == 3
    assert len(clms["dependent_claims"]) == 7
    assert clms["claim_dependency_tree"]["root_claims"] == [1, 5, 9]

    # 6. GET /api/v1/patent/innovation
    response = await client.get(f"/api/v1/patent/innovation?portfolio_id={portfolio_id}")
    assert response.status_code == 200
    inno = response.json()
    assert inno["discovered_count"] == 9
    assert any(i["name"] == "Delta-Encoded Spiking Neural Network Vital Modulator" for i in inno["innovations"])

    # 7. GET /api/v1/patent/report
    response = await client.get(f"/api/v1/patent/report?portfolio_id={portfolio_id}")
    assert response.status_code == 200
    rep = response.json()
    assert "Technical Summary" in rep["technical_specification_package"]
    assert "Flowcharts" in rep["drawing_specifications"]
    assert "unexpected_advantages" in rep["inventive_step_report"]
    assert "technology_readiness_level" in rep["commercialization_summary"]
