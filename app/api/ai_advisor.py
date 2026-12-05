from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.database import get_db
from app.model.farm import FarmDB, FarmPlotDB
from app.schemas.ai_advisor_schema import CropAdvisorRequest, CropAdvisorResponse

router = APIRouter(prefix="/api/ai", tags=["AI Crop Advisor"])


@router.post("/crop-advisor", response_model=CropAdvisorResponse)
def get_crop_advice(payload: CropAdvisorRequest, db: Session = Depends(get_db)):
    """Generate general crop suggestions using Gemini and farmer-provided context."""
    if not settings.gemini_api_key:
        raise HTTPException(
            status_code=503,
            detail="Gemini API key is not configured. Add GEMINI_API_KEY to backend/.env and restart the server.",
        )

    farm_context = "Not selected"
    plot_context = "Not selected"
    location = payload.location or "Not provided"
    soil_type = payload.soil_type or "Not provided"
    irrigation_method = payload.irrigation_method or "Not provided"
    area = payload.area
    area_unit = payload.area_unit

    if payload.farm_id is not None and payload.plot_id is not None:
        farm = db.query(FarmDB).filter(FarmDB.id == payload.farm_id).first()
        if not farm:
            raise HTTPException(status_code=404, detail="Selected farm was not found.")
        plot = db.query(FarmPlotDB).filter(
            FarmPlotDB.id == payload.plot_id,
            FarmPlotDB.farm_id == payload.farm_id,
        ).first()
        if not plot:
            raise HTTPException(status_code=404, detail="Selected plot does not belong to this farm.")
        farm_context = farm.name
        plot_context = plot.name
        location = ", ".join(x for x in [farm.village, farm.taluka, farm.district, farm.state] if x) or location
        soil_type = plot.soil_type or soil_type
        irrigation_method = plot.irrigation_method or irrigation_method
        area = float(plot.area)
        area_unit = plot.area_unit

    try:
        from google import genai
        from google.genai import types
    except ImportError as exc:
        raise HTTPException(
            status_code=503,
            detail="Gemini SDK is missing. Run: python -m pip install -r requirements.txt",
        ) from exc

    client = genai.Client(api_key=settings.gemini_api_key)
    prompt = f"""
You are an agriculture information assistant supporting a farmer in India.
Give cautious, practical, location-aware crop-planning guidance. Do not claim to have
live weather, live mandi prices, soil test results, or official recommendations unless
provided below. Do not guarantee yield or profit. Do not prescribe pesticide doses.
If key information is missing, explicitly state the uncertainty and ask the farmer to
confirm it with the local Krishi Vigyan Kendra/agriculture officer. Prefer options that
fit the supplied plot and water conditions. Return readable plain text with headings:
1) Top 3 suitable crop options (ranked, reasons and key assumptions)
2) Season and planting window (state that local timing must be verified)
3) Soil and water considerations
4) Input planning checklist (no unsafe chemical dosage)
5) Main risks and how to reduce them
6) What information to verify locally before deciding
Keep it concise and answer in {payload.preferred_language}.

Farmer context:
Farm: {farm_context}
Plot: {plot_context}
Location: {location}
Soil type: {soil_type}
Irrigation method: {irrigation_method}
Available area: {area if area is not None else 'Not provided'} {area_unit}
Season: {payload.season}
Water availability: {payload.water_availability}
Farmer's goal: {payload.goal}
Budget (INR, if supplied): {payload.budget_inr if payload.budget_inr is not None else 'Not provided'}
"""
    try:
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0.3, max_output_tokens=1200),
        )
        advice = (response.text or "").strip()
        if not advice:
            raise ValueError("Gemini returned an empty response")
        return CropAdvisorResponse(advice=advice, model=settings.gemini_model)
    except Exception as exc:
        # Avoid returning provider internals or secrets to the browser.
        raise HTTPException(
            status_code=502,
            detail="Gemini could not generate crop advice. Check your API key, network connection, quota, and model name, then try again.",
        ) from exc
