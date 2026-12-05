import os
import time
from datetime import datetime, date
from pathlib import Path

import requests
from dotenv import load_dotenv
from sqlalchemy import create_engine, text


# ============================================================
# LOAD ENVIRONMENT
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

ENV_FILE = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_FILE)


# ============================================================
# CONFIGURATION
# ============================================================

API_KEY = os.getenv("MARKET_API_KEY")

RESOURCE_ID = os.getenv(
    "MARKET_RESOURCE_ID",
    "9ef84268-d588-465a-a308-a864a43d0070"
)

DATABASE_URL = os.getenv("DATABASE_URL")

TARGET_STATE = "Maharashtra"

API_URL = (
    f"https://api.data.gov.in/resource/{RESOURCE_ID}"
)


# ============================================================
# INGESTION SETTINGS
# ============================================================

BATCH_SIZE = 20

MAX_RETRIES = 3

CONNECT_TIMEOUT = 15

READ_TIMEOUT = 30

RETRY_DELAY = 3

MAX_API_PAGES = 50


# ============================================================
# VALIDATION
# ============================================================

if not API_KEY:
    raise ValueError(
        "MARKET_API_KEY is missing from .env file"
    )


if not DATABASE_URL:
    raise ValueError(
        "DATABASE_URL is missing from .env file"
    )


# ============================================================
# DATABASE
# ============================================================

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)


# ============================================================
# HTTP SESSION
# ============================================================

session = requests.Session()

# IMPORTANT:
# Prevent requests from using Windows/system proxy settings.
session.trust_env = False

session.headers.update({
    "User-Agent": "AgriVision-Market-Ingestion/2.0",
    "Accept": "application/json",
})


# ============================================================
# HELPER: GET VALUE FROM API RECORD
# ============================================================

def get_record_value(record, field_name, default=None):
    """
    Get a field from the API record safely.

    Handles:
        state
        State
        STATE
        " state "
        "State "
    """

    if not isinstance(record, dict):
        return default

    target = field_name.strip().lower()

    for key, value in record.items():

        normalized_key = str(key).strip().lower()

        if normalized_key == target:
            return value

    return default


# ============================================================
# HELPER: CLEAN TEXT
# ============================================================

def clean_text(value):
    """
    Convert API value into clean string.
    """

    if value is None:
        return ""

    return str(value).strip()


# ============================================================
# HELPER: CONVERT PRICE
# ============================================================

def parse_price(value):
    """
    Convert API price value to float.

    Handles:
        2000
        "2000"
        "2,000"
        "2000.50"

    Returns None for invalid values.
    """

    if value is None:
        return None

    if isinstance(value, (int, float)):
        try:
            return float(value)
        except (ValueError, TypeError):
            return None

    value = str(value).strip()

    if not value:
        return None

    # Remove commas
    value = value.replace(",", "")

    # Handle common invalid values
    if value.lower() in {
        "na",
        "n/a",
        "null",
        "none",
        "-",
        "--",
    }:
        return None

    try:
        return float(value)

    except (ValueError, TypeError):
        return None


# ============================================================
# HELPER: CONVERT DATE
# ============================================================

def parse_arrival_date(value):
    """
    Convert API arrival date to Python date.

    Supports common formats:

        DD/MM/YYYY
        DD-MM-YYYY
        YYYY-MM-DD
        DD/MM/YY
        YYYY/MM/DD
    """

    if value is None:
        return None

    value = str(value).strip()

    if not value:
        return None

    formats = [
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%Y-%m-%d",
        "%d/%m/%y",
        "%Y/%m/%d",
        "%d.%m.%Y",
    ]

    for fmt in formats:

        try:
            return datetime.strptime(
                value,
                fmt
            ).date()

        except ValueError:
            continue

    return None


# ============================================================
# FETCH MARKET DATA
# ============================================================

