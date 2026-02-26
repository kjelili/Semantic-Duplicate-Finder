"""
Connector management endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any

router = APIRouter()


@router.get("/types")
async def get_connector_types():
    """Get available connector types"""
    return {
        "connectors": [
            {
                "type": "qdrant",
                "name": "Qdrant",
                "description": "Qdrant vector database",
                "fields": ["url", "api_key", "collection_name"]
            },
            {
                "type": "pgvector",
                "name": "PostgreSQL with pgvector",
                "description": "PostgreSQL with pgvector extension",
                "fields": ["host", "port", "database", "user", "password", "table_name"]
            },
            {
                "type": "chroma",
                "name": "Chroma",
                "description": "Chroma vector database",
                "fields": ["host", "port", "collection_name"]
            }
        ]
    }


@router.post("/test")
async def test_connector(connector_config: Dict[str, Any]):
    """Test connector configuration"""
    connector_type = connector_config.get("type")
    config = connector_config.get("config", {})
    
    if not connector_type:
        raise HTTPException(status_code=400, detail="Connector type is required")
    
    try:
        from app.connectors.factory import create_connector
        connector = create_connector(connector_type, config)
        result = connector.test_connection()
        connector.disconnect()
        
        if result.get("success"):
            return {
                "status": "success",
                "message": f"Connector {connector_type} connection successful",
                "details": result
            }
        else:
            return {
                "status": "error",
                "message": f"Connector {connector_type} connection failed",
                "error": result.get("error", "Unknown error")
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Connector test failed: {str(e)}")
