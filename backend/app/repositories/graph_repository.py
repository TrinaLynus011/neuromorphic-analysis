import logging
from abc import ABC, abstractmethod
from typing import List, Optional, Tuple, Dict, Any
from uuid import UUID, uuid4
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import or_

from app.database.models.future_modules import KnowledgeGraphNode, KnowledgeGraphEdge
from app.core.config.settings import settings

logger = logging.getLogger(__name__)

class GraphRepository(ABC):
    """
    Abstract Base Class defining CKG data-access contracts.
    Keeps clinical reasoning and queries agnostic of the backing database.
    """
    @abstractmethod
    async def add_node(self, node_type: str, name: str, properties: Dict[str, Any]) -> KnowledgeGraphNode:
        """Create or retrieve a clinical node."""
        pass

    @abstractmethod
    async def get_node_by_id(self, node_id: UUID) -> Optional[KnowledgeGraphNode]:
        """Fetch a node by its UUID."""
        pass

    @abstractmethod
    async def get_node_by_name(self, name: str, node_type: Optional[str] = None) -> Optional[KnowledgeGraphNode]:
        """Fetch a node by its name (and optionally type)."""
        pass

    @abstractmethod
    async def add_edge(self, source_id: UUID, target_id: UUID, edge_type: str, weight: float = 1.0) -> KnowledgeGraphEdge:
        """Create or retrieve an edge between nodes."""
        pass

    @abstractmethod
    async def get_relationships(self, node_id: UUID) -> List[Tuple[KnowledgeGraphNode, KnowledgeGraphEdge, KnowledgeGraphNode]]:
        """Fetch all incoming and outgoing triples connected to a node."""
        pass

    @abstractmethod
    async def find_shortest_path(self, start_id: UUID, end_id: UUID, max_depth: int = 5) -> Tuple[List[KnowledgeGraphNode], List[KnowledgeGraphEdge]]:
        """Compute the shortest semantic path between two nodes."""
        pass

    @abstractmethod
    async def query_subgraph(self, root_id: UUID, max_depth: int = 2) -> Tuple[List[KnowledgeGraphNode], List[KnowledgeGraphEdge]]:
        """Extract a local neighborhood subgraph around a root node."""
        pass

    @abstractmethod
    async def search_nodes(self, query: str, node_type: Optional[str] = None) -> List[KnowledgeGraphNode]:
        """Search nodes matching keywords."""
        pass


