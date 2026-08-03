import logging
from typing import Dict, List, Any, Set, Tuple
from uuid import UUID
from collections import defaultdict

from app.core.ontology import ClinicalEntityType
from app.repositories.graph_repository import GraphRepositoryFactory, GraphRepository
from app.database.models.future_modules import KnowledgeGraphNode, KnowledgeGraphEdge

logger = logging.getLogger(__name__)

class GraphAnalyticsEngine:
    """
    Implements mathematical graph algorithms (centrality, clustering, PageRank, Jaccard similarity)
    running directly on GraphRepository abstractions.
    """
    def __init__(self, session):
        self.session = session
        self.repo: GraphRepository = GraphRepositoryFactory.get_repository(session=session)

    async def compute_degree_centrality(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Calculates node degree centrality (count of connected edges)
        to identify dominant clinical hubs in the cohort.
        """
        # Retrieve all nodes and edges
        # In a real environment, we'd query the database directly. Since we have list_all or search_nodes,
        # we can query the core nodes and build our adjacency metrics.
        # Let's search all nodes and query their relationships.
        nodes = await self.repo.search_nodes("")
        
        centrality = []
        for node in nodes:
            triples = await self.repo.get_relationships(node.id)
            degree = len(triples)
            centrality.append({
                "node_id": str(node.id),
                "name": node.name,
                "node_type": node.node_type,
                "degree_centrality": degree
            })
            
        centrality.sort(key=lambda x: x["degree_centrality"], reverse=True)
        return centrality[:limit]

    async def compute_pagerank(self, iterations: int = 10, d: float = 0.85) -> Dict[str, float]:
        """
        Calculates node importance using a pure Python PageRank power iteration model.
        """
        nodes = await self.repo.search_nodes("")
        if not nodes:
            return {}

        node_ids = [n.id for n in nodes]
        N = len(node_ids)
        
        # Initialize uniform pagerank values
        pagerank = {nid: 1.0 / N for nid in node_ids}
        
        # Build adjacency matrix (out-edges)
        adjacency = defaultdict(list)
        in_degrees = defaultdict(int)
        
        for nid in node_ids:
            triples = await self.repo.get_relationships(nid)
            for src, edge, tgt in triples:
                # If relationship is directed outgoing
                if edge.source_node_id == nid:
                    adjacency[nid].append(edge.target_node_id)
                    in_degrees[edge.target_node_id] += 1

        for _ in range(iterations):
            new_pr = {}
            # Account for sink nodes redistributing weight
            sink_sum = sum(pagerank[nid] for nid in node_ids if not adjacency[nid])
            
            for nid in node_ids:
                rank_sum = 0.0
                # Incoming rank contributions
                for other_id in node_ids:
                    if nid in adjacency[other_id]:
                        rank_sum += pagerank[other_id] / len(adjacency[other_id])
                
                new_pr[nid] = (1.0 - d) / N + d * (rank_sum + sink_sum / N)
                
            pagerank = new_pr

        # Sort and return dictionary
        return {str(k): float(v) for k, v in sorted(pagerank.items(), key=lambda x: x[1], reverse=True)}

    async def detect_communities(self) -> Dict[str, List[str]]:
        """
        Groups nodes into modular communities using a simple Label Propagation algorithm.
        """
        nodes = await self.repo.search_nodes("")
        if not nodes:
            return {}

        # Initialize: each node belongs to its own label
        labels = {n.id: n.name for n in nodes}
        
        # Adjacency
        adj = defaultdict(set)
        for n in nodes:
            triples = await self.repo.get_relationships(n.id)
            for src, edge, tgt in triples:
                adj[src.id].add(tgt.id)
                adj[tgt.id].add(src.id)

        # Run 3 propagation rounds
        for _ in range(3):
            for n in nodes:
                neighbors = adj[n.id]
                if not neighbors:
                    continue
                # Find most common label among neighbors
                neighbor_labels = [labels[nb] for nb in neighbors if nb in labels]
                if neighbor_labels:
                    # Majority vote
                    most_common = max(set(neighbor_labels), key=neighbor_labels.count)
                    labels[n.id] = most_common

        # Group by labels
        communities = defaultdict(list)
        for n in nodes:
            label = labels[n.id]
            communities[label].append(f"{n.node_type}:{n.name}")
            
        return dict(communities)

    async def find_similar_patients(self, target_patient_uuid: UUID, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Computes Jaccard Similarity of neighborhood diagnostic codes and medications
        to find clinically similar patient subgraphs.
        """
        all_nodes = await self.repo.search_nodes("", ClinicalEntityType.PATIENT)
        
        target_subgraph_nodes, _ = await self.repo.query_subgraph(target_patient_uuid, max_depth=2)
        target_features = {n.name for n in target_subgraph_nodes if n.node_type in [ClinicalEntityType.DIAGNOSIS, ClinicalEntityType.MEDICATION]}
        
        if not target_features:
            return []

        similarities = []
        for pat in all_nodes:
            if pat.id == target_patient_uuid:
                continue
                
            pat_subgraph_nodes, _ = await self.repo.query_subgraph(pat.id, max_depth=2)
            pat_features = {n.name for n in pat_subgraph_nodes if n.node_type in [ClinicalEntityType.DIAGNOSIS, ClinicalEntityType.MEDICATION]}
            
            if not pat_features:
                continue
                
            # Jaccard calculation
            intersection = target_features.intersection(pat_features)
            union = target_features.union(pat_features)
            jaccard = len(intersection) / len(union) if union else 0.0
            
            similarities.append({
                "patient_id": str(pat.id),
                "name": pat.name,
                "jaccard_similarity": round(jaccard, 3),
                "overlapping_concepts": list(intersection)
            })

        similarities.sort(key=lambda x: x["jaccard_similarity"], reverse=True)
        return similarities[:limit]
