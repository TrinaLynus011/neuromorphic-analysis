import logging
from typing import Dict, Any, List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.ontology import ClinicalEntityType
from app.repositories.graph_repository import GraphRepositoryFactory, GraphRepository
from app.database.models.explainability import ShapExplanation
from app.schemas.graph import PathResponse, NodeResponse, EdgeResponse

logger = logging.getLogger(__name__)

class KGExplainabilityLinker:
    """
    Integrates the Spiking Neural Network (SNN) SHAP Explainability Engine
    with the Clinical Knowledge Graph (CKG). Builds evidence paths for predictions.
    """
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo: GraphRepository = GraphRepositoryFactory.get_repository(session=session)

    async def get_evidence_path(self, patient_uuid: UUID) -> List[PathResponse]:
        """
        Traces SNN SHAP feature attributions to physical vitals or diagnoses nodes
        and generates evidence paths from patients to recommendation actions.
        """
        # 1. Fetch latest SHAP explanation
        stmt = select(ShapExplanation).filter(
            ShapExplanation.patient_id == patient_uuid
        ).order_by(ShapExplanation.created_at.desc()).limit(1)
        
        result = await self.session.execute(stmt)
        shap_record = result.scalars().first()
        
        if not shap_record or not shap_record.feature_contributions:
            logger.warning(f"No SHAP explanation found for patient: {patient_uuid}")
            return []

        contributions: Dict[str, float] = shap_record.feature_contributions
        # Sort features by absolute contribution to find the top drivers
        top_drivers = sorted(contributions.items(), key=lambda x: abs(x[1]), reverse=True)
        top_feature_names = [feat.lower().replace("_", " ") for feat, val in top_drivers[:3]]

        # 2. Get patient node
        nodes, edges = await self.repo.query_subgraph(patient_uuid, max_depth=2)
        patient_node = next((n for n in nodes if n.node_type == ClinicalEntityType.PATIENT), None)
        
        if not patient_node:
            return []

        evidence_paths = []
        # For each top driving feature, trace the path to a recommendation
        recommendation_nodes = [n for n in nodes if n.node_type == ClinicalEntityType.RECOMMENDATION]
        
        for feat in top_feature_names:
            # Look for a vital or diagnosis node matching the feature name (e.g. heart rate, systolic bp)
            feature_node = None
            for node in nodes:
                if node.node_type in [ClinicalEntityType.VITAL, ClinicalEntityType.LAB_RESULT, ClinicalEntityType.DIAGNOSIS]:
                    if feat in node.name.lower() or any(feat in str(k).lower() for k in (node.properties or {}).values()):
                        feature_node = node
                        break

            if feature_node:
                # Build path: Patient -> FeatureNode -> RecommendationNode
                for rec in recommendation_nodes:
                    path_nodes, path_edges = await self.repo.find_shortest_path(patient_node.id, rec.id, max_depth=3)
                    if path_nodes:
                        node_responses = [NodeResponse(id=n.id, node_type=n.node_type, name=n.name, properties=n.properties or {}) for n in path_nodes]
                        edge_responses = [EdgeResponse(id=e.id, source_node_id=e.source_node_id, target_node_id=e.target_node_id, edge_type=e.edge_type, weight=e.weight) for e in path_edges]
                        evidence_paths.append(PathResponse(nodes=node_responses, edges=edge_responses))

        return evidence_paths
