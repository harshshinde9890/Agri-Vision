from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.orm import relationship
from app.database.database import Base

class CropPlanDB(Base):
    __tablename__ = "crop_plans"
    id = Column(Integer, primary_key=True, index=True)
    farm_id = Column(Integer, ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)
    plot_id = Column(Integer, ForeignKey("farm_plots.id", ondelete="CASCADE"), nullable=False, index=True)
    crop_name = Column(String(120), nullable=False)
    variety = Column(String(120), nullable=True)
    season = Column(String(40), nullable=True)
    planned_area = Column(Numeric(12, 3), nullable=False)
    area_unit = Column(String(16), nullable=False, default="acre")
    sowing_date = Column(Date, nullable=True)
    expected_harvest_date = Column(Date, nullable=True)
    expected_yield = Column(Numeric(12, 3), nullable=True)
    yield_unit = Column(String(40), nullable=True, default="tonne")
    input_plan = Column(Text, nullable=True)
    status = Column(String(30), nullable=False, default="Planned")
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    farm = relationship("FarmDB")
    plot = relationship("FarmPlotDB")
    records = relationship("CropRecordDB", back_populates="crop_plan", cascade="all, delete-orphan")

class CropRecordDB(Base):
    __tablename__ = "crop_records"
    id = Column(Integer, primary_key=True, index=True)
    crop_plan_id = Column(Integer, ForeignKey("crop_plans.id", ondelete="CASCADE"), nullable=False, index=True)
    activity_date = Column(Date, nullable=False)
    activity_type = Column(String(60), nullable=False)
    description = Column(Text, nullable=True)
    quantity = Column(Numeric(12, 3), nullable=True)
    quantity_unit = Column(String(40), nullable=True)
    expense = Column(Numeric(12, 2), nullable=True)
    observation = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    crop_plan = relationship("CropPlanDB", back_populates="records")
