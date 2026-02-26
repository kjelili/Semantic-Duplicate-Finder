"""
Qdrant vector database connector
"""
from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from app.connectors.base import BaseConnector


class QdrantConnector(BaseConnector):
    """Qdrant vector database connector"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Qdrant connector
        
        Args:
            config: Configuration dictionary with keys:
                - url: Qdrant server URL
                - api_key: API key (optional)
                - collection_name: Collection name
        """
        self.config = config
        self.client: Optional[QdrantClient] = None
        self.collection_name = config.get("collection_name", "default")
        self.url = config.get("url", "http://localhost:6333")
        self.api_key = config.get("api_key")
    
    def connect(self) -> bool:
        """Connect to Qdrant"""
        try:
            if self.api_key:
                self.client = QdrantClient(
                    url=self.url,
                    api_key=self.api_key
                )
            else:
                self.client = QdrantClient(url=self.url)
            return True
        except Exception as e:
            print(f"Error connecting to Qdrant: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from Qdrant"""
        self.client = None
    
    def get_chunk(self, chunk_id: str) -> Optional[Dict[str, Any]]:
        """Get a chunk by ID"""
        if not self.client:
            return None
        
        try:
            result = self.client.retrieve(
                collection_name=self.collection_name,
                ids=[chunk_id]
            )
            if result:
                point = result[0]
                return {
                    "id": str(point.id),
                    "vector": point.vector,
                    "payload": point.payload or {}
                }
            return None
        except Exception as e:
            print(f"Error getting chunk {chunk_id}: {e}")
            return None
    
    def get_nearest_neighbors(
        self,
        chunk_id: str,
        top_k: int = 50,
        score_threshold: float = 0.0
    ) -> List[Dict[str, Any]]:
        """Get nearest neighbor chunks"""
        if not self.client:
            return []
        
        try:
            # Get the chunk first to get its vector
            chunk = self.get_chunk(chunk_id)
            if not chunk or "vector" not in chunk:
                return []
            
            # Search for similar vectors
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=chunk["vector"],
                limit=top_k + 1,  # +1 to exclude the query chunk itself
                score_threshold=score_threshold
            )
            
            neighbors = []
            for result in results:
                # Skip the query chunk itself
                if str(result.id) == chunk_id:
                    continue
                neighbors.append({
                    "id": str(result.id),
                    "score": result.score,
                    "payload": result.payload or {}
                })
                if len(neighbors) >= top_k:
                    break
            
            return neighbors
        except Exception as e:
            print(f"Error getting nearest neighbors for {chunk_id}: {e}")
            return []
    
    def list_chunks(
        self,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """List chunks from the database"""
        if not self.client:
            return []
        
        try:
            # Scroll through the collection
            result = self.client.scroll(
                collection_name=self.collection_name,
                limit=limit,
                offset=offset
            )
            
            chunks = []
            for point in result[0]:  # result[0] is the list of points
                chunks.append({
                    "id": str(point.id),
                    "vector": point.vector,
                    "payload": point.payload or {}
                })
            
            return chunks
        except Exception as e:
            print(f"Error listing chunks: {e}")
            return []
    
    def update_chunk(
        self,
        chunk_id: str,
        updates: Dict[str, Any]
    ) -> bool:
        """Update chunk metadata"""
        if not self.client:
            return False
        
        try:
            # Get current chunk
            chunk = self.get_chunk(chunk_id)
            if not chunk:
                return False
            
            # Update payload
            payload = chunk.get("payload", {})
            payload.update(updates)
            
            # Upsert the updated point
            self.client.upsert(
                collection_name=self.collection_name,
                points=[
                    PointStruct(
                        id=chunk_id,
                        vector=chunk["vector"],
                        payload=payload
                    )
                ]
            )
            return True
        except Exception as e:
            print(f"Error updating chunk {chunk_id}: {e}")
            return False
    
    def test_connection(self) -> Dict[str, Any]:
        """Test connection to Qdrant"""
        try:
            if not self.connect():
                return {
                    "success": False,
                    "error": "Failed to connect to Qdrant"
                }
            
            # Try to get collection info
            collections = self.client.get_collections().collections
            collection_exists = any(
                c.name == self.collection_name for c in collections
            )
            
            return {
                "success": True,
                "collection_exists": collection_exists,
                "collections": [c.name for c in collections]
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
