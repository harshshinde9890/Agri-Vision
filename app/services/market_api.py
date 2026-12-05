import time
import requests

from app.core.config import settings


class MarketAPIClient:
    """
    Client for interacting with the Government of India
    Market Price API (data.gov.in).
    """

    def __init__(self):
        self.base_url = settings.market_base_url.rstrip("/")
        self.api_key = settings.market_api_key
        self.resource_id = settings.market_resource_id

        self.url = f"{self.base_url}/{self.resource_id}"

    def get_prices(
        self,
        state: str | None = None,
        district: str | None = None,
        commodity: str | None = None,
        arrival_date: str | None = None,
        offset: int = 0,
        limit: int = 1,
    ):
        """
        Fetch market price data from data.gov.in.

        Handles:
        200 - Success
        400 - Bad Request
        401/403 - Authentication
        429 - Rate Limit
        502/503/504 - Temporary Server/Gateway Error
        Timeout
        Connection Error
        """

        params = {
            "api-key": self.api_key,
            "format": "json",
            "offset": offset,
            "limit": limit,
        }

        # Optional filters
        if state:
            params["filters[state]"] = state

        if district:
            params["filters[district]"] = district

        if commodity:
            params["filters[commodity]"] = commodity

        if arrival_date:
            params["filters[arrival_date]"] = arrival_date

        # --------------------------------------------------
        # Create HTTP session
        # --------------------------------------------------

        session = requests.Session()

        session.headers.update({
            "User-Agent": "AgriIntel-AI/1.0",
            "Accept": "application/json",
        })

        # Important:
        # Do not use an unwanted system proxy if one exists.
        session.trust_env = False

        max_retries = 5

        for attempt in range(1, max_retries + 1):

            try:

                print()
                print("=" * 60)
                print(
                    f"Market API request "
                    f"(attempt {attempt}/{max_retries})"
                )
                print("=" * 60)

                print(f"URL       : {self.url}")
                print(f"Resource  : {self.resource_id}")
                print(f"Limit     : {limit}")

                response = session.get(
                    self.url,
                    params=params,
                    timeout=(15, 120),
                )

                print(
                    f"Status Code: {response.status_code}"
                )

                # --------------------------------------------------
                # SUCCESS
                # --------------------------------------------------

                if response.status_code == 200:

                    try:
                        data = response.json()

                    except ValueError:
                        raise Exception(
                            "Market API returned invalid JSON."
                        )

                    print("Market API request successful.")

                    return data

                # --------------------------------------------------
                # AUTHENTICATION
                # --------------------------------------------------

                if response.status_code in (401, 403):

                    try:
                        error_data = response.json()

                        error_message = error_data.get(
                            "error",
                            "Authentication failed."
                        )

                    except ValueError:

                        error_message = response.text

                    raise Exception(
                        f"Market API authentication error "
                        f"(HTTP {response.status_code}): "
                        f"{error_message}"
                    )

                # --------------------------------------------------
                # BAD REQUEST
                # --------------------------------------------------

                if response.status_code == 400:

                    try:
                        error_data = response.json()

                        error_message = error_data.get(
                            "error",
                            "Bad request."
                        )

                    except ValueError:

                        error_message = response.text

                    raise Exception(
                        f"Market API returned HTTP 400: "
                        f"{error_message}"
                    )

                # --------------------------------------------------
                # RATE LIMIT
                # --------------------------------------------------

                if response.status_code == 429:

                    if attempt == max_retries:

                        raise Exception(
                            "Market API rate limit exceeded "
                            "after multiple attempts."
                        )

                    retry_after = response.headers.get(
                        "Retry-After"
                    )

                    if retry_after:

                        try:
                            wait_seconds = int(retry_after)

                        except ValueError:
                            wait_seconds = 30

                    else:

                        wait_seconds = 30 * attempt

                    print(
                        f"Rate limit reached. "
                        f"Waiting {wait_seconds} seconds..."
                    )

                    time.sleep(wait_seconds)

                    continue

                # --------------------------------------------------
                # TEMPORARY SERVER / GATEWAY ERROR
                # --------------------------------------------------

                if response.status_code in (
                    502,
                    503,
                    504,
                ):

                    if attempt == max_retries:

                        raise Exception(
                            f"Market API server/gateway is "
                            f"currently unavailable. "
                            f"HTTP {response.status_code}."
                        )

                    # Exponential backoff
                    wait_seconds = 10 * attempt

                    print(
                        f"Temporary server error "
                        f"({response.status_code})."
                    )

                    print(
                        f"Retrying in "
                        f"{wait_seconds} seconds..."
                    )

                    time.sleep(wait_seconds)

                    continue

                # --------------------------------------------------
                # OTHER ERRORS
                # --------------------------------------------------

                try:

                    error_data = response.json()

                    error_message = error_data.get(
                        "error",
                        response.text
                    )

                except ValueError:

                    error_message = response.text

                raise Exception(
                    f"Market API returned HTTP "
                    f"{response.status_code}: "
                    f"{error_message}"
                )

            # ------------------------------------------------------
            # TIMEOUT
            # ------------------------------------------------------

            except requests.exceptions.Timeout:

                if attempt == max_retries:

                    raise Exception(
                        "Market API request timed out "
                        "after multiple attempts."
                    )

                wait_seconds = 10 * attempt

                print(
                    f"Request timeout."
                )

                print(
                    f"Retrying in "
                    f"{wait_seconds} seconds..."
                )

                time.sleep(wait_seconds)

            # ------------------------------------------------------
            # CONNECTION ERROR
            # ------------------------------------------------------

            except requests.exceptions.ConnectionError as error:

                if attempt == max_retries:

                    raise Exception(
                        "Unable to connect to Market API "
                        f"after multiple attempts: {error}"
                    )

                wait_seconds = 10 * attempt

                print(
                    f"Connection error: {error}"
                )

                print(
                    f"Retrying in "
                    f"{wait_seconds} seconds..."
                )

                time.sleep(wait_seconds)

            finally:

                pass

        raise Exception(
            "Market API request failed."
        )


