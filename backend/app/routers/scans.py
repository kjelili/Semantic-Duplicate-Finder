"""
Scan management endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import models
from app.schemas import ScanCreate, ScanResponse

router = APIRouter()


@router.post("", response_model=ScanResponse, status_code=201)
async def create_scan(scan: ScanCreate, db: Session = Depends(get_db)):
    """Create a new scan"""
    db_run = models.Run(
        name=scan.name,
        connector_type=scan.connector_config.type,
        connector_config=scan.connector_config.config,
        scan_config=scan.scan_config.dict()
    )
    db.add(db_run)
    db.commit()
    db.refresh(db_run)
    return db_run


@router.get("", response_model=List[ScanResponse])
async def list_scans(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all scans"""
    runs = db.query(models.Run).offset(skip).limit(limit).all()
    return runs


@router.get("/{run_id}", response_model=ScanResponse)
async def get_scan(run_id: int, db: Session = Depends(get_db)):
    """Get scan by ID"""
    run = db.query(models.Run).filter(models.Run.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Scan not found")
    return run


@router.post("/{run_id}/start")
async def start_scan(run_id: int, db: Session = Depends(get_db)):
    """Start a scan (runs asynchronously)"""
    run = db.query(models.Run).filter(models.Run.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    if run.status == "running":
        raise HTTPException(status_code=400, detail="Scan is already running")
    
    # TODO: Implement actual scan logic
    run.status = "running"
    db.commit()
    
    return {
        "status": "started",
        "message": f"Scan {run_id} started",
        "scan_id": run_id
    }
