from datetime import datetime
from decimal import Decimal
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

AreaUnit = Literal["acre", "hectare", "guntha", "sq_meter"]
IrrigationMethod = Literal["rainfed", "well", "borewell", "canal", "drip", "sprinkler", "other"]
SoilType = Literal["black", "alluvial", "red", "laterite", "sandy", "clay", "loamy", "other"]


class FarmCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    village: Optional[str] = Field(default=None, max_length=120)
    taluka: Optional[str] = Field(default=None, max_length=120)
    district: Optional[str] = Field(default=None, max_length=120)
    state: str = Field(default="Maharashtra", min_length=1, max_length=120)
    notes: Optional[str] = Field(default=None, max_length=3000)

    @field_validator("name", "state")
    @classmethod
    def trim_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank")
        return value


class FarmUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    village: Optional[str] = Field(default=None, max_length=120)
    taluka: Optional[str] = Field(default=None, max_length=120)
    district: Optional[str] = Field(default=None, max_length=120)
    state: Optional[str] = Field(default=None, min_length=1, max_length=120)
    notes: Optional[str] = Field(default=None, max_length=3000)
    is_active: Optional[bool] = None


class PlotCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    area: Decimal = Field(gt=0, max_digits=12, decimal_places=3)
    area_unit: AreaUnit = "acre"
    soil_type: Optional[SoilType] = None
    irrigation_method: Optional[IrrigationMethod] = None
    notes: Optional[str] = Field(default=None, max_length=3000)

    @field_validator("name")
    @classmethod
    def trim_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Plot name cannot be blank")
        return value


class PlotUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    area: Optional[Decimal] = Field(default=None, gt=0, max_digits=12, decimal_places=3)
    area_unit: Optional[AreaUnit] = None
    soil_type: Optional[SoilType] = None
    irrigation_method: Optional[IrrigationMethod] = None
    notes: Optional[str] = Field(default=None, max_length=3000)
    is_active: Optional[bool] = None


class PlotRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    farm_id: int
    name: str
    area: Decimal
    area_unit: str
    soil_type: Optional[str]
    irrigation_method: Optional[str]
    notes: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime


class FarmRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    village: Optional[str]
    taluka: Optional[str]
    district: Optional[str]
    state: str
    notes: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime
    plots: list[PlotRead] = Field(default_factory=list)
