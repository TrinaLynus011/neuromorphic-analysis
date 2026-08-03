import pytest

@pytest.mark.asyncio
async def test_publication_api_flow(client, db_session):
    # 1. POST /api/v1/publication/generate
    payload = {
        "title": "NeuCareFlow: A Neuromorphic Spiking Neural Network and Digital Twin Platform",
        "authors": ["Trina Lynus", "Jane Doe"],
        "venue": "IEEE"
    }
    response = await client.post("/api/v1/publication/generate", json=payload)
    assert response.status_code == 201
    gen_data = response.json()
    assert gen_data["status"] == "COMPLETED"
    assert "project_id" in gen_data
    assert "manuscript_id" in gen_data
    
    project_id = gen_data["project_id"]
    manuscript_id = gen_data["manuscript_id"]

    # 2. GET /api/v1/publication/manuscript
    response = await client.get(f"/api/v1/publication/manuscript?project_id={project_id}")
    assert response.status_code == 200
    m_data = response.json()
    assert m_data["id"] == manuscript_id
    assert m_data["project_id"] == project_id
    assert "documentclass" in m_data["latex_content"]
    assert "NeuCareFlow" in m_data["introduction"]

    # 3. GET /api/v1/publication/figures
    response = await client.get(f"/api/v1/publication/figures?project_id={project_id}")
    assert response.status_code == 200
    figs = response.json()
    assert len(figs) == 10
    assert figs[0]["figure_type"] == "ARCHITECTURE"
    assert "<svg" in figs[0]["svg_data"]

    # 4. GET /api/v1/publication/tables
    response = await client.get(f"/api/v1/publication/tables?project_id={project_id}")
    assert response.status_code == 200
    tables = response.json()
    assert len(tables) == 7
    assert tables[0]["table_type"] == "DATASET_SUMMARY"
    assert "tabular" in tables[0]["latex_code"]

    # 5. GET /api/v1/publication/artifacts
    response = await client.get(f"/api/v1/publication/artifacts?project_id={project_id}")
    assert response.status_code == 200
    artifacts = response.json()
    assert len(artifacts) == 8
    assert any(a["artifact_type"] == "README" for a in artifacts)
    assert any(a["artifact_type"] == "METADATA" for a in artifacts)

    # 6. GET /api/v1/publication/checklist
    response = await client.get(f"/api/v1/publication/checklist?project_id={project_id}")
    assert response.status_code == 200
    chk = response.json()
    assert chk["formatting_ok"] is True
    assert chk["references_ok"] is True
    assert chk["figures_ok"] is True
    assert chk["tables_ok"] is True
    assert chk["captions_ok"] is True
    assert chk["citation_consistency_ok"] is True
    assert chk["artifact_completeness_ok"] is True
    assert len(chk["issues"]) == 0