def fetch_market_data(
    offset: int,
    limit: int
):

    params = {
        "api-key": API_KEY,
        "format": "json",
        "limit": limit,
        "offset": offset,

        # Maharashtra filter
        "filters[state]": TARGET_STATE,
    }


    for attempt in range(
        1,
        MAX_RETRIES + 1
    ):

        print()
        print("=" * 70)
        print("DATA.GOV.IN MARKET API REQUEST")
        print("=" * 70)

        print(
            f"Offset  : {offset}"
        )

        print(
            f"Limit   : {limit}"
        )

        print(
            f"State   : {TARGET_STATE}"
        )

        print(
            f"Attempt : {attempt}/{MAX_RETRIES}"
        )


        try:

            response = session.get(
                API_URL,
                params=params,
                timeout=(
                    CONNECT_TIMEOUT,
                    READ_TIMEOUT,
                ),
            )


            print(
                f"HTTP Status : {response.status_code}"
            )


            # ------------------------------------------------
            # AUTHENTICATION
            # ------------------------------------------------

            if response.status_code == 401:

                print()
                print(
                    "API AUTHENTICATION ERROR - 401"
                )

                print(
                    response.text[:1000]
                )

                return []


            if response.status_code == 403:

                print()
                print(
                    "API AUTHENTICATION ERROR - 403"
                )

                print(
                    response.text[:1000]
                )

                return []


            # ------------------------------------------------
            # SERVER ERROR
            # ------------------------------------------------

            if response.status_code >= 500:

                print()
                print(
                    "DATA.GOV.IN SERVER ERROR"
                )

                print(
                    response.text[:500]
                )

                if attempt < MAX_RETRIES:

                    print(
                        f"Retrying in {RETRY_DELAY} seconds..."
                    )

                    time.sleep(
                        RETRY_DELAY
                    )

                    continue

                return []


            # ------------------------------------------------
            # OTHER HTTP ERRORS
            # ------------------------------------------------

            response.raise_for_status()


            # ------------------------------------------------
            # JSON
            # ------------------------------------------------

            try:

                data = response.json()

            except ValueError:

                print()
                print(
                    "ERROR: API returned invalid JSON"
                )

                print(
                    response.text[:1000]
                )

                return []


            # ------------------------------------------------
            # RECORDS
            # ------------------------------------------------

            records = data.get(
                "records",
                []
            )


            print()
            print(
                f"Records received : {len(records)}"
            )


            print(
                f"API status : {data.get('status')}"
            )


            print(
                f"API total : {data.get('total')}"
            )


            # ------------------------------------------------
            # DEBUG FIRST RECORD
            # ------------------------------------------------

            if records:

                print()
                print(
                    "FIRST RAW API RECORD:"
                )

                print(
                    records[0]
                )


            return records


        # ====================================================
        # CONNECT TIMEOUT
        # ====================================================

        except requests.exceptions.ConnectTimeout:

            print()
            print(
                "CONNECTION TIMEOUT"
            )

            if attempt < MAX_RETRIES:

                time.sleep(
                    RETRY_DELAY
                )


        # ====================================================
        # READ TIMEOUT
        # ====================================================

        except requests.exceptions.ReadTimeout:

            print()
            print(
                "READ TIMEOUT"
            )

            if attempt < MAX_RETRIES:

                time.sleep(
                    RETRY_DELAY
                )


        # ====================================================
        # CONNECTION ERROR
        # ====================================================

        except requests.exceptions.ConnectionError as e:

            print()
            print(
                "CONNECTION ERROR"
            )

            print(
                str(e)
            )

            if attempt < MAX_RETRIES:

                time.sleep(
                    RETRY_DELAY
                )


        # ====================================================
        # OTHER REQUEST ERROR
        # ====================================================

        except requests.exceptions.RequestException as e:

            print()
            print(
                "REQUEST ERROR"
            )

            print(
                str(e)
            )

            if attempt < MAX_RETRIES:

                time.sleep(
                    RETRY_DELAY
                )


    print()
    print(
        "Maximum API retries reached."
    )

    return []


# ============================================================
# NORMALIZE RECORD
# ============================================================

