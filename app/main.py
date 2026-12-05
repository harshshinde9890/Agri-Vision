from fastapi import FastAPI
from app.api.market_intelligence import router as market_intelligence_router
from app.api.market import router as market_router
from app.api.farms import router as farm_router
from app.api.crops import router as crops_router
from app.api.ai_advisor import router as ai_advisor_router
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app = FastAPI(
    title="AgriIntel AI",
    description="AI-powered agriculture market intelligence platform",
    version="1.0.0",
)

# Frontend
app.mount(
    "/frontend",
    StaticFiles(directory="frontend"),
    name="frontend"
)


@app.get("/", include_in_schema=False)
def frontend():
    return FileResponse("frontend/index.html")




app.include_router(
    market_router
)

app.include_router(market_intelligence_router)


# Farm and plot management
app.include_router(farm_router)

# Crop planning and crop activity records
app.include_router(crops_router)

# Gemini-powered AI Crop Advisor
app.include_router(ai_advisor_router)
