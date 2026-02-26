"""
Clustering service for grouping duplicates
"""
from typing import List, Dict, Any, Set, Optional
import uuid


class ClusterService:
    """Service for clustering duplicate chunks"""
    
    def __init__(self):
        """Initialize clustering service"""
        pass
    
    def form_clusters(
        self,
        duplicates: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Form clusters from duplicate pairs using Union-Find
        
        Args:
            duplicates: List of duplicate pairs from DuplicateDetector
        
        Returns:
            List of clusters, each containing chunk IDs and metadata
        """
        # Build graph of duplicate relationships
        graph: Dict[str, Set[str]] = {}
        
        for dup in duplicates:
            chunk_id_1 = dup["chunk_id_1"]
            chunk_id_2 = dup["chunk_id_2"]
            
            # Add bidirectional edges
            if chunk_id_1 not in graph:
                graph[chunk_id_1] = set()
            if chunk_id_2 not in graph:
                graph[chunk_id_2] = set()
            
            graph[chunk_id_1].add(chunk_id_2)
            graph[chunk_id_2].add(chunk_id_1)
        
        # Find connected components using DFS
        visited: Set[str] = set()
        clusters = []
        
        def dfs(node: str, component: Set[str]):
            """Depth-first search to find connected component"""
            if node in visited:
                return
            visited.add(node)
            component.add(node)
            for neighbor in graph.get(node, set()):
                if neighbor not in visited:
                    dfs(neighbor, component)
        
        # Find all connected components
        for node in graph:
            if node not in visited:
                component = set()
                dfs(node, component)
                if len(component) > 1:  # Only clusters with 2+ members
                    # Extract metadata for this cluster
                    cluster_dups = [
                        dup for dup in duplicates
                        if (dup["chunk_id_1"] in component and dup["chunk_id_2"] in component)
                    ]
                    
                    # Calculate average confidence
                    avg_confidence = sum(dup["confidence"] for dup in cluster_dups) / len(cluster_dups) if cluster_dups else 0.0
                    
                    clusters.append({
                        "cluster_id": str(uuid.uuid4()),
                        "chunk_ids": list(component),
                        "size": len(component),
                        "confidence": avg_confidence,
                        "duplicate_pairs": cluster_dups,
                        "reasons": list(set(dup["reason"] for dup in cluster_dups))
                    })
        
        return clusters
    
    def select_canonical(
        self,
        cluster: Dict[str, Any],
        chunks: List[Dict[str, Any]],
        mode: str = "keep_best"
    ) -> Optional[str]:
        """
        Select canonical chunk from a cluster
        
        Args:
            cluster: Cluster dictionary
            chunks: List of chunk dictionaries (with id, text, metadata)
            mode: Selection mode (keep_best, rewrite, etc.)
        
        Returns:
            Canonical chunk ID or None
        """
        if mode == "keep_best":
            return self._select_best_original(cluster, chunks)
        else:
            # Default to keep_best for now
            return self._select_best_original(cluster, chunks)
    
    def _select_best_original(
        self,
        cluster: Dict[str, Any],
        chunks: List[Dict[str, Any]]
    ) -> Optional[str]:
        """
        Select best original chunk based on quality metrics
        
        Args:
            cluster: Cluster dictionary
            chunks: List of chunk dictionaries
        
        Returns:
            Best chunk ID
        """
        if not chunks:
            return None
        
        # Score each chunk
        scores = []
        for chunk in chunks:
            score = 0.0
            chunk_id = chunk.get("id")
            text = chunk.get("text") or chunk.get("payload", {}).get("text", "")
            metadata = chunk.get("payload", {}) or chunk.get("metadata", {})
            
            # Length score (prefer medium-length chunks)
            text_length = len(text)
            if 100 <= text_length <= 500:
                score += 1.0
            elif 50 <= text_length < 100 or 500 < text_length <= 1000:
                score += 0.5
            
            # Completeness (check for common indicators)
            if text.strip().endswith((".", "!", "?")):
                score += 0.3
            
            # Metadata quality
            if metadata:
                score += 0.2
            
            # Recency (if available)
            # This would check timestamps if available
            
            scores.append((chunk_id, score, text))
        
        # Sort by score (descending)
        scores.sort(key=lambda x: x[1], reverse=True)
        
        # Return the best chunk ID
        return scores[0][0] if scores else None