def normalize_record(record):

    state = clean_text(
        get_record_value(
            record,
            "state"
        )
    )


    district = clean_text(
        get_record_value(
            record,
            "district"
        )
    )


    market = clean_text(
        get_record_value(
            record,
            "market"
        )
    )


    commodity = clean_text(
        get_record_value(
            record,
            "commodity"
        )
    )


    variety = clean_text(
        get_record_value(
            record,
            "variety"
        )
    )


    grade = clean_text(
        get_record_value(
            record,
            "grade"
        )
    )


    arrival_date_raw = get_record_value(
        record,
        "arrival_date"
    )


    arrival_date = parse_arrival_date(
        arrival_date_raw
    )


    min_price = parse_price(
        get_record_value(
            record,
            "min_price"
        )
    )


    max_price = parse_price(
        get_record_value(
            record,
            "max_price"
        )
    )


    modal_price = parse_price(
        get_record_value(
            record,
            "modal_price"
        )
    )


    return {

        "state": state,

        "district": district,

        "market": market,

        "commodity": commodity,

        "variety": variety,

        "grade": grade,

        "arrival_date": arrival_date,

        "min_price": min_price,

        "max_price": max_price,

        "modal_price": modal_price,
    }


# ============================================================
# VALIDATE RECORD
# ============================================================

def validate_record(record):

    required_text_fields = [

        "state",

        "district",

        "market",

        "commodity",

    ]


    # --------------------------------------------------------
    # REQUIRED TEXT FIELDS
    # --------------------------------------------------------

    for field in required_text_fields:

        value = record.get(field)

        if value is None:

            return False

        if str(value).strip() == "":

            return False


    # --------------------------------------------------------
    # STATE
    # --------------------------------------------------------

    if (
        record["state"].strip().lower()
        != TARGET_STATE.lower()
    ):

        return False


    # --------------------------------------------------------
    # DATE
    # --------------------------------------------------------

    if not isinstance(
        record["arrival_date"],
        date
    ):

        return False


    # --------------------------------------------------------
    # PRICE
    # --------------------------------------------------------

    for field in [
        "min_price",
        "max_price",
        "modal_price",
    ]:

        value = record.get(field)

        if value is None:

            return False

        if value < 0:

            return False


    # --------------------------------------------------------
    # PRICE CONSISTENCY
    # --------------------------------------------------------

    if (
        record["min_price"]
        > record["max_price"]
    ):

        return False


    if not (
        record["min_price"]
        <= record["modal_price"]
        <= record["max_price"]
    ):

        return False


    return True


# ============================================================
# CHECK DUPLICATE
# ============================================================

def record_exists(record):

    query = text(
        """
        SELECT 1
        FROM market_prices

        WHERE state = :state

          AND district = :district

          AND market = :market

          AND commodity = :commodity

          AND variety = :variety

          AND grade = :grade

          AND arrival_date = :arrival_date

        LIMIT 1
        """
    )


    with engine.connect() as connection:

        result = connection.execute(
            query,
            record
        ).fetchone()


        return result is not None


# ============================================================
# INSERT RECORD
# ============================================================

def insert_record(record):

    query = text(
        """
        INSERT INTO market_prices (

            state,

            district,

            market,

            commodity,

            variety,

            grade,

            arrival_date,

            min_price,

            max_price,

            modal_price

        )

        VALUES (

            :state,

            :district,

            :market,

            :commodity,

            :variety,

            :grade,

            :arrival_date,

            :min_price,

            :max_price,

            :modal_price

        )
        """
    )


    with engine.begin() as connection:

        connection.execute(
            query,
            record
        )


# ============================================================
# MAIN INGESTION
# ============================================================

