from sqlalchemy import Boolean, CheckConstraint, Column, DateTime, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.orm import relationship

from app.database.database import Base


class FarmDB(Base):
    __tablename__ = "farms"
    __table_args__ = (
        CheckConstraint("length(trim(name)) > 0", name="ck_farms_name_not_blank"),
    )

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False, index=True)
    village = Column(String(120), nullable=True)
    taluka = Column(String(120), nullable=True)
    district = Column(String(120), nullable=True)
    state = Column(String(120), nullable=False, default="Maharashtra")
    notes = Column(Text, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    plots = relationship(
        "FarmPlotDB",
        back_populates="farm",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="FarmPlotDB.id",
    )


class FarmPlotDB(Base):
    __tablename__ = "farm_plots"
    __table_args__ = (
        CheckConstraint("length(trim(name)) > 0", name="ck_farm_plots_name_not_blank"),
        CheckConstraint("area > 0", name="ck_farm_plots_area_positive"),
    )

    id = Column(Integer, primary_key=True, index=True)
    farm_id = Column(Integer, ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(120), nullable=False)
    area = Column(Numeric(12, 3), nullable=False)
    area_unit = Column(String(16), nullable=False, default="acre")
    soil_type = Column(String(80), nullable=True)
    irrigation_method = Column(String(40), nullable=True)
    notes = Column(Text, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    farm = relationship("FarmDB", back_populates="plots")
