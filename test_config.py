from app.core.config import settings


print("API BASE URL:", settings.market_base_url)
print("RESOURCE ID:", settings.market_resource_id)
print("API KEY LOADED:", bool(settings.market_api_key))