"""
Database models
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Run(Base):
    """Scan run configuration and results"""
    __tablename__ = "runs"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    connector_type = Column(String, nullable=False)  # qdrant, pgvector, etc.
    connector_config = Column(JSON, nullable=False)
    scan_config = Column(JSON, nullable=False)  # thresholds, max_neighbors, etc.
    status = Column(String, default="pending")  # pending, running, completed, failed
    total_chunks_scanned = Column(Integer, default=0)
    duplicates_found = Column(Integer, default=0)
    clusters_created = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    clusters = relationship("Cluster", back_populates="run")


class Cluster(Base):
    """Cluster of duplicate chunks"""
    __tablename__ = "clusters"
    
    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, ForeignKey("runs.id"), nullable=False)
    cluster_id = Column(String, unique=True, nullable=False, index=True)
    confidence = Column(Float, nullable=False)
    size = Column(Integer, nullable=False)  # number of chunks in cluster
    canonical_chunk_id = Column(String, nullable=True)
    canonical_mode = Column(String, default="keep_best")  # keep_best, rewrite
    status = Column(String, default="pending")  # pending, approved, skipped, split
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    run = relationship("Run", back_populates="clusters")
    members = relationship("ClusterMember", back_populates="cluster")
    provenance_edges = relationship("ProvenanceEdge", back_populates="cluster")


class ClusterMember(Base):
    """Member chunks of a cluster"""
    __tablename__ = "cluster_members"
    
    id = Column(Integer, primary_key=True, index=True)
    cluster_id = Column(Integer, ForeignKey("clusters.id"), nullable=False)
    chunk_id = Column(String, nullable=False, index=True)
    chunk_text = Column(Text, nullable=False)
    similarity_score = Column(Float, nullable=False)
    verifier_score = Column(Float, nullable=True)
    chunk_metadata = Column(JSON, nullable=True)
    
    cluster = relationship("Cluster", back_populates="members")


class CanonicalChunk(Base):
    """Canonical chunks"""
    __tablename__ = "canonical_chunks"
    
    id = Column(Integer, primary_key=True, index=True)
    canonical_id = Column(String, unique=True, nullable=False, index=True)
    cluster_id = Column(Integer, ForeignKey("clusters.id"), nullable=True)
    text = Column(Text, nullable=False)
    embedding_id = Column(String, nullable=True)
    chunk_metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ProvenanceEdge(Base):
    """Provenance mapping: canonical -> original"""
    __tablename__ = "provenance_edges"
    
    id = Column(Integer, primary_key=True, index=True)
    cluster_id = Column(Integer, ForeignKey("clusters.id"), nullable=False)
    canonical_id = Column(String, nullable=False, index=True)
    original_chunk_id = Column(String, nullable=False, index=True)
    reason = Column(String, nullable=True)  # paraphrase, templated, boilerplate, etc.
    confidence = Column(Float, nullable=False)
    edge_metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    cluster = relationship("Cluster", back_populates="provenance_edges")


class Snapshot(Base):
    """Snapshots for rollback"""
    __tablename__ = "snapshots"
    
    id = Column(Integer, primary_key=True, index=True)
    snapshot_id = Column(String, unique=True, nullable=False, index=True)
    run_id = Column(Integer, ForeignKey("runs.id"), nullable=False)
    description = Column(Text, nullable=True)
    state = Column(JSON, nullable=False)  # serialized state
    created_at = Column(DateTime(timezone=True), server_default=func.now())
