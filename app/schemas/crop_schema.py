from datetime import date
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, model_validator

class CropPlanBase(BaseModel):
    farm_id: int = Field(gt=0)
    plot_id: int = Field(gt=0)
    crop_name: str = Field(min_length=1, max_length=120)
    variety: str | None = None
    season: str | None = None
    planned_area: Decimal = Field(gt=0)
    area_unit: str = "acre"
    sowing_date: date | None = None
    expected_harvest_date: date | None = None
    expected_yield: Decimal | None = Field(default=None, ge=0)
    yield_unit: str | None = "tonne"
    input_plan: str | None = None
    status: str = "Planned"
    notes: str | None = None
    @model_validator(mode="after")
    def dates_ordered(self):
        if self.sowing_date and self.expected_harvest_date and self.expected_harvest_date < self.sowing_date:
            raise ValueError("Expected harvest date cannot be before sowing date")
        return self

class CropPlanCreate(CropPlanBase): pass
class CropPlanUpdate(BaseModel):
    farm_id: int | None = Field(default=None, gt=0)
    plot_id: int | None = Field(default=None, gt=0)
    crop_name: str | None = Field(default=None, min_length=1, max_length=120)
    variety: str | None = None
    season: str | None = None
    planned_area: Decimal | None = Field(default=None, gt=0)
    area_unit: str | None = None
    sowing_date: date | None = None
    expected_harvest_date: date | None = None
    expected_yield: Decimal | None = Field(default=None, ge=0)
    yield_unit: str | None = None
    input_plan: str | None = None
    status: str | None = None
    notes: str | None = None
class CropPlanRead(CropPlanBase):
    model_config = ConfigDict(from_attributes=True)
    id: int

class CropRecordBase(BaseModel):
    activity_date: date
    activity_type: str = Field(min_length=1, max_length=60)
    description: str | None = None
    quantity: Decimal | None = Field(default=None, ge=0)
    quantity_unit: str | None = None
    expense: Decimal | None = Field(default=None, ge=0)
    observation: str | None = None
class CropRecordCreate(CropRecordBase): pass
class CropRecordUpdate(BaseModel):
    activity_date: date | None = None
    activity_type: str | None = Field(default=None, min_length=1, max_length=60)
    description: str | None = None
    quantity: Decimal | None = Field(default=None, ge=0)
    quantity_unit: str | None = None
    expense: Decimal | None = Field(default=None, ge=0)
    observation: str | None = None
class CropRecordRead(CropRecordBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    crop_plan_id: int
