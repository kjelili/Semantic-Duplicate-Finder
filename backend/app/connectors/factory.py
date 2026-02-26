"""
Connector factory
"""
from typing import Dict, Any
from app.connectors.base import BaseConnector
from app.connectors.qdrant_connector import QdrantConnector
from app.connectors.pgvector_connector import PgVectorConnector


def create_connector(connector_type: str, config: Dict[str, Any]) -> BaseConnector:
    """
    Factory function to create connectors
    
    Args:
        connector_type: Type of connector (qdrant, pgvector, etc.)
        config: Configuration dictionary for the connector
    
    Returns:
        BaseConnector instance
    """
    connectors = {
        "qdrant": QdrantConnector,
        "pgvector": PgVectorConnector,
    }
    
    connector_class = connectors.get(connector_type.lower())
    if not connector_class:
        raise ValueError(f"Unknown connector type: {connector_type}")
    
    return connector_class(config)