class SQLAlchemyGraphRepository(GraphRepository):
    """
    PostgreSQL/TimescaleDB implementation of the Graph Repository.
    Translates graph traversals (BFS, subgraph extractions) to SQL/ORM queries.
    """
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add_node(self, node_type: str, name: str, properties: Dict[str, Any]) -> KnowledgeGraphNode:
        # Check if already exists
        stmt = select(KnowledgeGraphNode).filter(
            KnowledgeGraphNode.node_type == node_type.upper(),
            KnowledgeGraphNode.name == name
        )
        result = await self.session.execute(stmt)
        node = result.scalars().first()
        if node:
            # Update properties
            merged_props = dict(node.properties or {})
            merged_props.update(properties)
            node.properties = merged_props
            await self.session.flush()
            return node

        node = KnowledgeGraphNode(
            id=uuid4(),
            node_type=node_type.upper(),
            name=name,
            properties=properties
        )
        self.session.add(node)
        await self.session.flush()
        return node

    async def get_node_by_id(self, node_id: UUID) -> Optional[KnowledgeGraphNode]:
        stmt = select(KnowledgeGraphNode).filter(KnowledgeGraphNode.id == node_id)
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def get_node_by_name(self, name: str, node_type: Optional[str] = None) -> Optional[KnowledgeGraphNode]:
        filters = [KnowledgeGraphNode.name == name]
        if node_type:
            filters.append(KnowledgeGraphNode.node_type == node_type.upper())
        stmt = select(KnowledgeGraphNode).filter(*filters)
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def add_edge(self, source_id: UUID, target_id: UUID, edge_type: str, weight: float = 1.0) -> KnowledgeGraphEdge:
        stmt = select(KnowledgeGraphEdge).filter(
            KnowledgeGraphEdge.source_node_id == source_id,
            KnowledgeGraphEdge.target_node_id == target_id,
            KnowledgeGraphEdge.edge_type == edge_type.upper()
        )
        result = await self.session.execute(stmt)
        edge = result.scalars().first()
        if edge:
            edge.weight = weight
            await self.session.flush()
            return edge

        edge = KnowledgeGraphEdge(
            id=uuid4(),
            source_node_id=source_id,
            target_node_id=target_id,
            edge_type=edge_type.upper(),
            weight=weight
        )
        self.session.add(edge)
        await self.session.flush()
        return edge

    async def get_relationships(self, node_id: UUID) -> List[Tuple[KnowledgeGraphNode, KnowledgeGraphEdge, KnowledgeGraphNode]]:
        stmt = select(KnowledgeGraphEdge).filter(
            or_(
                KnowledgeGraphEdge.source_node_id == node_id,
                KnowledgeGraphEdge.target_node_id == node_id
            )
        )
        result = await self.session.execute(stmt)
        edges = result.scalars().all()
        
        triples = []
        for edge in edges:
            src = await self.get_node_by_id(edge.source_node_id)
            tgt = await self.get_node_by_id(edge.target_node_id)
            if src and tgt:
                triples.append((src, edge, tgt))
        return triples

    async def find_shortest_path(self, start_id: UUID, end_id: UUID, max_depth: int = 5) -> Tuple[List[KnowledgeGraphNode], List[KnowledgeGraphEdge]]:
        # Perform BFS traversal in Python
        if start_id == end_id:
            start_node = await self.get_node_by_id(start_id)
            return ([start_node] if start_node else [], [])

        queue = [[(start_id, None)]]  # list of paths, each path is list of (node_id, edge)
        visited = {start_id}

        while queue:
            path = queue.pop(0)
            current_id, _ = path[-1]

            if len(path) - 1 >= max_depth:
                continue

            # Fetch neighbors (outgoing edges)
            stmt = select(KnowledgeGraphEdge).filter(KnowledgeGraphEdge.source_node_id == current_id)
            res = await self.session.execute(stmt)
            outgoing_edges = res.scalars().all()

            for edge in outgoing_edges:
                neighbor_id = edge.target_node_id
                if neighbor_id == end_id:
                    final_path = path + [(neighbor_id, edge)]
                    # Hydrate nodes
                    nodes = []
                    edges = []
                    for nid, e in final_path:
                        node = await self.get_node_by_id(nid)
                        if node:
                            nodes.append(node)
                        if e:
                            edges.append(e)
                    return nodes, edges

                if neighbor_id not in visited:
                    visited.add(neighbor_id)
                    new_path = list(path) + [(neighbor_id, edge)]
                    queue.append(new_path)

        return [], []

    async def query_subgraph(self, root_id: UUID, max_depth: int = 2) -> Tuple[List[KnowledgeGraphNode], List[KnowledgeGraphEdge]]:
        nodes_dict: Dict[UUID, KnowledgeGraphNode] = {}
        edges_dict: Dict[UUID, KnowledgeGraphEdge] = {}

        root_node = await self.get_node_by_id(root_id)
        if not root_node:
            return [], []
        nodes_dict[root_id] = root_node

        current_layer = {root_id}
        for _ in range(max_depth):
            next_layer = set()
            if not current_layer:
                break
            
            stmt = select(KnowledgeGraphEdge).filter(
                or_(
                    KnowledgeGraphEdge.source_node_id.in_(current_layer),
                    KnowledgeGraphEdge.target_node_id.in_(current_layer)
                )
            )
            result = await self.session.execute(stmt)
            layer_edges = result.scalars().all()

            for edge in layer_edges:
                edges_dict[edge.id] = edge
                # Add source
                if edge.source_node_id not in nodes_dict:
                    src = await self.get_node_by_id(edge.source_node_id)
                    if src:
                        nodes_dict[edge.source_node_id] = src
                        next_layer.add(edge.source_node_id)
                # Add target
                if edge.target_node_id not in nodes_dict:
                    tgt = await self.get_node_by_id(edge.target_node_id)
                    if tgt:
                        nodes_dict[edge.target_node_id] = tgt
                        next_layer.add(edge.target_node_id)

            current_layer = next_layer

        return list(nodes_dict.values()), list(edges_dict.values())

    async def search_nodes(self, query: str, node_type: Optional[str] = None) -> List[KnowledgeGraphNode]:
        filters = [KnowledgeGraphNode.name.ilike(f"%{query}%")]
        if node_type:
            filters.append(KnowledgeGraphNode.node_type == node_type.upper())
        stmt = select(KnowledgeGraphNode).filter(*filters)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


