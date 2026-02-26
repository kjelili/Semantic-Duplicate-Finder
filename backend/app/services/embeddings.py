"""
Embedding service for semantic similarity
"""
import numpy as np
from typing import List, Tuple, Optional
from sentence_transformers import SentenceTransformer
import torch


class EmbeddingService:
    """Service for computing embeddings and similarity"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize embedding service
        
        Args:
            model_name: Name of the sentence transformer model
        """
        self.model_name = model_name
        self.model: Optional[SentenceTransformer] = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
    
    def load_model(self):
        """Lazy load the model"""
        if self.model is None:
            self.model = SentenceTransformer(self.model_name, device=self.device)
    
    def encode(self, texts: List[str]) -> np.ndarray:
        """
        Encode texts to embeddings
        
        Args:
            texts: List of text strings
        
        Returns:
            numpy array of embeddings
        """
        self.load_model()
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings
    
    def cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """
        Compute cosine similarity between two vectors
        
        Args:
            vec1: First vector
            vec2: Second vector
        
        Returns:
            Cosine similarity score (0-1)
        """
        # Normalize vectors
        vec1_norm = vec1 / np.linalg.norm(vec1)
        vec2_norm = vec2 / np.linalg.norm(vec2)
        
        # Compute dot product (cosine similarity)
        similarity = np.dot(vec1_norm, vec2_norm)
        return float(similarity)
    
    def batch_similarity(
        self,
        embeddings1: np.ndarray,
        embeddings2: np.ndarray
    ) -> np.ndarray:
        """
        Compute pairwise cosine similarity between two sets of embeddings
        
        Args:
            embeddings1: First set of embeddings (n, d)
            embeddings2: Second set of embeddings (m, d)
        
        Returns:
            Similarity matrix (n, m)
        """
        # Normalize embeddings
        emb1_norm = embeddings1 / np.linalg.norm(embeddings1, axis=1, keepdims=True)
        emb2_norm = embeddings2 / np.linalg.norm(embeddings2, axis=1, keepdims=True)
        
        # Compute dot product
        similarity_matrix = np.dot(emb1_norm, emb2_norm.T)
        return similarity_matrix


# Global instance (singleton pattern)
_embedding_service: Optional[EmbeddingService] = None


def get_embedding_service(model_name: str = "all-MiniLM-L6-v2") -> EmbeddingService:
    """Get or create embedding service instance"""
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService(model_name=model_name)
    return _embedding_service
