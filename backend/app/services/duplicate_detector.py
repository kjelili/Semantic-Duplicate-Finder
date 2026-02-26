"""
Semantic duplicate detection service
"""
from typing import List, Dict, Any, Tuple, Optional
from app.services.embeddings import get_embedding_service
from app.services.verifier import get_verifier
from app.connectors.base import BaseConnector
import numpy as np


class DuplicateDetector:
    """Service for detecting semantic duplicates"""
    
    def __init__(
        self,
        embedding_threshold: float = 0.92,
        verifier_threshold: float = 0.85,
        max_neighbors: int = 50
    ):
        """
        Initialize duplicate detector
        
        Args:
            embedding_threshold: Minimum embedding similarity to consider (0-1)
            verifier_threshold: Minimum verifier confidence to confirm duplicate (0-1)
            max_neighbors: Maximum number of neighbors to check per chunk
        """
        self.embedding_threshold = embedding_threshold
        self.verifier_threshold = verifier_threshold
        self.max_neighbors = max_neighbors
        self.embedding_service = get_embedding_service()
        self.verifier = get_verifier()
    
    def find_duplicates(
        self,
        connector: BaseConnector,
        chunk_ids: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Find semantic duplicates in the vector database
        
        Args:
            connector: Vector database connector
            chunk_ids: Optional list of specific chunk IDs to process.
                      If None, processes all chunks.
        
        Returns:
            List of duplicate pairs with scores
        """
        if not connector.connect():
            raise ValueError("Failed to connect to vector database")
        
        try:
            # Get chunk IDs to process
            if chunk_ids is None:
                # Get all chunks (in batches)
                all_chunks = []
                offset = 0
                limit = 1000
                while True:
                    batch = connector.list_chunks(limit=limit, offset=offset)
                    if not batch:
                        break
                    all_chunks.extend(batch)
                    offset += limit
                chunk_ids = [chunk["id"] for chunk in all_chunks]
            
            duplicates = []
            processed_pairs = set()
            
            # Process each chunk
            for i, chunk_id in enumerate(chunk_ids):
                if (i + 1) % 10 == 0:
                    print(f"Processing chunk {i+1}/{len(chunk_ids)}")
                
                # Get the chunk
                chunk = connector.get_chunk(chunk_id)
                if not chunk:
                    continue
                
                chunk_text = chunk.get("payload", {}).get("text") or chunk.get("text", "")
                if not chunk_text:
                    continue
                
                # Get nearest neighbors
                neighbors = connector.get_nearest_neighbors(
                    chunk_id=chunk_id,
                    top_k=self.max_neighbors,
                    score_threshold=self.embedding_threshold
                )
                
                # Process each neighbor
                for neighbor in neighbors:
                    neighbor_id = neighbor["id"]
                    neighbor_score = neighbor.get("score", 0.0)
                    
                    # Skip if already processed (to avoid duplicates)
                    pair_key = tuple(sorted([chunk_id, neighbor_id]))
                    if pair_key in processed_pairs:
                        continue
                    processed_pairs.add(pair_key)
                    
                    # Skip if embedding similarity is too low
                    if neighbor_score < self.embedding_threshold:
                        continue
                    
                    # Get neighbor text
                    neighbor_chunk = connector.get_chunk(neighbor_id)
                    if not neighbor_chunk:
                        continue
                    
                    neighbor_text = neighbor_chunk.get("payload", {}).get("text") or neighbor_chunk.get("text", "")
                    if not neighbor_text:
                        continue
                    
                    # Run cross-encoder verifier
                    verifier_score, reason = self.verifier.verify(chunk_text, neighbor_text)
                    
                    # Check if verifier confirms duplicate
                    if verifier_score >= self.verifier_threshold:
                        duplicates.append({
                            "chunk_id_1": chunk_id,
                            "chunk_id_2": neighbor_id,
                            "text_1": chunk_text,
                            "text_2": neighbor_text,
                            "embedding_similarity": neighbor_score,
                            "verifier_score": verifier_score,
                            "confidence": (neighbor_score + verifier_score) / 2,
                            "reason": reason
                        })
            
            return duplicates
        
        finally:
            connector.disconnect()
    
    def batch_detect(
        self,
        texts: List[str],
        threshold: float = 0.85
    ) -> List[Tuple[int, int, float]]:
        """
        Batch detect duplicates in a list of texts
        
        Args:
            texts: List of text strings
            threshold: Minimum similarity threshold
        
        Returns:
            List of (index1, index2, similarity) tuples
        """
        # Encode all texts
        embeddings = self.embedding_service.encode(texts)
        
        # Compute pairwise similarities
        similarity_matrix = self.embedding_service.batch_similarity(embeddings, embeddings)
        
        # Find pairs above threshold
        duplicates = []
        n = len(texts)
        for i in range(n):
            for j in range(i + 1, n):
                similarity = similarity_matrix[i, j]
                if similarity >= threshold:
                    duplicates.append((i, j, float(similarity)))
        
        return duplicates