def ingest_maharashtra():

    print()
    print("=" * 70)

    print(
        "MAHARASHTRA MARKET DATA INGESTION"
    )

    print("=" * 70)


    print(
        f"Target State : {TARGET_STATE}"
    )


    print(
        f"API URL : {API_URL}"
    )


    print(
        f"Batch Size : {BATCH_SIZE}"
    )


    print(
        f"Max Retries : {MAX_RETRIES}"
    )


    print(
        "Proxy : DISABLED"
    )


    print(
        f"API Key loaded : {bool(API_KEY)}"
    )


    # --------------------------------------------------------
    # COUNTERS
    # --------------------------------------------------------

    offset = 0

    total_received = 0

    inserted = 0

    duplicates = 0

    validation_errors = 0

    database_errors = 0


    # ========================================================
    # PAGINATION
    # ========================================================

    for page in range(
        1,
        MAX_API_PAGES + 1
    ):

        print()
        print("-" * 70)

        print(
            f"PAGE {page}"
        )

        print(
            f"Fetching offset={offset}, limit={BATCH_SIZE}"
        )

        print("-" * 70)


        # ----------------------------------------------------
        # FETCH
        # ----------------------------------------------------

        records = fetch_market_data(
            offset=offset,
            limit=BATCH_SIZE
        )


        # ----------------------------------------------------
        # NO RECORDS
        # ----------------------------------------------------

        if not records:

            print()
            print(
                "No records returned."
            )

            break


        total_received += len(
            records
        )


        print()
        print(
            f"Processing {len(records)} records..."
        )


        # ====================================================
        # PROCESS RECORDS
        # ====================================================

        for raw_record in records:

            # ------------------------------------------------
            # NORMALIZE
            # ------------------------------------------------

            record = normalize_record(
                raw_record
            )


            # ------------------------------------------------
            # VALIDATE
            # ------------------------------------------------

            if not validate_record(
                record
            ):

                validation_errors += 1

                print()
                print(
                    "VALIDATION FAILED"
                )

                print(
                    "Raw record:"
                )

                print(
                    raw_record
                )

                print(
                    "Normalized record:"
                )

                print(
                    record
                )

                continue


            # ------------------------------------------------
            # DUPLICATE
            # ------------------------------------------------

            try:

                if record_exists(
                    record
                ):

                    duplicates += 1

                    print(
                        "Duplicate skipped: "
                        f"{record['district']} | "
                        f"{record['market']} | "
                        f"{record['commodity']} | "
                        f"{record['arrival_date']}"
                    )

                    continue

            except Exception as e:

                database_errors += 1

                print()
                print(
                    "DATABASE DUPLICATE CHECK ERROR:"
                )

                print(
                    str(e)
                )

                continue


            # ------------------------------------------------
            # INSERT
            # ------------------------------------------------

            try:

                insert_record(
                    record
                )

                inserted += 1

                print(
                    "INSERTED: "
                    f"{record['district']} | "
                    f"{record['market']} | "
                    f"{record['commodity']} | "
                    f"Modal Price: "
                    f"{record['modal_price']}"
                )


            except Exception as e:

                database_errors += 1

                print()
                print(
                    "DATABASE INSERT ERROR:"
                )

                print(
                    str(e)
                )


        # ----------------------------------------------------
        # LAST PAGE
        # ----------------------------------------------------

        if len(records) < BATCH_SIZE:

            print()
            print(
                "Last API page reached."
            )

            break


        # ----------------------------------------------------
        # NEXT PAGE
        # ----------------------------------------------------

        offset += BATCH_SIZE


        time.sleep(1)


    # ========================================================
    # SUMMARY
    # ========================================================

    print()
    print("=" * 70)

    print(
        "MAHARASHTRA INGESTION SUMMARY"
    )

    print("=" * 70)


    print(
        f"Total API records received : {total_received}"
    )


    print(
        f"Maharashtra records inserted : {inserted}"
    )


    print(
        f"Duplicates skipped : {duplicates}"
    )


    print(
        f"Validation errors : {validation_errors}"
    )


    print(
        f"Database errors : {database_errors}"
    )


    print("=" * 70)


    return {

        "total_received":
            total_received,

        "inserted":
            inserted,

        "duplicates":
            duplicates,

        "validation_errors":
            validation_errors,

        "database_errors":
            database_errors,
    }


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    result = ingest_maharashtra()


    print()
    print(
        "FINAL RESULT"
    )


    print(
        result
    )