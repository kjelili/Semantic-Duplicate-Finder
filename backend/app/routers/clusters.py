"""
Cluster management endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import models
from app.schemas import ClusterResponse, ClusterUpdate

router = APIRouter()


@router.get("/run/{run_id}", response_model=List[ClusterResponse])
async def list_clusters(run_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List clusters for a run"""
    clusters = db.query(models.Cluster).filter(
        models.Cluster.run_id == run_id
    ).offset(skip).limit(limit).all()
    
    # Load members for each cluster
    result = []
    for cluster in clusters:
        members = db.query(models.ClusterMember).filter(
            models.ClusterMember.cluster_id == cluster.id
        ).all()
        cluster_dict = {
            "id": cluster.id,
            "cluster_id": cluster.cluster_id,
            "confidence": cluster.confidence,
            "size": cluster.size,
            "canonical_chunk_id": cluster.canonical_chunk_id,
            "canonical_mode": cluster.canonical_mode,
            "status": cluster.status,
            "created_at": cluster.created_at,
            "members": [
                {
                    "chunk_id": m.chunk_id,
                    "chunk_text": m.chunk_text,
                    "similarity_score": m.similarity_score,
                    "verifier_score": m.verifier_score,
                    "metadata": m.chunk_metadata
                }
                for m in members
            ]
        }
        result.append(cluster_dict)
    
    return result


@router.get("/{cluster_id}", response_model=ClusterResponse)
async def get_cluster(cluster_id: int, db: Session = Depends(get_db)):
    """Get cluster by ID"""
    cluster = db.query(models.Cluster).filter(models.Cluster.id == cluster_id).first()
    if not cluster:
        raise HTTPException(status_code=404, detail="Cluster not found")
    
    members = db.query(models.ClusterMember).filter(
        models.ClusterMember.cluster_id == cluster.id
    ).all()
    
    return {
        "id": cluster.id,
        "cluster_id": cluster.cluster_id,
        "confidence": cluster.confidence,
        "size": cluster.size,
        "canonical_chunk_id": cluster.canonical_chunk_id,
        "canonical_mode": cluster.canonical_mode,
        "status": cluster.status,
        "created_at": cluster.created_at,
        "members": [
            {
                "chunk_id": m.chunk_id,
                "chunk_text": m.chunk_text,
                "similarity_score": m.similarity_score,
                "verifier_score": m.verifier_score,
                "metadata": m.metadata
            }
            for m in members
        ]
    }


@router.patch("/{cluster_id}", response_model=ClusterResponse)
async def update_cluster(cluster_id: int, update: ClusterUpdate, db: Session = Depends(get_db)):
    """Update cluster status"""
    cluster = db.query(models.Cluster).filter(models.Cluster.id == cluster_id).first()
    if not cluster:
        raise HTTPException(status_code=404, detail="Cluster not found")
    
    cluster.status = update.status
    if update.canonical_mode:
        cluster.canonical_mode = update.canonical_mode
    
    db.commit()
    db.refresh(cluster)
    
    members = db.query(models.ClusterMember).filter(
        models.ClusterMember.cluster_id == cluster.id
    ).all()
    
    return {
        "id": cluster.id,
        "cluster_id": cluster.cluster_id,
        "confidence": cluster.confidence,
        "size": cluster.size,
        "canonical_chunk_id": cluster.canonical_chunk_id,
        "canonical_mode": cluster.canonical_mode,
        "status": cluster.status,
        "created_at": cluster.created_at,
        "members": [
            {
                "chunk_id": m.chunk_id,
                "chunk_text": m.chunk_text,
                "similarity_score": m.similarity_score,
                "verifier_score": m.verifier_score,
                "metadata": m.metadata
            }
            for m in members
        ]
    }
