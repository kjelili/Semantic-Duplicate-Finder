"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class HealthResponse(BaseModel):
    status: str
    version: str


class ConnectorConfig(BaseModel):
    type: str  # qdrant, pgvector, etc.
    config: Dict[str, Any]


class ScanConfig(BaseModel):
    embedding_threshold: float = Field(default=0.92, ge=0.0, le=1.0)
    verifier_threshold: float = Field(default=0.85, ge=0.0, le=1.0)
    max_neighbors: int = Field(default=50, ge=1, le=200)
    numeric_conflict_protection: bool = True
    blocking_rules: Optional[Dict[str, Any]] = None


class ScanCreate(BaseModel):
    name: str
    connector_config: ConnectorConfig
    scan_config: ScanConfig


class ScanResponse(BaseModel):
    id: int
    name: str
    status: str
    total_chunks_scanned: int
    duplicates_found: int
    clusters_created: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class ChunkMember(BaseModel):
    chunk_id: str
    chunk_text: str
    similarity_score: float
    verifier_score: Optional[float]
    metadata: Optional[Dict[str, Any]]


class ClusterResponse(BaseModel):
    id: int
    cluster_id: str
    confidence: float
    size: int
    canonical_chunk_id: Optional[str]
    canonical_mode: str
    status: str
    members: List[ChunkMember]
    created_at: datetime
    
    class Config:
        from_attributes = True


class ClusterUpdate(BaseModel):
    status: str  # approved, skipped, split
    canonical_mode: Optional[str] = None


class SnapshotCreate(BaseModel):
    run_id: int
    description: Optional[str] = None


class SnapshotResponse(BaseModel):
    id: int
    snapshot_id: str
    run_id: int
    description: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True
