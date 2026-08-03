import logging
from typing import List, Dict, Any, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.db_session import get_db_session
from app.dependencies.auth_deps import require_permissions
from app.database.models.auth import User
from app.schemas.graph import (
    NodeResponse, 
    EdgeResponse, 
    PathResponse, 
    SubgraphResponse, 
    GraphQueryRequest, 
    ReasoningChainResponse,
    DigitalTwinStateInterface
)
from app.services.graph_service import GraphService
from app.services.clinical_reasoning import ClinicalReasoningEngine
from app.services.graph_analytics import GraphAnalyticsEngine
from app.services.kg_explainability import KGExplainabilityLinker
from app.services.kg_twin import KGTwinInterface
from app.exceptions.clinical_exceptions import PatientNotFoundError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/graph", tags=["Clinical Knowledge Graph"])

@router.get("/patient/{patient_id}", response_model=SubgraphResponse)
async def get_patient_subgraph(
    patient_id: UUID,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """
    Synchronizes patient EHR records and retrieves their CKG neighborhood.
    """
    try:
        service = GraphService(session)
        nodes, edges = await service.sync_patient_graph(patient_id)
        
        node_responses = [NodeResponse(id=n.id, node_type=n.node_type, name=n.name, properties=n.properties or {}) for n in nodes]
        edge_responses = [EdgeResponse(id=e.id, source_node_id=e.source_node_id, target_node_id=e.target_node_id, edge_type=e.edge_type, weight=e.weight) for e in edges]
        
        return SubgraphResponse(nodes=node_responses, edges=edge_responses)
    except PatientNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except Exception as e:
        logger.error(f"Error fetching patient subgraph: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/entity/{entity_id}", response_model=NodeResponse)
async def get_entity_details(
    entity_id: UUID,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Retrieves full descriptive attributes of a specific concept node."""
    service = GraphService(session)
    node = await service.repo.get_node_by_id(entity_id)
    if not node:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Graph entity with ID '{entity_id}' not found.")
    return NodeResponse(id=node.id, node_type=node.node_type, name=node.name, properties=node.properties or {})


@router.get("/relationships/{entity_id}", response_model=List[Dict[str, Any]])
async def get_entity_relationships(
    entity_id: UUID,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Traverses all outgoing and incoming semantic relationships from an entity."""
    service = GraphService(session)
    triples = await service.repo.get_relationships(entity_id)
    
    results = []
    for src, edge, tgt in triples:
        results.append({
            "source": {"id": str(src.id), "node_type": src.node_type, "name": src.name},
            "relationship": {"id": str(edge.id), "edge_type": edge.edge_type, "weight": edge.weight},
            "target": {"id": str(tgt.id), "node_type": tgt.node_type, "name": tgt.name}
        })
    return results


@router.post("/query", response_model=List[NodeResponse])
async def search_graph_nodes(
    payload: GraphQueryRequest,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Searches graph nodes matching a keyword query or pattern filter."""
    service = GraphService(session)
    query_str = payload.query_string or ""
    node_type = payload.pattern.get("node_type") if payload.pattern else None
    
    nodes = await service.repo.search_nodes(query_str, node_type)
    return [NodeResponse(id=n.id, node_type=n.node_type, name=n.name, properties=n.properties or {}) for n in nodes]


@router.get("/path", response_model=PathResponse)
async def find_clinical_path(
    source_id: UUID,
    target_id: UUID,
    max_depth: int = 5,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Computes the shortest path of semantic relationships between two entities."""
    service = GraphService(session)
    path_nodes, path_edges = await service.repo.find_shortest_path(source_id, target_id, max_depth)
    if not path_nodes:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No semantic path exists between the specified concepts.")
        
    node_responses = [NodeResponse(id=n.id, node_type=n.node_type, name=n.name, properties=n.properties or {}) for n in path_nodes]
    edge_responses = [EdgeResponse(id=e.id, source_node_id=e.source_node_id, target_node_id=e.target_node_id, edge_type=e.edge_type, weight=e.weight) for e in path_edges]
    
    return PathResponse(nodes=node_responses, edges=edge_responses)


@router.get("/reasoning/{patient_id}", response_model=ReasoningChainResponse)
async def get_patient_reasoning(
    patient_id: UUID,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """
    Performs logical reasoning to return clinical risk factor justifications
    and supporting evidence paths explaining SNN alarm states.
    """
    engine = ClinicalReasoningEngine(session)
    try:
        reasoning = await engine.generate_explanation_chain(patient_id)
        return reasoning
    except Exception as e:
        logger.error(f"Reasoning engine failed for patient {patient_id}: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/subgraph/{patient_id}", response_model=SubgraphResponse)
async def get_patient_subgraph_details(
    patient_id: UUID,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """
    Retrieves the chronological patient journey subgraph.
    """
    service = GraphService(session)
    try:
        nodes, edges = await service.repo.query_subgraph(patient_id, max_depth=2)
        node_responses = [NodeResponse(id=n.id, node_type=n.node_type, name=n.name, properties=n.properties or {}) for n in nodes]
        edge_responses = [EdgeResponse(id=e.id, source_node_id=e.source_node_id, target_node_id=e.target_node_id, edge_type=e.edge_type, weight=e.weight) for e in edges]
        return SubgraphResponse(nodes=node_responses, edges=edge_responses)
    except Exception as e:
        logger.error(f"Error fetching detailed patient subgraph: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/analytics/centrality", response_model=List[Dict[str, Any]])
async def get_degree_centrality(
    limit: int = 10,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Analyzes cohort nodes to return the top centrality hub concepts."""
    engine = GraphAnalyticsEngine(session)
    return await engine.compute_degree_centrality(limit)


@router.get("/analytics/pagerank", response_model=Dict[str, float])
async def get_pagerank_importance(
    iterations: int = 10,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Runs a PageRank calculation to rank structural node importance."""
    engine = GraphAnalyticsEngine(session)
    return await engine.compute_pagerank(iterations=iterations)


@router.get("/analytics/communities", response_model=Dict[str, List[str]])
async def get_communities(
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Runs label propagation community grouping over the knowledge graph."""
    engine = GraphAnalyticsEngine(session)
    return await engine.detect_communities()


@router.get("/analytics/similar-patients/{patient_id}", response_model=List[Dict[str, Any]])
async def get_similar_cohort_patients(
    patient_id: UUID,
    limit: int = 5,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Finds top similar patients using Jaccard neighborhood overlaps."""
    engine = GraphAnalyticsEngine(session)
    return await engine.find_similar_patients(patient_id, limit)


@router.get("/digital-twin/state/{patient_id}", response_model=Dict[str, Any])
async def get_twin_state(
    patient_id: UUID,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Exposes digital twin patient state vector retrieval endpoint."""
    twin = KGTwinInterface(session)
    return await twin.get_patient_physiological_state(patient_id)


@router.get("/digital-twin/timeline/{patient_id}", response_model=List[Dict[str, Any]])
async def get_twin_timeline(
    patient_id: UUID,
    current_user: User = Depends(require_permissions(["read_patients"])),
    session: AsyncSession = Depends(get_db_session)
):
    """Exposes digital twin chronological event streams retrieval endpoint."""
    twin = KGTwinInterface(session)
    return await twin.get_historical_event_stream(patient_id)
