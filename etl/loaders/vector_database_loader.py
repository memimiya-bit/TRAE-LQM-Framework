"""向量数据库加载器"""
from typing import Dict, Any, List
from .base_loader import DataLoader


class VectorDatabaseLoader(DataLoader):
    """向量数据库加载器"""
    
    def __init__(self, vector_config: Dict[str, Any]):
        super().__init__(vector_config)
        self.collection = None
        self._client = None
    
    def connect(self):
        """连接向量数据库"""
        db_type = self.config.get('type', 'faiss')
        
        if db_type == 'chroma':
            import chromadb
            self._client = chromadb.Client()
            collection_name = self.config.get('collection_name', 'default')
            self.collection = self._client.get_or_create_collection(collection_name)
        elif db_type == 'faiss':
            import faiss
            self.collection = faiss.IndexFlatL2(self.config.get('dimension', 384))
    
    def load(self, embeddings: List[Dict[str, Any]]) -> bool:
        """加载向量数据"""
        try:
            if not self.collection:
                self.connect()
            
            db_type = self.config.get('type', 'faiss')
            
            if db_type == 'chroma':
                vectors = [item['vector'] for item in embeddings]
                metadata = [item.get('metadata', {}) for item in embeddings]
                ids = [str(i) for i in range(len(embeddings))]
                
                self.collection.add(
                    embeddings=vectors,
                    metadatas=metadata,
                    ids=ids
                )
            elif db_type == 'faiss':
                import numpy as np
                vectors = np.array([item['vector'] for item in embeddings], dtype=np.float32)
                self.collection.add(vectors)
            
            return True
        except Exception as e:
            print(f"Vector load failed: {e}")
            return False
    
    def batch_load(self, embedding_batches: List[List[Dict[str, Any]]]) -> List[bool]:
        """批量加载向量"""
        results = []
        for batch in embedding_batches:
            results.append(self.load(batch))
        return results
    
    def search(self, query_vector: List[float], k: int = 5) -> List[Dict[str, Any]]:
        """向量搜索"""
        try:
            if not self.collection:
                self.connect()
            
            db_type = self.config.get('type', 'faiss')
            
            if db_type == 'chroma':
                results = self.collection.query(
                    query_embeddings=[query_vector],
                    n_results=k
                )
                return [{
                    'id': results['ids'][0][i],
                    'distance': results['distances'][0][i],
                    'metadata': results['metadatas'][0][i]
                } for i in range(k)]
            elif db_type == 'faiss':
                import numpy as np
                query = np.array([query_vector], dtype=np.float32)
                distances, indices = self.collection.search(query, k)
                return [{
                    'index': int(indices[0][i]),
                    'distance': float(distances[0][i])
                } for i in range(k)]
            
            return []
        except Exception as e:
            print(f"Vector search failed: {e}")
            return []