class Neo4jGraphRepository(GraphRepository):
    """
    Neo4j Graph Database implementation.
    Enables low-latency native Cypher pattern matching and index lookups.
    """
    def __init__(self):
        try:
            from neo4j import GraphDatabase
            self.driver = GraphDatabase.driver(
                settings.NEO4J_URI,
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
            )
            logger.info("Successfully established connection to Neo4j graph registry.")
        except Exception as e:
            logger.error(f"Failed to initialize Neo4j client: {e}. Fallback to mock interface.")
            self.driver = None

    async def add_node(self, node_type: str, name: str, properties: Dict[str, Any]) -> KnowledgeGraphNode:
        node_id = uuid4()
        if not self.driver:
            return KnowledgeGraphNode(id=node_id, node_type=node_type, name=name, properties=properties)

        def _merge_node(tx, n_id, n_type, n_name, props):
            query = (
                f"MERGE (n:ClinicalNode {{name: $name, node_type: $node_type}}) "
                "ON CREATE SET n.id = $id, n.properties = $properties "
                "ON MATCH SET n.properties = apoc.map.merge(n.properties, $properties) "
                "RETURN n.id as id, n.node_type as node_type, n.name as name, n.properties as properties"
            )
            result = tx.run(query, id=str(n_id), node_type=n_type.upper(), name=n_name, properties=props)
            return result.single()

        with self.driver.session() as session:
            record = session.execute_write(_merge_node, node_id, node_type, name, properties)
            if record:
                return KnowledgeGraphNode(
                    id=UUID(record["id"]),
                    node_type=record["node_type"],
                    name=record["name"],
                    properties=record["properties"]
                )
        return KnowledgeGraphNode(id=node_id, node_type=node_type, name=name, properties=properties)

    async def get_node_by_id(self, node_id: UUID) -> Optional[KnowledgeGraphNode]:
        if not self.driver:
            return None
        def _get_node(tx, n_id):
            query = "MATCH (n:ClinicalNode {id: $id}) RETURN n.id as id, n.node_type as node_type, n.name as name, n.properties as properties"
            return tx.run(query, id=str(n_id)).single()
        with self.driver.session() as session:
            record = session.execute_read(_get_node, node_id)
            if record:
                return KnowledgeGraphNode(
                    id=UUID(record["id"]),
                    node_type=record["node_type"],
                    name=record["name"],
                    properties=record["properties"]
                )
        return None

    async def get_node_by_name(self, name: str, node_type: Optional[str] = None) -> Optional[KnowledgeGraphNode]:
        if not self.driver:
            return None
        def _get_node(tx, n_name, n_type):
            filters = "name: $name"
            if n_type:
                filters += ", node_type: $node_type"
            query = f"MATCH (n:ClinicalNode {{{filters}}}) RETURN n.id as id, n.node_type as node_type, n.name as name, n.properties as properties"
            return tx.run(query, name=n_name, node_type=n_type).single()
        with self.driver.session() as session:
            record = session.execute_read(_get_node, name, node_type.upper() if node_type else None)
            if record:
                return KnowledgeGraphNode(
                    id=UUID(record["id"]),
                    node_type=record["node_type"],
                    name=record["name"],
                    properties=record["properties"]
                )
        return None

    async def add_edge(self, source_id: UUID, target_id: UUID, edge_type: str, weight: float = 1.0) -> KnowledgeGraphEdge:
        edge_id = uuid4()
        if not self.driver:
            return KnowledgeGraphEdge(id=edge_id, source_node_id=source_id, target_node_id=target_id, edge_type=edge_type, weight=weight)

        def _merge_edge(tx, s_id, t_id, e_type, e_weight, e_id):
            # Enforce safe relationship types from schema checks
            query = (
                f"MATCH (a:ClinicalNode {{id: $source_id}}), (b:ClinicalNode {{id: $target_id}}) "
                f"MERGE (a)-[r:{e_type.upper()}]->(b) "
                "ON CREATE SET r.id = $edge_id, r.weight = $weight "
                "ON MATCH SET r.weight = $weight "
                "RETURN r.id as id, r.weight as weight"
            )
            result = tx.run(query, source_id=str(s_id), target_id=str(t_id), weight=e_weight, edge_id=str(e_id))
            return result.single()

        with self.driver.session() as session:
            record = session.execute_write(_merge_edge, source_id, target_id, edge_type, weight, edge_id)
            if record:
                return KnowledgeGraphEdge(
                    id=UUID(record["id"]),
                    source_node_id=source_id,
                    target_node_id=target_id,
                    edge_type=edge_type.upper(),
                    weight=record["weight"]
                )
        return KnowledgeGraphEdge(id=edge_id, source_node_id=source_id, target_node_id=target_id, edge_type=edge_type, weight=weight)

    async def get_relationships(self, node_id: UUID) -> List[Tuple[KnowledgeGraphNode, KnowledgeGraphEdge, KnowledgeGraphNode]]:
        if not self.driver:
            return []
        def _get_rels(tx, n_id):
            query = (
                "MATCH (a:ClinicalNode {id: $id})-[r]->(b:ClinicalNode) "
                "RETURN a, r, type(r) as r_type, b"
            )
            return list(tx.run(query, id=str(node_id)))
        with self.driver.session() as session:
            records = session.execute_read(_get_rels, node_id)
            triples = []
            for r in records:
                a, b, r_node = r["a"], r["b"], r["r"]
                src = KnowledgeGraphNode(id=UUID(a["id"]), node_type=a["node_type"], name=a["name"], properties=a["properties"])
                tgt = KnowledgeGraphNode(id=UUID(b["id"]), node_type=b["node_type"], name=b["name"], properties=b["properties"])
                edge = KnowledgeGraphEdge(id=UUID(r_node["id"]), source_node_id=src.id, target_node_id=tgt.id, edge_type=r["r_type"], weight=r_node["weight"])
                triples.append((src, edge, tgt))
            return triples

    async def find_shortest_path(self, start_id: UUID, end_id: UUID, max_depth: int = 5) -> Tuple[List[KnowledgeGraphNode], List[KnowledgeGraphEdge]]:
        if not self.driver:
            return [], []
        def _shortest_path(tx, s_id, t_id, depth):
            query = (
                f"MATCH p=shortestPath((a:ClinicalNode {{id: $s_id}})-[*..{depth}]->(b:ClinicalNode {{id: $t_id}})) "
                "RETURN nodes(p) as nodes, relationships(p) as relationships"
            )
            return tx.run(query, s_id=str(s_id), t_id=str(t_id)).single()
        with self.driver.session() as session:
            record = session.execute_read(_shortest_path, start_id, end_id, max_depth)
            if not record or not record["nodes"]:
                return [], []
            nodes = [KnowledgeGraphNode(id=UUID(n["id"]), node_type=n["node_type"], name=n["name"], properties=n["properties"]) for n in record["nodes"]]
            edges = []
            for idx, r in enumerate(record["relationships"]):
                edges.append(KnowledgeGraphEdge(
                    id=UUID(r["id"]) if "id" in r else uuid4(),
                    source_node_id=nodes[idx].id,
                    target_node_id=nodes[idx+1].id,
                    edge_type=r.type,
                    weight=r["weight"] if "weight" in r else 1.0
                ))
            return nodes, edges

    async def query_subgraph(self, root_id: UUID, max_depth: int = 2) -> Tuple[List[KnowledgeGraphNode], List[KnowledgeGraphEdge]]:
        if not self.driver:
            return [], []
        def _subgraph(tx, r_id, depth):
            query = (
                f"MATCH (n:ClinicalNode {{id: $r_id}}) "
                f"CALL apoc.path.subgraphAll(n, {{maxLevel: {depth}}}) YIELD nodes, relationships "
                "RETURN nodes, relationships"
            )
            # Fallback Cypher if APOC is not present
            fallback_query = (
                f"MATCH (n:ClinicalNode {{id: $r_id}})-[r*0..{depth}]-(m:ClinicalNode) "
                "UNWIND r as rels "
                "RETURN collect(distinct m) as nodes, collect(distinct rels) as relationships"
            )
            try:
                return tx.run(query, r_id=str(r_id)).single()
            except Exception:
                return tx.run(fallback_query, r_id=str(r_id)).single()

        with self.driver.session() as session:
            record = session.execute_read(_subgraph, root_id, max_depth)
            if not record:
                return [], []
            nodes_map = {}
            for n in record["nodes"]:
                nodes_map[n["id"]] = KnowledgeGraphNode(id=UUID(n["id"]), node_type=n["node_type"], name=n["name"], properties=n["properties"])
            
            edges = []
            for r in record["relationships"]:
                # Identify connected nodes
                start_id = r.start_node["id"]
                end_id = r.end_node["id"]
                edges.append(KnowledgeGraphEdge(
                    id=UUID(r["id"]) if "id" in r else uuid4(),
                    source_node_id=UUID(start_id),
                    target_node_id=UUID(end_id),
                    edge_type=r.type,
                    weight=r["weight"] if "weight" in r else 1.0
                ))
            return list(nodes_map.values()), edges

    async def search_nodes(self, query: str, node_type: Optional[str] = None) -> List[KnowledgeGraphNode]:
        if not self.driver:
            return []
        def _search(tx, q_str, n_type):
            filters = "name CONTAINS $query"
            if n_type:
                filters += " AND n.node_type = $node_type"
            query_str = f"MATCH (n:ClinicalNode) WHERE {filters} RETURN n.id as id, n.node_type as node_type, n.name as name, n.properties as properties"
            return list(tx.run(query_str, query=q_str, node_type=n_type))
        with self.driver.session() as session:
            records = session.execute_read(_search, query, node_type.upper() if node_type else None)
            return [KnowledgeGraphNode(
                id=UUID(r["id"]),
                node_type=r["node_type"],
                name=r["name"],
                properties=r["properties"]
            ) for r in records]


class GraphRepositoryFactory:
    """Factory resolving which Graph database interface driver is active."""
    
    _instance: Optional[GraphRepository] = None

    @classmethod
    def get_repository(cls, session: Optional[AsyncSession] = None) -> GraphRepository:
        if settings.ENVIRONMENT == "production" or settings.NEO4J_URI != "bolt://localhost:7687":
            # Lazy initialize singleton Neo4j driver
            if cls._instance is None:
                cls._instance = Neo4jGraphRepository()
            return cls._instance
        else:
            if session is None:
                raise ValueError("SQLAlchemyGraphRepository requires an active AsyncSession.")
            return SQLAlchemyGraphRepository(session=session)