# ==============================================================
# DIRECT TEST
# ==============================================================

if __name__ == "__main__":

    client = MarketAPIClient()

    print()
    print("=" * 60)
    print("       GOVERNMENT MARKET API TEST")
    print("=" * 60)

    print(
        f"Resource ID: {client.resource_id}"
    )

    print("Limit: 1")

    try:

        data = client.get_prices(
            limit=1
        )

        print()
        print("=" * 60)
        print("API REQUEST SUCCESSFUL")
        print("=" * 60)

        print(
            f"Total records: "
            f"{data.get('total')}"
        )

        records = data.get(
            "records",
            []
        )

        print(
            f"Records received: "
            f"{len(records)}"
        )

        print()
        print("Records:")
        print("-" * 60)

        for record in records:

            print(
                f"State       : "
                f"{record.get('state')}"
            )

            print(
                f"District    : "
                f"{record.get('district')}"
            )

            print(
                f"Market      : "
                f"{record.get('market')}"
            )

            print(
                f"Commodity   : "
                f"{record.get('commodity')}"
            )

            print(
                f"Variety     : "
                f"{record.get('variety')}"
            )

            print(
                f"Grade       : "
                f"{record.get('grade')}"
            )

            print(
                f"Arrival Date: "
                f"{record.get('arrival_date')}"
            )

            print(
                f"Min Price   : "
                f"{record.get('min_price')}"
            )

            print(
                f"Max Price   : "
                f"{record.get('max_price')}"
            )

            print(
                f"Modal Price : "
                f"{record.get('modal_price')}"
            )

            print("-" * 60)

    except Exception as error:

        print()
        print("=" * 60)
        print("MARKET API ERROR")
        print("=" * 60)

        print(error)