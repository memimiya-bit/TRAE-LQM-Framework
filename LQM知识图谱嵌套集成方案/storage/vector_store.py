import numpy as np
import os
from typing import Dict, Any, List, Optional, Tuple

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False

class VectorStore:
    def __init__(self, dimension: int = 768, index_type: str = "IVF_FLAT", 
                 persist_path: str = "./data/vector_index"):
        self.dimension = dimension
        self.index_type = index_type
        self.persist_path = persist_path
        self.index = None
        self.id_to_metadata: Dict[int, Dict[str, Any]] = {}
        self._init_index()

    def _init_index(self):
        if FAISS_AVAILABLE:
            if self.index_type == "IVF_FLAT":
                nlist = 100
                self.index = faiss.IndexIVFFlat(
                    faiss.IndexFlatL2(self.dimension),
                    self.dimension,
                    nlist,
                    faiss.METRIC_L2
                )
                self.index.nprobe = 10
            elif self.index_type == "FLAT":
                self.index = faiss.IndexFlatL2(self.dimension)
            else:
                self.index = faiss.IndexFlatL2(self.dimension)

            if os.path.exists(f"{self.persist_path}.index"):
                try:
                    self.index = faiss.read_index(f"{self.persist_path}.index")
                except Exception:
                    pass
        else:
            self.index = []

    def save_index(self):
        if FAISS_AVAILABLE:
            os.makedirs(os.path.dirname(self.persist_path), exist_ok=True)
            faiss.write_index(self.index, f"{self.persist_path}.index")

            with open(f"{self.persist_path}_metadata.json", 'w') as f:
                import json
                json.dump(self.id_to_metadata, f)

    def load_metadata(self):
        metadata_path = f"{self.persist_path}_metadata.json"
        if os.path.exists(metadata_path):
            with open(metadata_path, 'r') as f:
                import json
                self.id_to_metadata = json.load(f)

    def add_vector(self, vector: np.ndarray, metadata: Dict[str, Any]) -> int:
        vector_id = len(self.id_to_metadata)
        
        if FAISS_AVAILABLE:
            if not self.index.is_trained:
                self.index.train(np.array([vector]))
            self.index.add(np.array([vector]))
        else:
            self.index.append(vector)
        
        self.id_to_metadata[vector_id] = metadata
        return vector_id

    def add_vectors(self, vectors: List[np.ndarray], metadata_list: List[Dict[str, Any]]) -> List[int]:
        ids = []
        for vector, metadata in zip(vectors, metadata_list):
            ids.append(self.add_vector(vector, metadata))
        return ids

    def search(self, query_vector: np.ndarray, top_k: int = 5) -> List[Tuple[float, int, Dict[str, Any]]]:
        results = []
        
        if FAISS_AVAILABLE:
            distances, indices = self.index.search(np.array([query_vector]), top_k)
            for i in range(top_k):
                if indices[0][i] != -1:
                    dist = distances[0][i]
                    idx = indices[0][i]
                    metadata = self.id_to_metadata.get(idx, {})
                    results.append((dist, idx, metadata))
        else:
            if self.index:
                distances = [np.linalg.norm(query_vector - v) for v in self.index]
                sorted_indices = np.argsort(distances)[:top_k]
                for idx in sorted_indices:
                    dist = distances[idx]
                    metadata = self.id_to_metadata.get(idx, {})
                    results.append((dist, idx, metadata))
        
        return results

    def get_vector(self, vector_id: int) -> Optional[np.ndarray]:
        if FAISS_AVAILABLE:
            if 0 <= vector_id < self.index.ntotal:
                return self.index.reconstruct(vector_id)
        else:
            if 0 <= vector_id < len(self.index):
                return self.index[vector_id]
        return None

    def get_metadata(self, vector_id: int) -> Optional[Dict[str, Any]]:
        return self.id_to_metadata.get(vector_id)

    def delete_vector(self, vector_id: int):
        if FAISS_AVAILABLE:
            pass
        else:
            if 0 <= vector_id < len(self.index):
                del self.index[vector_id]
                new_metadata = {}
                for idx, (k, v) in enumerate(self.id_to_metadata.items()):
                    if k != vector_id:
                        new_metadata[idx if k > vector_id else k] = v
                self.id_to_metadata = new_metadata

    def get_stats(self) -> Dict[str, int]:
        if FAISS_AVAILABLE:
            return {
                'total_vectors': self.index.ntotal,
                'dimension': self.dimension
            }
        else:
            return {
                'total_vectors': len(self.index),
                'dimension': self.dimension
            }

    def clear(self):
        if FAISS_AVAILABLE:
            self.index.reset()
        else:
            self.index = []
        self.id_to_metadata = {}

    def batch_search(self, query_vectors: List[np.ndarray], top_k: int = 5) -> List[List[Tuple[float, int, Dict[str, Any]]]]:
        results = []
        for query_vector in query_vectors:
            results.append(self.search(query_vector, top_k))
        return results
