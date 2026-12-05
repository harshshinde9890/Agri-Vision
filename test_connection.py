import requests

url = "https://api.data.gov.in"

print("Testing connection...")
print("URL:", url)

try:
    response = requests.get(
        url,
        timeout=(10, 30)
    )

    print("Status:", response.status_code)
    print("Connection successful")

except requests.exceptions.ConnectTimeout:
    print("CONNECT TIMEOUT")

except requests.exceptions.ReadTimeout:
    print("READ TIMEOUT")

except requests.exceptions.ConnectionError as e:
    print("CONNECTION ERROR")
    print(e)

except requests.exceptions.RequestException as e:
    print("REQUEST ERROR")
    print(e)