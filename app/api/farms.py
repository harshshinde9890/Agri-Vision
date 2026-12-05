from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session, selectinload

from app.database.database import get_db
from app.model.farm import FarmDB, FarmPlotDB
from app.schemas.farm_schema import FarmCreate, FarmRead, FarmUpdate, PlotCreate, PlotRead, PlotUpdate

router = APIRouter(prefix="/api/farms", tags=["Farm Management"])


def _get_farm_or_404(db: Session, farm_id: int) -> FarmDB:
    farm = (
        db.query(FarmDB)
        .options(selectinload(FarmDB.plots))
        .filter(FarmDB.id == farm_id)
        .first()
    )
    if farm is None:
        raise HTTPException(status_code=404, detail="Farm not found")
    return farm


def _get_plot_or_404(db: Session, plot_id: int) -> FarmPlotDB:
    plot = db.query(FarmPlotDB).filter(FarmPlotDB.id == plot_id).first()
    if plot is None:
        raise HTTPException(status_code=404, detail="Plot not found")
    return plot


@router.get("", response_model=list[FarmRead], summary="List farms")
def list_farms(db: Session = Depends(get_db)):
    return (
        db.query(FarmDB)
        .options(selectinload(FarmDB.plots))
        .order_by(FarmDB.created_at.desc(), FarmDB.id.desc())
        .all()
    )


@router.post("", response_model=FarmRead, status_code=status.HTTP_201_CREATED, summary="Create a farm")
def create_farm(payload: FarmCreate, db: Session = Depends(get_db)):
    farm = FarmDB(**payload.model_dump())
    db.add(farm)
    db.commit()
    db.refresh(farm)
    return _get_farm_or_404(db, farm.id)


@router.get("/{farm_id}", response_model=FarmRead, summary="Get one farm")
def get_farm(farm_id: int, db: Session = Depends(get_db)):
    return _get_farm_or_404(db, farm_id)


@router.patch("/{farm_id}", response_model=FarmRead, summary="Update a farm")
def update_farm(farm_id: int, payload: FarmUpdate, db: Session = Depends(get_db)):
    farm = _get_farm_or_404(db, farm_id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        if isinstance(value, str):
            value = value.strip()
            if key in {"name", "state"} and not value:
                raise HTTPException(status_code=422, detail=f"{key} cannot be blank")
        setattr(farm, key, value)
    db.commit()
    db.refresh(farm)
    return _get_farm_or_404(db, farm_id)


@router.delete("/{farm_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a farm and its plots")
def delete_farm(farm_id: int, db: Session = Depends(get_db)):
    farm = _get_farm_or_404(db, farm_id)
    db.delete(farm)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{farm_id}/plots", response_model=list[PlotRead], summary="List plots in a farm")
def list_plots(farm_id: int, db: Session = Depends(get_db)):
    _get_farm_or_404(db, farm_id)
    return (
        db.query(FarmPlotDB)
        .filter(FarmPlotDB.farm_id == farm_id)
        .order_by(FarmPlotDB.id.desc())
        .all()
    )


@router.post("/{farm_id}/plots", response_model=PlotRead, status_code=status.HTTP_201_CREATED, summary="Add a plot")
def create_plot(farm_id: int, payload: PlotCreate, db: Session = Depends(get_db)):
    _get_farm_or_404(db, farm_id)
    plot = FarmPlotDB(farm_id=farm_id, **payload.model_dump())
    db.add(plot)
    db.commit()
    db.refresh(plot)
    return plot


@router.patch("/plots/{plot_id}", response_model=PlotRead, summary="Update a plot")
def update_plot(plot_id: int, payload: PlotUpdate, db: Session = Depends(get_db)):
    plot = _get_plot_or_404(db, plot_id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        if isinstance(value, str):
            value = value.strip()
            if key == "name" and not value:
                raise HTTPException(status_code=422, detail="Plot name cannot be blank")
        setattr(plot, key, value)
    db.commit()
    db.refresh(plot)
    return plot


@router.delete("/plots/{plot_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a plot")
def delete_plot(plot_id: int, db: Session = Depends(get_db)):
    plot = _get_plot_or_404(db, plot_id)
    db.delete(plot)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
