from app.database.database import Base, engine

# Import models so SQLAlchemy knows about them
from app.model.market import MarketPriceDB
from app.model.farm import FarmDB, FarmPlotDB


print("Creating database tables...")

Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")
from app.model.crop import CropPlanDB, CropRecordDB
