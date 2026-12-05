from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.model.farm import FarmDB, FarmPlotDB
from app.model.crop import CropPlanDB, CropRecordDB
from app.schemas.crop_schema import (CropPlanCreate, CropPlanRead, CropPlanUpdate, CropRecordCreate, CropRecordRead, CropRecordUpdate)

router = APIRouter(prefix="/api", tags=["Crop Planning and Records"])

def get_plan(db: Session, plan_id: int):
    item = db.query(CropPlanDB).filter(CropPlanDB.id == plan_id).first()
    if item is None: raise HTTPException(status_code=404, detail="Crop plan not found")
    return item

def get_record(db: Session, record_id: int):
    item = db.query(CropRecordDB).filter(CropRecordDB.id == record_id).first()
    if item is None: raise HTTPException(status_code=404, detail="Crop record not found")
    return item

def validate_farm_plot(db: Session, farm_id: int, plot_id: int):
    if not db.query(FarmDB).filter(FarmDB.id == farm_id).first():
        raise HTTPException(status_code=404, detail="Farm not found")
    plot = db.query(FarmPlotDB).filter(FarmPlotDB.id == plot_id, FarmPlotDB.farm_id == farm_id).first()
    if not plot: raise HTTPException(status_code=400, detail="Selected plot does not belong to the selected farm")

@router.get("/crop-plans", response_model=list[CropPlanRead])
def list_crop_plans(db: Session = Depends(get_db)):
    return db.query(CropPlanDB).order_by(CropPlanDB.created_at.desc()).all()

@router.post("/crop-plans", response_model=CropPlanRead, status_code=status.HTTP_201_CREATED)
def create_crop_plan(payload: CropPlanCreate, db: Session = Depends(get_db)):
    validate_farm_plot(db, payload.farm_id, payload.plot_id)
    plot = db.query(FarmPlotDB).filter(FarmPlotDB.id == payload.plot_id).first()
    if payload.area_unit == plot.area_unit and payload.planned_area > plot.area:
        raise HTTPException(status_code=400, detail="Planned area cannot exceed the plot area")
    item = CropPlanDB(**payload.model_dump())
    db.add(item); db.commit(); db.refresh(item); return item

@router.get("/crop-plans/{plan_id}", response_model=CropPlanRead)
def read_crop_plan(plan_id: int, db: Session = Depends(get_db)): return get_plan(db, plan_id)

@router.patch("/crop-plans/{plan_id}", response_model=CropPlanRead)
def update_crop_plan(plan_id: int, payload: CropPlanUpdate, db: Session = Depends(get_db)):
    item = get_plan(db, plan_id); changes = payload.model_dump(exclude_unset=True)
    farm_id = changes.get("farm_id", item.farm_id); plot_id = changes.get("plot_id", item.plot_id)
    validate_farm_plot(db, farm_id, plot_id)
    for key, value in changes.items(): setattr(item, key, value)
    db.commit(); db.refresh(item); return item

@router.delete("/crop-plans/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_crop_plan(plan_id: int, db: Session = Depends(get_db)):
    item = get_plan(db, plan_id); db.delete(item); db.commit(); return Response(status_code=204)

@router.get("/crop-plans/{plan_id}/records", response_model=list[CropRecordRead])
def list_crop_records(plan_id: int, db: Session = Depends(get_db)):
    get_plan(db, plan_id)
    return db.query(CropRecordDB).filter(CropRecordDB.crop_plan_id == plan_id).order_by(CropRecordDB.activity_date.desc()).all()

@router.post("/crop-plans/{plan_id}/records", response_model=CropRecordRead, status_code=status.HTTP_201_CREATED)
def create_crop_record(plan_id: int, payload: CropRecordCreate, db: Session = Depends(get_db)):
    get_plan(db, plan_id); item = CropRecordDB(crop_plan_id=plan_id, **payload.model_dump())
    db.add(item); db.commit(); db.refresh(item); return item

@router.patch("/crop-records/{record_id}", response_model=CropRecordRead)
def update_crop_record(record_id: int, payload: CropRecordUpdate, db: Session = Depends(get_db)):
    item = get_record(db, record_id)
    for key, value in payload.model_dump(exclude_unset=True).items(): setattr(item, key, value)
    db.commit(); db.refresh(item); return item

@router.delete("/crop-records/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_crop_record(record_id: int, db: Session = Depends(get_db)):
    item = get_record(db, record_id); db.delete(item); db.commit(); return Response(status_code=204)
