import networkx as nx
import os
from typing import Dict, Any, List, Optional

class GraphStore:
    def __init__(self, persist_path: str = "./data/knowledge_graph.gml"):
        self.persist_path = persist_path
        self.graph = nx.DiGraph()
        self._load_graph()

    def _load_graph(self):
        if os.path.exists(self.persist_path):
            try:
                self.graph = nx.read_gml(self.persist_path)
            except Exception:
                self.graph = nx.DiGraph()

    def save_graph(self):
        os.makedirs(os.path.dirname(self.persist_path), exist_ok=True)
        nx.write_gml(self.graph, self.persist_path)

    def add_node(self, node_id: str, node_type: str, name: str, **properties):
        if node_id not in self.graph:
            self.graph.add_node(node_id, node_type=node_type, name=name, **properties)

    def add_edge(self, source_id: str, target_id: str, relation_type: str, **properties):
        if source_id in self.graph and target_id in self.graph:
            edge_key = f"{source_id}-{target_id}-{relation_type}"
            self.graph.add_edge(source_id, target_id, key=edge_key, relation_type=relation_type, **properties)

    def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        if node_id in self.graph:
            return dict(self.graph.nodes[node_id])
        return None

    def get_neighbors(self, node_id: str, relation_type: Optional[str] = None) -> List[Dict[str, Any]]:
        neighbors = []
        if node_id in self.graph:
            for neighbor in self.graph.neighbors(node_id):
                data = self.graph.get_edge_data(node_id, neighbor)
                if data:
                    for key, edge_data in data.items():
                        if relation_type is None or edge_data.get('relation_type') == relation_type:
                            neighbors.append({
                                'node_id': neighbor,
                                'relation_type': edge_data.get('relation_type'),
                                **edge_data
                            })
        return neighbors

    def query_pattern(self, subject: Optional[str] = None, predicate: Optional[str] = None, 
                     obj: Optional[str] = None) -> List[Dict[str, Any]]:
        results = []
        for source, target, data in self.graph.edges(data=True):
            match = True
            if subject is not None and source != subject:
                match = False
            if predicate is not None and data.get('relation_type') != predicate:
                match = False
            if obj is not None and target != obj:
                match = False
            if match:
                results.append({
                    'subject': source,
                    'predicate': data.get('relation_type'),
                    'object': target
                })
        return results

    def get_shortest_path(self, source: str, target: str) -> Optional[List[str]]:
        try:
            return nx.shortest_path(self.graph, source, target)
        except nx.NetworkXNoPath:
            return None

    def get_graph_stats(self) -> Dict[str, int]:
        return {
            'nodes': self.graph.number_of_nodes(),
            'edges': self.graph.number_of_edges(),
            'connected_components': nx.number_weakly_connected_components(self.graph)
        }

    def delete_node(self, node_id: str):
        if node_id in self.graph:
            self.graph.remove_node(node_id)

    def delete_edge(self, source_id: str, target_id: str, relation_type: str):
        edge_key = f"{source_id}-{target_id}-{relation_type}"
        if self.graph.has_edge(source_id, target_id, edge_key):
            self.graph.remove_edge(source_id, target_id, edge_key)

    def update_node_properties(self, node_id: str, **properties):
        if node_id in self.graph:
            self.graph.nodes[node_id].update(properties)

    def update_edge_properties(self, source_id: str, target_id: str, relation_type: str, **properties):
        edge_key = f"{source_id}-{target_id}-{relation_type}"
        if self.graph.has_edge(source_id, target_id, edge_key):
            self.graph[source_id][target_id][edge_key].update(properties)
