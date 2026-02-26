"""
Cross-encoder verifier for semantic duplicate detection
"""
from typing import Tuple, Optional
from sentence_transformers import CrossEncoder
import torch


class CrossEncoderVerifier:
    """Cross-encoder for verifying semantic equivalence"""
    
    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        """
        Initialize cross-encoder verifier
        
        Args:
            model_name: Name of the cross-encoder model
        """
        self.model_name = model_name
        self.model: Optional[CrossEncoder] = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
    
    def load_model(self):
        """Lazy load the model"""
        if self.model is None:
            self.model = CrossEncoder(self.model_name, device=self.device)
    
    def verify(
        self,
        text1: str,
        text2: str
    ) -> Tuple[float, str]:
        """
        Verify if two texts are semantically equivalent
        
        Args:
            text1: First text
            text2: Second text
        
        Returns:
            Tuple of (confidence_score, reason)
            confidence_score: 0-1 score indicating semantic equivalence
            reason: Brief reason tag (paraphrase, templated, etc.)
        """
        self.load_model()
        
        # Compute similarity score
        scores = self.model.predict([(text1, text2)])
        score = float(scores[0])
        
        # Normalize to 0-1 range (cross-encoder outputs can vary)
        # This model outputs scores typically in a range, we'll normalize
        # For ms-marco models, scores are typically 0-1 or similar
        normalized_score = max(0.0, min(1.0, (score + 1) / 2)) if score < 0 else max(0.0, min(1.0, score))
        
        # Determine reason tag based on score and text characteristics
        reason = self._classify_reason(text1, text2, normalized_score)
        
        return normalized_score, reason
    
    def _classify_reason(
        self,
        text1: str,
        text2: str
    ) -> str:
        """
        Classify the type of duplicate relationship
        
        Args:
            text1: First text
            text2: Second text
        
        Returns:
            Reason tag string
        """
        # Simple heuristics for classification
        # In production, this could use more sophisticated methods
        
        # Check for templated/boilerplate (high similarity, similar structure)
        if len(text1) > 100 and len(text2) > 100:
            # Check for similar sentence structure
            words1 = set(text1.lower().split())
            words2 = set(text2.lower().split())
            word_overlap = len(words1.intersection(words2)) / max(len(words1), len(words2), 1)
            
            if word_overlap > 0.8:
                return "templated"
        
        # Default to paraphrase
        return "paraphrase"


# Global instance (singleton pattern)
_verifier: Optional[CrossEncoderVerifier] = None


def get_verifier(model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2") -> CrossEncoderVerifier:
    """Get or create verifier instance"""
    global _verifier
    if _verifier is None:
        _verifier = CrossEncoderVerifier(model_name=model_name)
    return _verifier
