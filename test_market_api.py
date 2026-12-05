import os
import json
import requests
from dotenv import load_dotenv


# ============================================================
# LOAD ENVIRONMENT
# ============================================================

load_dotenv()

API_KEY = os.getenv("MARKET_API_KEY")
RESOURCE_ID = os.getenv("MARKET_RESOURCE_ID")


# ============================================================
# VALIDATION
# ============================================================

if not API_KEY:
    raise RuntimeError("MARKET_API_KEY is missing from .env")

if not RESOURCE_ID:
    raise RuntimeError("MARKET_RESOURCE_ID is missing from .env")


API_URL = f"https://api.data.gov.in/resource/{RESOURCE_ID}"


# ============================================================
# PRINT BASIC INFORMATION
# ============================================================

print("=" * 70)
print("MAHARASHTRA MARKET API TEST")
print("=" * 70)

print(f"API URL       : {API_URL}")
print(f"API Key loaded: {bool(API_KEY)}")
print(f"API Key length: {len(API_KEY)}")
print(f"Resource ID   : {RESOURCE_ID}")


# ============================================================
# REQUEST PARAMETERS
# ============================================================

params = {
    "api-key": API_KEY,
    "format": "json",
    "limit": 20,
    "offset": 0,
    "filters[state]": "Maharashtra"
}


print("\nParameters:")
print("format              =", params["format"])
print("limit               =", params["limit"])
print("offset              =", params["offset"])
print("filters[state]      =", params["filters[state]"])


# ============================================================
# CREATE SESSION
# ============================================================

session = requests.Session()

# IMPORTANT:
# Do NOT use proxy settings from Windows environment.
session.trust_env = False

session.headers.update({
    "Accept": "application/json",
    "User-Agent": "AgriVision/1.0"
})


# ============================================================
# API REQUEST
# ============================================================

print("\n" + "=" * 70)
print("SENDING REQUEST")
print("=" * 70)

try:

    response = session.get(
        API_URL,
        params=params,
        timeout=(15, 30)
    )

    print("\nHTTP Status:", response.status_code)

    # --------------------------------------------------------
    # SUCCESS
    # --------------------------------------------------------

    if response.status_code == 200:

        print("\nAPI REQUEST SUCCESSFUL")

        data = response.json()

        print("\nTotal records:", data.get("total"))
        print("Returned records:", data.get("count"))

        records = data.get("records", [])

        print("\nRecords:")

        for i, record in enumerate(records, start=1):

            print(f"\nRecord {i}")
            print("-" * 50)

            print("State       :", record.get("state"))
            print("District    :", record.get("district"))
            print("Market      :", record.get("market"))
            print("Commodity   :", record.get("commodity"))
            print("Variety     :", record.get("variety"))
            print("Grade       :", record.get("grade"))
            print("Arrival Date:", record.get("arrival_date"))
            print("Min Price   :", record.get("min_price"))
            print("Max Price   :", record.get("max_price"))
            print("Modal Price :", record.get("modal_price"))

        print("\nAPI TEST PASSED")


    # --------------------------------------------------------
    # AUTHORIZATION ERROR
    # --------------------------------------------------------

    elif response.status_code == 403:

        print("\nAPI AUTHENTICATION ERROR - 403")

        try:
            print(json.dumps(response.json(), indent=4))
        except Exception:
            print(response.text)

        print("\nIMPORTANT:")
        print("The API rejected the API key.")
        print("Compare this .env API key with the key used in your")
        print("working Postman/curl request.")


    # --------------------------------------------------------
    # OTHER HTTP ERROR
    # --------------------------------------------------------

    else:

        print("\nAPI ERROR")
        print("Status:", response.status_code)
        print(response.text)


except requests.exceptions.ConnectTimeout:

    print("\nCONNECTION TIMEOUT")
    print("Could not establish connection to data.gov.in")


except requests.exceptions.ReadTimeout:

    print("\nREAD TIMEOUT")
    print("The server connected but did not respond in time.")


except requests.exceptions.ConnectionError as e:

    print("\nCONNECTION ERROR")
    print(e)


except requests.exceptions.RequestException as e:

    print("\nREQUEST ERROR")
    print(e)


finally:

    session.close()