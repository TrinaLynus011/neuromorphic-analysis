import pytest

@pytest.mark.asyncio
async def test_journal_api_flow(client, db_session):
    # 1. POST /api/v1/journal/generate
    payload = {
        "title": "NeuCareFlow: A Unified Neuromorphic Spiking Neural Network and Physiological Digital Twin Platform for Continuous Post-Discharge Clinical Intelligence",
        "authors": ["Trina Lynus", "Jane Doe"],
        "target_journal": "JBI"
    }
    response = await client.post("/api/v1/journal/generate", json=payload)
    assert response.status_code == 201
    gen_data = response.json()
    assert gen_data["status"] == "COMPLETED"
    assert "project_id" in gen_data
    assert "manuscript_id" in gen_data
    
    project_id = gen_data["project_id"]
    manuscript_id = gen_data["manuscript_id"]

    # 2. GET /api/v1/journal/manuscript
    response = await client.get(f"/api/v1/journal/manuscript?project_id={project_id}")
    assert response.status_code == 200
    m_data = response.json()
    assert m_data["id"] == manuscript_id
    assert m_data["project_id"] == project_id
    assert "documentclass" in m_data["latex_content"]
    assert "NeuCareFlow" in m_data["extended_introduction"]
    assert "LIF" in m_data["mathematical_formulation"]
    assert "LSTMs" in m_data["comprehensive_related_work"]

    # 3. GET /api/v1/journal/supplementary
    response = await client.get(f"/api/v1/journal/supplementary?project_id={project_id}")
    assert response.status_code == 200
    assets = response.json()
    assert len(assets) >= 4
    assert any(a["asset_type"] == "TABLE" for a in assets)
    assert any(a["asset_type"] == "GLOSSARY" for a in assets)
    assert any(a["asset_type"] == "APPENDIX" for a in assets)

    # 4. GET /api/v1/journal/reviewer
    response = await client.get(f"/api/v1/journal/reviewer?project_id={project_id}")
    assert response.status_code == 200
    rebuttal = response.json()
    assert len(rebuttal) == 3
    assert rebuttal[0]["comment_id"] == "R1.1"
    assert "oxygen" in rebuttal[0]["reviewer_comment"].lower()

    # 5. GET /api/v1/journal/validation
    response = await client.get(f"/api/v1/journal/validation?project_id={project_id}")
    assert response.status_code == 200
    val = response.json()
    assert val["project_id"] == project_id
    assert len(val["expected_clinical_benefits"]) == 3
    assert len(val["risk_assessment"]) == 3

    # 6. GET /api/v1/journal/checklist
    response = await client.get(f"/api/v1/journal/checklist?project_id={project_id}")
    assert response.status_code == 200
    chk = response.json()
    print("CHECKLIST RESULT:", chk)
    assert chk["formatting_ok"] is True
    assert chk["reference_integrity_ok"] is True
    assert chk["validation_ok"] is True
    assert chk["artifacts_ok"] is True
    assert len(chk["issues"]) == 0
