"""
Base connector interface
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class BaseConnector(ABC):
    """Base interface for vector database connectors"""
    
    @abstractmethod
    def connect(self) -> bool:
        """Connect to the vector database"""
        pass
    
    @abstractmethod
    def disconnect(self):
        """Disconnect from the vector database"""
        pass
    
    @abstractmethod
    def get_chunk(self, chunk_id: str) -> Optional[Dict[str, Any]]:
        """Get a chunk by ID"""
        pass
    
    @abstractmethod
    def get_nearest_neighbors(
        self,
        chunk_id: str,
        top_k: int = 50,
        score_threshold: float = 0.0
    ) -> List[Dict[str, Any]]:
        """Get nearest neighbor chunks"""
        pass
    
    @abstractmethod
    def list_chunks(
        self,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """List chunks from the database"""
        pass
    
    @abstractmethod
    def update_chunk(
        self,
        chunk_id: str,
        updates: Dict[str, Any]
    ) -> bool:
        """Update chunk metadata"""
        pass
    
    @abstractmethod
    def test_connection(self) -> Dict[str, Any]:
        """Test connection to the database"""
        pass
