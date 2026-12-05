from pydantic import BaseModel, Field, model_validator


class CropAdvisorRequest(BaseModel):
    farm_id: int | None = Field(default=None, gt=0)
    plot_id: int | None = Field(default=None, gt=0)
    location: str | None = Field(default=None, max_length=200)
    soil_type: str | None = Field(default=None, max_length=80)
    irrigation_method: str | None = Field(default=None, max_length=80)
    area: float | None = Field(default=None, gt=0, le=100000)
    area_unit: str = Field(default="acre", max_length=20)
    season: str = Field(min_length=1, max_length=40)
    goal: str = Field(default="balanced yield and profitability", max_length=300)
    budget_inr: float | None = Field(default=None, ge=0, le=100000000)
    water_availability: str = Field(default="moderate", max_length=40)
    preferred_language: str = Field(default="English", max_length=40)

    @model_validator(mode="after")
    def validate_farm_plot_pair(self):
        if (self.farm_id is None) != (self.plot_id is None):
            raise ValueError("Provide both farm_id and plot_id, or neither.")
        return self


class CropAdvisorResponse(BaseModel):
    advice: str
    model: str
    source: str = "Google Gemini"
    disclaimer: str = (
        "AI-generated guidance is informational, not a guarantee. Verify crop, seed, "
        "fertilizer and plant-protection decisions with local agricultural experts and "
        "official recommendations before acting."
    )
